"""Plot the model's vocal labels from the counts in results.json."""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

m = json.loads(Path(sys.argv[1]).read_text())["mapping"]
counts = m["vocal_types"]
values = [counts[k] for k in ("lead_male_singer", "lead_female_singer", "background_vocals",
                               "other_(vocoder,_beatboxing_etc)")]
assert sum(values) == m["vocal_rows"]
colors = ["#156D6A", "#398E8A", "#C55034", "#826140"]
ink = "#192833"
plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": ink})
fig = plt.figure(figsize=(12, 5.5), facecolor="#FAFAF8")
fig.text(.052, .89, "DeFormer-S    /    MoisesDB label audit", fontsize=13, color="#435866")
fig.text(.05, .773, "Four vocal labels, one output", fontsize=27, weight="bold")
ax = fig.add_axes([.05, .19, .9, .51])
ax.set_xlim(-137, 404)
ax.set_ylim(-.7, 3.7)
ax.axis("off")
for y, label, v, col in zip([3, 2, 1, 0], ["Male lead", "Female lead", "Backing vocals", "Other vocal FX"], values, colors):
    ax.text(-136, y, label, va="center", size=14)
    ax.barh(y, v, height=.57, color=col)
    ax.text(v-7 if v>20 else v+9, y, str(v), color="white" if v>20 else ink,
            va="center", ha="right" if v>20 else "left", weight="bold", size=14)
    ax.plot([max(v+4, 30), 201, 224], [y,y,1.5], color="#83919A", linewidth=1.45)
ax.scatter([224], [1.5], s=48, color=ink, zorder=3)
ax.text(240, 1.8, "vocals", size=25, weight="bold")
ax.text(240, 1.04, f'{sum(values)} mapping rows', size=14)
fig.text(.052, .09, f'{m["song_ids_with_lead_and_backing"]} song IDs include both a lead and a backing part. Counts refer to mapping rows, not audio duration.', size=11.3)
fig.savefig(sys.argv[2], dpi=147)
