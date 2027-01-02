"""Recalculate training FLOP ratios, not playing strength. Python 3, standard library.

Run python3 audit.py, or pass the path to a local go-up-and-down checkout.
Sources: data/ and eval/{factors,katago_flops}.py at the pinned revision.
Only data files are fetched. No third-party code or weights are loaded.
"""

import csv
import json
import math
import sys
from bisect import bisect_left
from pathlib import Path
from statistics import mean
from urllib.request import urlopen

REV = "1f0ec4937e502e3ccbb6c622d309e39b6e404e90"
BASE = f"https://raw.githubusercontent.com/wenhaochai/go-up-and-down/{REV}/data/"
STAGES = [(26_788_732, 6, 96), (67_404_019, 10, 128),
          (149_638_345, 15, 192), (468_617_949, 20, 256)]
ARCH = {f"b{b}c{c}": (b, c) for _, b, c in STAGES}


def read(name):
    if len(sys.argv) == 2:
        return (Path(sys.argv[1]) / "data" / name).read_text(encoding="utf-8")
    with urlopen(BASE + name, timeout=25) as response:
        return response.read().decode()


def cost(samples, rows, arch, late_visits):
    # Keep every board padded to 19x19. Change only the post-70M self-play rate.
    def forward(blocks, width):
        return (137_362_656 / 81) * 361 * (blocks / 6) * (width / 96) ** 2

    total = 3 * samples * forward(*arch)
    start = 0
    for limit, b, c in STAGES:
        end = min(rows, limit)
        early = max(0, min(end, 70_000_000) - start)
        late = end - start - early
        total += (early * 900 + late * late_visits) * forward(b, c)
        if end == rows:
            break
        start = end
    return total


def frontier(table, late_visits):
    nets = []
    for name, samples, rows, elo, *_ in csv.reader(table.splitlines(), delimiter="\t"):
        key = name.split("-")[1].replace("x2", "")
        if key not in ARCH or samples == "None" or int(rows) > STAGES[-1][0]:
            continue
        flops = cost(int(samples), int(rows), ARCH[key], late_visits)
        nets.append((flops, float(elo)))
    ratings, logs = [], []
    for flops, rating in sorted(nets):
        if rating > (ratings[-1] if ratings else 1000):
            ratings.append(rating)
            logs.append(math.log(flops))
    return ratings, logs


def equal_cost(curve, rating):
    ratings, logs = curve
    if not ratings[0] <= rating <= ratings[-1]:
        raise ValueError("Outside the published rating range")
    hi = bisect_left(ratings, rating)
    if ratings[hi] == rating:
        return math.exp(logs[hi])
    lo = hi - 1
    w = (rating - ratings[lo]) / (ratings[hi] - ratings[lo])
    return math.exp(logs[lo] + w * (logs[hi] - logs[lo]))


def main():
    header = json.loads(read("headline.json"))
    small = header["9x9"]
    runs = csv.DictReader(read("9x9_ladder.csv").splitlines())
    row = next(r for r in runs if float(r["flops_budget"]) == 6.2e14)
    scores = list(map(float, row["elo_of_each_seed"].split()))
    print("9x9: FLOP ratio %.2f, %d seeds, Elo mean %.2f, range %.1f to %.1f" %
          (small["reproduction_flops"] / small["ours_flops"],
           len(scores), mean(scores), min(scores), max(scores)))
    table = read("kata1_networks.tsv")
    curves = [frontier(table, visits) for visits in (1600, 900)]
    points = json.loads(read("19x19_scaling.json"))["ours"]
    print("19x19 budget | Elo | KataGo FLOPs | ratio | fixed 900 (counterfactual)")
    for item in header["19x19"]:
        point = next(p for p in points if p["elo"] == item["elo"])
        rating, budget = point["elo"], point["flops"]
        base, alt = (equal_cost(curve, rating) for curve in curves)
        print(f"{budget:.2e} {rating:8.1f} {base:12.4e} {base/budget:9.2f} {alt/budget:9.2f}")


if __name__ == "__main__":
    main()
