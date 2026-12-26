"""Recount recorded predictions and Go results. No model weights or execution of upstream code."""
import csv
import gzip
import io
import subprocess
from collections import Counter

BASE = "https://raw.githubusercontent.com/Trinkle23897/beating-neural-nets/d1c37af19803ffea5ce31afa7b1e4ea334c52d10/"


def rows(path):
    data = subprocess.check_output(["curl", "-fsSL", "--max-time", "45", BASE + path])
    if path.endswith(".gz"):
        data = gzip.decompress(data)
    return csv.DictReader(io.StringIO(data.decode("utf-8")))


def classify(version, split, size):
    records = {}
    for r in rows(f"imagenet/{version}/evaluation/{split}.csv.gz"):
        name, label = r["filename"], r["true_class"]
        assert name not in records
        top = [r[f"pred{i}"] for i in range(1, 6)]
        records[name] = (label, top[0] == label, label in top)
    assert len(records) == size
    print(split, version, "n, top1, top5:", size,
          sum(x[1] for x in records.values()), sum(x[2] for x in records.values()))
    return records


for split, size in [("valid", 50000), ("v2", 10000)]:
    a, b = [classify(v, split, size) for v in ("6.2", "6.3")]
    assert a.keys() == b.keys() and all(a[k][0] == b[k][0] for k in a)
    print("Top-1 (6.2, 6.3):", Counter((a[k][1], b[k][1]) for k in a))

print("Direct play (summary only):", list(rows("results/go-direct.csv")))
dev = list(rows("go/6.3/development.csv.gz"))
for stage in ("cold", "endpoint"):
    matches = list(rows(f"go/6.3/{stage}.csv.gz"))
    for rival in ("pachi", "gnu", "kata"):
        games = [x for x in matches if x["rival"] == rival]
        assert len(games) == len({(g["seed"], g["side"]) for g in games}) == 512
        print(stage, rival, Counter(g["result"] for g in games))
        if stage == "endpoint":
            history = [x for x in dev if x["opponent"] == rival]
            assert {x["seed"] for x in history}.isdisjoint(g["seed"] for g in games)
            buckets = []
            for start in range(0, 300, 10):
                block = [x for x in history if start < int(x["round"]) <= start + 10]
                assert len(block) == 320
                buckets.append(sum(int(x["wins"]) for x in block))
            print("Wins per 10-round block (out of 320):", buckets)
