"""One horizontal perturbation after 20 seconds. Run from this folder:
python push.py /path/to/unitree --output my-push.csv
"""
import argparse
import csv
import hashlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest.mock import patch

import mujoco
import numpy as np

from replay import HASHES, SEEDS, load_evaluator

CONDITIONS = {"control": 0.0, "light": 0.25, "strong": 1.0}


def simulate(root, force):
    ev, m, d, friction, policy = load_evaluator(root, "original")
    step = mujoco.mj_step
    dt = m.opt.timestep
    start, duration, tail = (round(t / dt) for t in (20.0, 0.020, 50.0))
    pen = m.nbody - 1  # same body as the evaluator's geom lookup
    assert np.isclose(m.body_mass[pen], 0.035)
    rows = []
    for seed in SEEDS:
        tick = 0
        quats = []

        def pushed_step(model, data):
            nonlocal tick
            if tick == start:
                data.xfrc_applied[pen, 0] = force
            if tick == start + duration:
                data.xfrc_applied[pen, 0] = 0.0
            step(model, data)
            tick += 1
            if tick >= tail:
                quats.append(data.qpos[25:].copy())

        with patch.object(mujoco, "mj_step", pushed_step):
            passed, turns = ev.evaluate(m, d, friction, policy, seed, None)
        late = ""
        if passed:
            assert len(quats) == round(10.0 / dt) + 1
            x, y, _ = ev.axis(np.array(quats)).T
            net = abs((x[:-1] * y[1:] - y[:-1] * x[1:]).sum()) / (2 * np.pi)
            late = f"{net:.4f}"
        rows.append((int(passed), f"{turns:.4f}", late))
        if len(rows) % 32 == 0:
            print(force, "N:", len(rows), flush=True)
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("unitree", type=Path)
    parser.add_argument("--output", type=Path, default=Path("my-push.csv"))
    args = parser.parse_args()
    for file, expected in HASHES.items():
        if hashlib.sha256((args.unitree / file).read_bytes()).hexdigest() != expected:
            raise ValueError("Unexpected input: " + file)
    with ProcessPoolExecutor(max_workers=3) as pool:
        result = list(pool.map(simulate, [args.unitree]*3, CONDITIONS.values()))
    with args.output.open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["seed"] + [f"{name}_{key}" for name in CONDITIONS
                                   for key in ("pass", "turns", "last10")])
        for i, seed in enumerate(SEEDS):
            writer.writerow([seed] + [val for group in result for val in group[i]])
    for name, rows in zip(CONDITIONS, result):
        print(name, sum(row[0] for row in rows), "passes")
