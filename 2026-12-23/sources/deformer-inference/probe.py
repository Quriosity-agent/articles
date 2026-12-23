"""Exercise DeFormer's actual CLI with a tiny random network, not trained weights.

From facebookresearch/DeFormer at 4799017, with the inference dependencies installed:
    PYTHONPATH=. python /path/to/probe.py
Optionally pass --plot weights.png (requires matplotlib).
"""
import argparse
import tempfile
from pathlib import Path
from unittest.mock import patch

import soundfile as sf
import torch

from deformer import DeFormer, DeFormerConfig, Separator, cli, export_checkpoint


def plot_weights(separator, path):
    import matplotlib.pyplot as plt

    sr = separator.cfg.sample_rate
    seg = separator.cfg.segment_samples
    n = 9 * sr
    starts = separator._window_starts(n)
    weights = torch.zeros(len(starts), n)
    for row, start in zip(weights, starts):
        row[start:start + seg] = torch.hann_window(seg).clamp_min(0.01)
    shares = weights / weights.sum(0)
    t = torch.arange(n) / sr
    colors = ["#26629a", "#0d877c", "#d68b2f", "#844f87"]
    fig, (a, b) = plt.subplots(2, 1, figsize=(10, 4.9), sharex=True, layout="constrained")
    for i, start in enumerate(starts):
        a.barh(i, seg / sr, left=start / sr, color=colors[i], height=0.76)
        a.text((start + seg / 2) / sr, i, f"{start / sr:g} to {(start + seg) / sr:g} s",
               ha="center", va="center", color="white", weight="bold")
    a.set_yticks(range(4), ["A", "B", "C", "D"])
    a.invert_yaxis()
    a.set_title("Four 4-second windows on a 9-second file", loc="left", weight="bold")
    b.stackplot(t[::100].numpy(), shares[:, ::100].numpy(), colors=colors)
    b.set_title("Share of each output sample after normalization", loc="left", weight="bold")
    b.set_yticks([0, 0.5, 1], ["0%", "50%", "100%"])
    b.set(xlim=(0, 9), ylim=(0, 1), xticks=range(10), xlabel="Time (seconds)")
    for ax in (a, b):
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(length=0, pad=7)
        for x in (5, 6):
            ax.axvline(x, color="#292b32", ls="--", lw=1)
    fig.savefig(path, dpi=160)


def run(folder, plot):
    torch.manual_seed(7)
    torch.set_num_threads(2)
    cfg = DeFormerConfig(dims=[4, 16, 32], slot_width=32, n_demix_layers=1)
    ckpt = folder / "random.pt"
    export_checkpoint(DeFormer(cfg), ckpt)
    rate = 48000
    t = torch.arange(rate * 9) / rate
    audio = 0.1 * torch.sin(2 * torch.pi * t[:, None] * torch.tensor([220, 330]))
    src = folder / "cue.wav"
    sf.write(src, audio.numpy(), rate, subtype="FLOAT")

    def trace(model, inputs, output):
        shapes.append(tuple(output.shape))

    def load(*args, **kwargs):
        model = original_load(*args, **kwargs)
        model.register_forward_hook(trace)
        return model

    original_load = cli.load_model
    results = []
    for mode in ("all", "vocals"):
        shapes = []
        dst = folder / mode
        args = ["--ckpt", str(ckpt), "--device", "cpu", "-o", str(dst), str(src)]
        with patch.object(cli, "load_model", load):
            cli.main(args if mode == "all" else args + ["--stems", mode])
        files = list((dst / "cue").glob("*.wav"))
        assert len(files) == (12 if mode == "all" else 1)
        assert shapes == [(1, 12, 2, 176400)] * 4
        data, sr = sf.read(dst / "cue" / "vocals.wav", dtype="float32")
        assert data.shape == (432000, 2) and sr == rate
        results.append(torch.from_numpy(data))
        print(mode, len(files), "files;", len(shapes), "calls;", shapes[0], data.shape, sr)
    torch.testing.assert_close(*results)
    print("max abs difference:", (results[0] - results[1]).abs().max().item())
    sep = Separator(original_load(ckpt))
    print("starts (seconds):", [s / cfg.sample_rate for s in sep._window_starts(9 * cfg.sample_rate)])
    if plot:
        plot_weights(sep, plot)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--plot", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        run(Path(tmp), args.plot)
