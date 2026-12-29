"""Summarize the bundled trials. Optional: pass the original unitree/ to compare grips."""
import csv
import hashlib
import math
import statistics
import sys
from pathlib import Path
from runpy import run_path

with Path(__file__).with_name("drops.csv").open(newline="") as f:
    rows = list(csv.DictReader(f))
assert [int(row["seed"]) for row in rows] == list(range(845230, 845358))
with Path(__file__).with_name("phase.csv").open(newline="") as f:
    timing = list(csv.DictReader(f))
for row, other in zip(rows, timing, strict=True):
    assert row["seed"] == other["seed"]
    row.update(other)
wins = {}
for mode in ("original", "thicker", "adjusted", "shifted", "advance1", "advance3", "advance6", "advance24"):
    passed = [row for row in rows if row[mode + "_pass"] == "1"]
    wins[mode] = {row["seed"] for row in passed}
    turns = statistics.median(float(row[mode + "_turns"]) for row in passed)
    print(f"{mode}: {len(passed)}/{len(rows)} = {len(passed)/len(rows):.1%}, median turns on passes: {turns:.2f}")
for a, b in (("original", "shifted"), ("thicker", "adjusted"), ("original", "advance1")):
    print(a, "to", b, "gained", len(wins[b] - wins[a]), "lost", len(wins[a] - wins[b]))

with Path(__file__).with_name("push.csv").open(newline="") as f:
    pushes = list(csv.DictReader(f))
for base, repeat in zip(rows, pushes, strict=True):
    assert base["seed"] == repeat["seed"]
    assert base["original_pass"] == repeat["control_pass"]
    assert base["original_turns"] == repeat["control_turns"]
for name in ("control", "light", "strong"):
    late = [float(r[name + "_last10"]) for r in pushes if r[name + "_pass"] == "1"]
    print(name, len(late), "passes; last 10 s median:", statistics.median(late) if late else None)

if len(sys.argv) > 1:
    import mujoco
    import numpy as np
    from unittest.mock import patch
    from replay import HASHES, load_evaluator

    root = Path(sys.argv[1])
    for file, expected in HASHES.items():
        if hashlib.sha256((root / file).read_bytes()).hexdigest() != expected:
            raise ValueError("Unexpected input: " + file)

    poses = []
    for file in ("365b.py", "365b-thick.py"):
        path = root / file
        data = path.read_bytes()
        intro, loop = run_path(str(path))["play"]([0, 0, 0, 1, 0, 0])
        assert not intro and len(loop) == 48
        assert all(loop[i] == loop[i - i % 6] for i in range(48))
        poses.append(loop[::6])
        print(file, len(data), "bytes;", len(set(map(tuple, loop))), "distinct poses")
    changes = [(j, abs(x - y)) for a, b in zip(*poses)
               for j, (x, y) in enumerate(zip(a, b)) if x != y]
    print(len(changes), "targets changed across", len({j for j, _ in changes}), "joints")
    print("Largest change (degrees):", math.degrees(max(d for _, d in changes)))

    # Recover the starting tick by matching the actual emitted sequence to the
    # eight poses in storage order. The reference input starts at tick 18.
    ev, model, data, friction, player = load_evaluator(root, "original")
    play = run_path(str(player))["play"]
    reference = np.roll(play([0, 0, 0, 1, 0, 0])[1], 18, axis=0)
    ticks = {np.roll(reference, -k, axis=0).tobytes(): k for k in range(48)}
    for seed in (845238, 845239):
        commands = play(ev.drop(model, data, seed))[1]
        print(seed, "initial tick", ticks[np.array(commands).tobytes()])

    # Repeat the opening example with the same floor criterion as eval.py.
    step = mujoco.mj_step
    for offset in (0, 1):
        trace = []

        def record(m, d):
            step(m, d)
            trace.append(d.qpos[22:].copy())

        def plan(eye):
            intro, loop = play(eye)
            return intro, loop[offset:] + loop[:offset]

        with patch.object(mujoco, "mj_step", record), patch.object(ev, "run_path", lambda _: {"play": plan}):
            passed, turns = ev.evaluate(model, data, friction, player, 845239, None)
        trajectory = np.array(trace)
        pen, = np.flatnonzero(model.geom_bodyid == model.nbody - 1)
        radius, half = model.geom_size[pen, :2]
        z = ev.axis(trajectory[:, 3:])[:, 2]
        floor = trajectory[:, 2] - radius * np.sqrt(np.maximum(0, 1 - z*z)) - half * abs(z)
        hits = np.flatnonzero(floor <= 0)
        first = (hits[0] + 1) * model.opt.timestep if len(hits) else None
        print("845239 offset", offset, "pass", passed, "turns", turns, "first floor (s)", first)
