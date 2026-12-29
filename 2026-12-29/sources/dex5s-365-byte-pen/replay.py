"""Replay the public CPU test and a paired timing control.

Python 3.12, numpy==2.2.6, mujoco==3.15.0. Supply the upstream unitree/
directory from Trinkle23897/beating-neural-nets at
bbf62bc062c414a93d293769867ca0a9adfae2ae, with scene.npz fetched via Git LFS.
Usage: python replay.py /path/to/unitree --output drops.csv
       python replay.py /path/to/unitree --phase --output phase.csv
"""
import argparse
import csv
import hashlib
import importlib.util
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import mujoco
import numpy as np

HASHES = {
    "eval.py": "9130a1f182bdc7e12cc4635c536236ebbe925ad14209e1d6a874ff2af6d86205",
    "365b.py": "03f54aafa3c4c2de609832a572a0e46242929403bbbad74af00d6ce09f8cab3b",
    "365b-thick.py": "856e02999b8ace66e52a9cb970f21fcc03d5f7cbc7e811b0c8d4696e3ff6c19e",
    "scene.npz": "04d32013c179d2f3272e0d4bb07e473465a25f9193ab30be94ae449903fd22cc",
}
SEEDS = range(845230, 845358)
MODES = ("original", "thicker", "adjusted", "shifted")
OFFSETS = ("advance1", "advance3", "advance6", "advance24")


def load_evaluator(root, mode):
    spec = importlib.util.spec_from_file_location("cpu_eval", root / "eval.py")
    evaluator = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(evaluator)
    policy = root / ("365b-thick.py" if mode == "adjusted" else "365b.py")
    with np.load(root / "scene.npz") as scene:
        key = "mjb_thick" if mode in ("thicker", "adjusted") else "mjb"
        model = mujoco.MjModel.from_binary_path("hand.mjb", {"hand.mjb": scene[key].tobytes()})
        friction = scene["static"], scene["dynamic"], scene["speed"].item()
    data = mujoco.MjData(model)
    return evaluator, model, data, friction, policy


def run(root, mode):
    evaluator, model, data, friction, policy = load_evaluator(root, mode)
    if mode == "shifted":
        # Keep the physical drop, but feed the policy the preceding seed's
        # observation (last wraps to first). Every starting phase is reused once.
        drop = evaluator.drop
        probe = mujoco.MjData(model)
        eyes = [drop(model, probe, seed) for seed in SEEDS]

        def shifted_drop(m, d, seed):
            drop(m, d, seed)
            return eyes[seed - SEEDS.start - 1]

        evaluator.drop = shifted_drop
    if mode in OFFSETS:
        # Advance the loop, not the clock. All 3,000 commands still run on time.
        offset = int(mode.removeprefix("advance"))
        baseline = evaluator.run_path(str(policy))["play"]

        def advanced(eye):
            intro, loop = baseline(eye)
            assert len(loop) == 48 and not intro
            return intro, loop[offset:] + loop[:offset]

        evaluator.run_path = lambda _: {"play": advanced}
    results = []
    for seed in SEEDS:
        passed, turns = evaluator.evaluate(model, data, friction, policy, seed, None)
        results.append((int(passed), f"{turns:.4f}"))
        if len(results) % 32 == 0:
            print(mode, len(results), "drops", flush=True)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("unitree", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--phase", action="store_true")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    modes = OFFSETS if args.phase else MODES
    destination = args.output or Path("phase.csv" if args.phase else "drops.csv")
    for name, expected in HASHES.items():
        data = (args.unitree / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError(f"Unexpected {name}: check source revision and LFS download")
    print("MuJoCo", mujoco.__version__, "NumPy", np.__version__, flush=True)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        runs = dict(zip(modes, pool.map(run, [args.unitree] * len(modes), modes)))
    with destination.open("w", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(["seed"] + [f"{m}_{k}" for m in modes for k in ("pass", "turns")])
        for i, seed in enumerate(SEEDS):
            writer.writerow([seed] + [x for mode in modes for x in runs[mode][i]])
    for name, rows in runs.items():
        print(name, sum(row[0] for row in rows), "/", len(rows))


if __name__ == "__main__":
    main()
