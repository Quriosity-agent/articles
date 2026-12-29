"""Replay one CIFAR-100 prediction from Weng's pairs256, then omit one group at a time.

Run: python3 mountain.py [path/to/cifar100/no-imports]
Requires NumPy (tested with 2.2.6). With no argument, read three pinned files
from GitHub. The encoder follows native/pairs.s and scoring follows native/pairs.c.
NumPy emulates BF16 rounding, not exact AMX accumulation or reciprocal square roots.
Only the winning class, not the point totals, is in the published prediction CSV.
"""
import csv
import gzip
import hashlib
import io
import sys
from pathlib import Path
from urllib.request import urlopen

import numpy as np

ROOT = (
    "https://raw.githubusercontent.com/Trinkle23897/beating-neural-nets/"
    "bbf62bc062c414a93d293769867ca0a9adfae2ae/cifar100/no-imports/"
)
DIGESTS = {
    "results/example.rgb": "7dbe551ec3e5850b73a7ba8b01ef40969186d61af55c4a8150644487dbd11787",
    "weights/pairs256": "d50ea7f101389c5e28519f47cfa73e4471b614ded59f9d5c628b24a160fe23e2",
    "results/predictions.csv.gz": "33ae745891cc778eadf34051da1f773598e87512e02e57f3b50b098621c8013e",
}
NAMES = {5: "bed", 46: "man", 49: "mountain", 69: "rocket", 79: "spider"}


def read(name):
    if len(sys.argv) > 1:
        raw = (Path(sys.argv[1]) / name).read_bytes()
    else:
        with urlopen(ROOT + name, timeout=30) as response:
            raw = response.read()
    if hashlib.sha256(raw).hexdigest() != DIGESTS[name]:
        raise ValueError("Unexpected input: " + name)
    return raw


def gram(values):
    # Round inputs to bfloat16 (ties to even) before taking row dot products.
    bits = np.ascontiguousarray(values).view(np.uint32)
    rounded = (bits + 32767 + ((bits >> 16) & 1)) & np.uint32(0xffff0000)
    rows = rounded.view(np.float32)
    return np.einsum("ik,jk->ij", rows, rows, optimize=False)


def patches(rgb, radius, spacing, flip):
    red, green, blue = rgb
    light = (red + 2 * green + blue) / 4 - 128
    y, x = np.indices((32, 32), dtype=np.float32)
    position = ((2*x - 31)**2 + (2*y - 31)**2 - 640) * 0.05

    # Only interior samples are used, so rotated-in borders never contribute.
    strokes = []
    for dy, dx in [(0, radius), (radius, 0), (radius, radius), (radius, -radius)]:
        a = np.roll(light, (dy, dx), (0, 1))
        b = np.roll(light, (-dy, -dx), (0, 1))
        strokes.append(np.sqrt((a - b)**2 + (a + b - 2*light)**2))
    planes = np.array([0.36*light, red-green, blue-green, *strokes, position])
    windows = np.lib.stride_tricks.sliding_window_view(planes, (3, 3), axis=(1, 2))
    pooled = windows.sum(axis=(3, 4))
    pooled[3:7] -= pooled[3:7].sum(axis=0) * 0.20
    if flip:
        pooled = pooled[:, :, ::-1]
        pooled[[5, 6]] = pooled[[6, 5]]

    # Each of 16 x 16 origins gets 8 planes x 4 x 4 cells = 128 readings.
    span = 29 - 2*radius - 3*spacing
    starts = radius + (np.arange(16) * span + 7) // 15
    sites = starts[:, None] + np.arange(4) * spacing
    cells = pooled[:, sites[:, None, :, None], sites[None, :, None, :]]
    scene = cells.reshape(8, 256, 16).transpose(0, 2, 1).copy()
    scene -= scene.sum(axis=1, keepdims=True) * 0.05
    scene = scene.reshape(128, 256)
    return scene / np.sqrt(1e-8 + (scene * scene).sum(axis=0))


def unit(a):
    return a / np.sqrt(max((a * a).sum(), 1e-8))


def features(rgb):
    # SPREAD picks a quarter of the entries in 16 x 16 tile order.
    indices = []
    state = 0
    for _ in range(4096):
        state = (state * 1664525 + 1013904223) % 16384
        indices.append(state)
    clues = np.zeros(4096, np.float32)
    for flip in (False, True):
        graph = np.zeros((128, 128), np.float32)
        for radius, spacing in [(1, 2), (1, 4), (2, 6)]:
            graph += gram(patches(rgb, radius, spacing, flip))
        graph = unit(graph)
        memory = np.zeros_like(graph)
        for _ in range(6):
            memory = (graph + memory) * 1.25
            graph = 3 * graph - gram(graph)
        tiles = (graph + memory).reshape(8, 16, 8, 16).transpose(0, 2, 1, 3)
        clues += tiles.flatten()[indices]
    return np.clip(np.rint(unit(clues) * 512), -127, 127).astype(int).reshape(256, 16)


def main():
    photo = np.frombuffer(read("results/example.rgb"), dtype=np.uint8)
    rgb = photo.astype(np.float32).reshape(3, 32, 32)
    model = read("weights/pairs256")
    raw = gzip.decompress(read("results/predictions.csv.gz"))
    rows = csv.DictReader(io.StringIO(raw.decode()))
    row = next(r for r in rows if r["split"] == "test" and r["source_row"] == "0")
    target, published = int(row["label"]), int(row["pairs256"])
    print("Test row 0 (published):", {k: NAMES[int(row[k])] for k in ("label", "columns256", "pairs256")})
    print("RGB at (x=20, y=7..8):", rgb[:, 7:9, 20].T.astype(int).tolist())

    # Every class gets a signed 16-bit bias, then one 5-bit choice per group.
    bias = np.frombuffer(model[:200], dtype="<i2").astype(int)
    bits = np.unpackbits(np.frombuffer(model[200:], dtype=np.uint8), bitorder="little")
    choices = bits.reshape(256, 100, 5) @ (1 << np.arange(5))
    readings = features(rgb)
    votes = readings[np.arange(256)[:, None], choices % 16] * np.where(choices < 16, 1, -1)
    totals = bias + votes.sum(axis=0)
    if totals.argmax() != published:
        raise ValueError("NumPy winner disagrees with the published prediction")

    print("Approximate scores (groups and slots numbered from 1)")
    print("Group 1:", readings[0].tolist())
    print("class         bias  bits_1  slot  vote_1  votes_2_256  total  without_1")
    for c in np.argsort(-totals, kind="stable")[:4]:
        code = choices[0, c]
        print(f"{NAMES.get(c, str(c)):12} {bias[c]:5}   {code:05b} {code%16+1:5}"
              f" {votes[0,c]:7} {votes[1:,c].sum():12} {totals[c]:6} {totals[c]-votes[0,c]:10}")

    # Each row is a separate intervention, applied to all classes, without refitting.
    winners = (totals - votes).argmax(axis=1)
    classes, counts = np.unique(winners, return_counts=True)
    print("Winners after one omission:",
          {NAMES.get(c, str(c)): int(n) for c, n in zip(classes, counts)})
    print("Omissions giving the correct answer:", (np.flatnonzero(winners == target) + 1).tolist())


if __name__ == "__main__":
    main()
