"""Run from DeFormer 4799017: python audit.py /path/to/deformer_s.pt
Uses synthetic non-musical noise only. No training and no audio downloads.
"""
import csv
import hashlib
import json
import platform
import statistics
import subprocess
import sys
import tempfile
import time
from collections import Counter, defaultdict
from dataclasses import replace
from pathlib import Path

import torch
from deformer import DeFormer, Separator, load_model, write_audio
from deformer.data import MixtureDataset, Track, write_manifest
from scripts.prepare_stems import describe

torch.set_num_threads(4)
torch.manual_seed(123)
ckpt = Path(sys.argv[1])
with ckpt.open("rb") as f:
    digest = hashlib.file_digest(f, "sha256").hexdigest()
assert digest == "b29e871046261030f0d8a589d7d5f6db57b5779897cd9c0c4ede0c9f18dd2718"
net = load_model(ckpt, device="cpu")
cfg = net.cfg
slots = cfg.sources
report = dict(revision=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
              checkpoint_sha256=digest, checkpoint_bytes=ckpt.stat().st_size,
              python=platform.python_version(), torch=str(torch.__version__),
              device="cpu", threads=torch.get_num_threads(),
              parameters=sum(p.numel() for p in net.parameters()), slots=slots)
if sys.platform == "darwin":
    report["cpu"] = subprocess.check_output(["sysctl", "-n", "machdep.cpu.brand_string"], text=True).strip()

# Count mapping rows, not audio files or duration. Group co-occurrence by song ID.
categories = Counter()
types = defaultdict(set)
with open("assets/moisesdb/moisesdb_k12_map.csv", newline="") as f:
    rows = list(csv.DictReader(f))
for row in rows:
    if row["slot"] == "vocals":
        categories[row["track_type"]] += 1
        types[row["uuid"]].add(row["track_type"])
leads = {"lead_male_singer", "lead_female_singer"}
both = sum("background_vocals" in x and bool(x & leads) for x in types.values())
report["mapping"] = dict(rows=len(rows), song_ids=len({r["uuid"] for r in rows}),
                         vocal_rows=sum(categories.values()), vocal_types=categories,
                         song_ids_with_vocals=len(types), song_ids_with_lead_and_backing=both)

# Send four test filenames through the upstream preparer and validation loader.
sr, n = cfg.sample_rate, cfg.segment_samples
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    take = root / "test"
    take.mkdir()
    samples = {}
    for name in ["vocals_lead", "vocals_backing", "lead_vocals", "backing_vocals"]:
        samples[name] = torch.randn(2, n) * 0.04
        write_audio(take / (name + ".wav"), samples[name], sr)
    song, stems, skipped = describe((root, take.name))
    manifest = root / "test.jsonl"
    write_manifest([Track(song, "val", True, stems)], manifest)
    item = MixtureDataset(str(manifest), str(root), slots, n, sr, 1, augment=None)[0]
    target = item["targets"][slots.index("vocals")]
    err = (target - (samples["vocals_lead"] + samples["vocals_backing"])).abs().max().item()
    report["preparation"] = dict(accepted={s.path:s.slot for s in stems}, skipped=skipped,
                                 present_slots=int(item["present"].sum()), max_sum_error=err)
    assert len(stems) == len(skipped) == 2 and item["present"].sum() == 1 and err == 0

# Time the in-memory separator, with model loading, file I/O and resampling excluded.
mix = item["mix"]
sep = Separator(net)
calls = []
hook = net.register_forward_hook(lambda m, x, out: calls.append(list(out.shape)))
def once():
    start = time.perf_counter()
    out = sep.separate_tensor(mix)
    return out, round(time.perf_counter() - start, 4)

out, warmup = once()
times = []
for _ in range(3):
    out, sec = once()
    times.append(sec)
    assert torch.isfinite(out).all()
hook.remove()
assert calls == [[1, 12, 2, n]] * 4
report["inference"] = dict(sample_rate=sr, input_seconds=n/sr, output_shapes=calls,
                           warmup_s=warmup, seconds=times, median_s=statistics.median(times))

# The same 12 slots, but rename the text of the third output. No optimization.
names = ["lead_vocals" if s == "vocals" else s for s in slots]
renamed = DeFormer(replace(cfg, sources=names)).eval()
renamed.load_state_dict(net.state_dict(), strict=True)
second = Separator(renamed).separate(mix, sr, stems=["lead_vocals"])
diff = (second["lead_vocals"] - out[slots.index("vocals")]).abs().max().item()
report["renamed_slot"] = dict(strict_load=True, max_sample_difference=diff)
assert diff == 0
del renamed

# A thirteenth slot changes both the shared bottleneck and the final readout.
extra = DeFormer(replace(cfg, sources=names + ["backing_vocals"])).eval()
a, b = net.state_dict(), extra.state_dict()
changed = {k: [list(a[k].shape), list(b[k].shape)] for k in a if k in b and a[k].shape != b[k].shape}
missing = sorted(b.keys() - a.keys())
errors = {}
for strict in (True, False):
    try:
        extra.load_state_dict(a, strict=strict)
    except RuntimeError as e:
        errors[str(strict)] = str(e).count("size mismatch for ")
assert len(changed) and errors == {"True": len(changed), "False": len(changed)}
report["extra_slot"] = dict(parameters=sum(p.numel() for p in extra.parameters()),
                            changed=changed, missing=missing, extra_keys=sorted(a.keys()-b.keys()),
                            size_errors_by_strict=errors)
print(json.dumps(report, indent=2))
