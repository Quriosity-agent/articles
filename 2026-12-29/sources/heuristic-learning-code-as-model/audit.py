"""Recount Weng's published predictions, not a rerun of the classifiers.

Python 3.10+, standard library. Run python audit.py [path/to/results].
Without an argument this fetches three pinned data files from GitHub.
"""
import csv
import gzip
import hashlib
import io
import sys
from collections import Counter
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree as ET

URL = "https://raw.githubusercontent.com/Trinkle23897/beating-neural-nets/bbf62bc062c414a93d293769867ca0a9adfae2ae/cifar100/no-imports/results/"
HERE = Path(__file__).resolve().parent
DIGESTS = {
    "predictions.csv.gz": "33ae745891cc778eadf34051da1f773598e87512e02e57f3b50b098621c8013e",
    "payloads.tsv": "0c4c695ed3ef08b34493ff04b9bbd58764c9d9c43e5d3d055535aa9f6f3bf81a",
    "scores.tsv": "82308654b5f2280e8d66478e459e87fe6fb689a3a928ddd4f6ead4d98a758ff3",
}


def read(name):
    if len(sys.argv) > 1:
        raw = (Path(sys.argv[1]) / name).read_bytes()
    else:
        with urlopen(URL + name, timeout=30) as response:
            raw = response.read()
    if hashlib.sha256(raw).hexdigest() != DIGESTS[name]:
        raise ValueError("Unexpected bytes in " + name)
    if name.endswith(".gz"):
        raw = gzip.decompress(raw)
    rows = csv.DictReader(io.StringIO(raw.decode()), delimiter="\t" if name.endswith(".tsv") else ",")
    return [r for r in rows if r["split"] == "test"]


def chart(delta):
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width="1080", height="490",
                      viewBox="0 0 1080 490")
    ET.SubElement(root, "title").text = "Change in correct predictions per CIFAR-100 class, sorted by gain"

    def rect(x, y, w, h, color):
        return ET.SubElement(root, "rect", x=str(x), y=str(y), width=str(w), height=str(h), fill=color)

    def text(x, y, value, size, color="#132f35", bold=False):
        ET.SubElement(root, "text", x=str(x), y=str(y), fill=color, **{
            "font-family": "Arial, sans-serif", "font-size": str(size),
            "font-weight": "bold" if bold else "normal"}).text = str(value)

    rect(0, 0, 1080, 490, "#f7f9f8")
    text(40, 47, "Same 21,192 bytes. Different answers.", 33, bold=True)
    text(40, 82, "pairs256 minus columns256  /  100 test images per class  /  sorted by change", 21)
    for n in (20, 15, 10, 5, 0, -5):
        y = 320 - 10 * n
        rect(66, y, 970, 1, "#77928e" if n == 0 else "#d5dfde")
        text(30, y+6, n, 17)
    colors = ("#067868", "#748085", "#bb472c")
    counts = [0, 0, 0]
    for i, (label, gain) in enumerate(sorted(delta.items(), key=lambda p: (-p[1], p[0]))):
        k = 0 if gain > 0 else 1 if gain == 0 else 2
        counts[k] += 1
        bar = rect(68 + i * 9.7, 320 - 10 * max(gain, 0), 7.6, max(10*abs(gain), 3), colors[k])
        ET.SubElement(bar, "title").text = f"Class {label}: {gain:+d}"
    for i, word in enumerate(("improved", "unchanged", "declined")):
        text(65 + 340*i, 420, f"{counts[i]} classes {word}", 23, colors[i], True)
    text(65, 463, "Source: Jiayi Weng, CIFAR-100 no-imports, test split, bbf62bc. Recount: audit.py.", 17)
    out = HERE.parents[1] / "imgs" / HERE.name / "by-class.svg"
    out.parent.mkdir(exist_ok=True, parents=True)
    ET.indent(root)
    ET.ElementTree(root).write(out, encoding="utf-8", xml_declaration=True)


data = read("predictions.csv.gz")
assert len(data) == len({r["source_row"] for r in data}) == 10000
assert Counter(int(r["label"]) for r in data) == Counter({c: 100 for c in range(100)})
sizes = Counter()
for item in read("payloads.tsv"):
    sizes[item["model"]] += int(item["bytes"])
for item in read("scores.tsv"):
    name = item["model"]
    preds = bytes(int(row[name]) for row in data)
    correct = sum(row[name] == row["label"] for row in data)
    assert hashlib.sha256(preds).hexdigest() == item["prediction_sha256"]
    assert correct == int(item["correct"]) and sizes[name] == int(item["deployed_bytes"])
    print(name, sizes[name], "bytes", correct, "correct")

for old, new in [("columns256", "pairs256"), ("columns1024", "pairs1024")]:
    assert sizes[old] == sizes[new]
    correct = Counter()
    by_class = {}
    for row in data:
        c = int(row["label"])
        old_ok, new_ok = row[old] == row["label"], row[new] == row["label"]
        correct[old_ok, new_ok] += 1
        record = by_class.setdefault(c, [0, 0])
        record[0] += old_ok
        record[1] += new_ok
    diff = {key: b - a for key, (a, b) in by_class.items()}
    print(old, "to", new, correct, "labels changed", sum(row[old] != row[new] for row in data))
    print("classes up/flat/down", sum(d>0 for d in diff.values()), sum(d==0 for d in diff.values()),
          sum(d<0 for d in diff.values()))
    if old == "columns256":
        chart(diff)
        with (HERE / "classes.csv").open("w", newline="") as output:
            writer = csv.writer(output, lineterminator="\n")
            writer.writerow(["class_id", old, new, "change"])
            for c in sorted(by_class):
                writer.writerow([c, *by_class[c], diff[c]])
