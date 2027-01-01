"""Run from a NatuPy 1a670c3 checkout: python3 /path/to/replay.py [--plot run.png]."""
import argparse
import platform
import statistics
import sys
from pathlib import Path
from time import perf_counter

sys.path.insert(0, str(Path.cwd() / "validation"))
import validate as ref


def compare():
    fem = ref.table(ref.HERE / "fem" / "743.54_bra_run_unseen.csv")
    model = ref.last_lap(743.54, "bra", "run_unseen")
    traces = [[row[ref.TIP] for row in data] for data in (fem, model)]
    for name, y in zip(("FEM", "NatuPy"), traces):
        print(f"{name}: {len(y)} samples, {min(y):.4f} to {max(y):.4f} mm,"
              f" range {max(y) - min(y):.4f} mm")
    print("Pearson r:", statistics.correlation(*traces))
    return traces


def time_steps(fps, sides):
    # Resample the drive, not the output. Wrap the last interval to the first sample.
    rows = [r[1:] for r in ref.table(ref.HERE / "run_unseen.csv")]
    n = round(fps * ref.PERIOD["run_unseen"])
    lap = []
    for i in range(n):
        j, rem = divmod(i * len(rows), n)
        a, b = rows[j], rows[(j + 1) % len(rows)]
        *drive, arm = [x + (y - x) * rem / n for x, y in zip(a, b)]
        lap.append((1 / fps, drive, arm))

    models = [ref.SwayModel(743.54, "bra", adult=True, side=s) for s in sides]

    def advance():
        for args in lap:
            for model in models:
                model.step(*args)

    for _ in range(3):
        advance()
    timings = []
    for _ in range(7):
        start = perf_counter()
        for _ in range(5):
            advance()
        timings.append((perf_counter() - start) * 1000 / (5 * n))
    print(f"{fps} fps {sides}: {statistics.median(timings):.4f} ms/frame (median)",
          [round(t, 4) for t in timings])


def plot(path, traces):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(10, 5.1))
    fig.subplots_adjust(left=0.09, right=0.97, top=0.75, bottom=0.17)
    fig.text(0.045, 0.89, "Vertical displacement of N3 during one running cycle",
             fontsize=18, weight="bold", color="#172b3a")
    fig.text(0.045, 0.81, "743.54 mL  /  bra  /  run_unseen  /  fourth cycle", fontsize=11, color="#455b6d")
    for y, name, color, style in zip(traces, ("FEM", "NatuPy"), ("#006d77", "#c14622"), ("-", "--")):
        x = [i * ref.PERIOD["run_unseen"] * 1000 / len(y) for i in range(len(y))]
        ax.plot(x, y, style, lw=2.6, color=color, label=f"{name}   {max(y) - min(y):.2f} mm")
        for v in (min(y), max(y)):
            ax.scatter(x[y.index(v)], v, s=56, facecolor=color, edgecolor="white", zorder=4)
    ax.legend(loc="upper left", bbox_to_anchor=(0.64, 1.04), framealpha=1, edgecolor="none",
              title="Peak-to-peak range", fontsize=11, title_fontsize=10)
    ax.set(xlim=(0, x[-1]), ylim=(-35, 55), xlabel="Time (ms)", ylabel="Vertical offset (mm)")
    ax.grid(axis="y", color="#d5dfe6", lw=0.8)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=7, colors="#455b6d")
    fig.savefig(path, dpi=170)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plot", type=Path, help="Write a chart instead of timing (needs matplotlib)")
    args = parser.parse_args()
    print(platform.platform(), platform.python_version())
    traces = compare()
    if args.plot:
        plot(args.plot, traces)
    else:
        for rate in (30, 60, 120):
            for sides in ("L", "LR"):
                time_steps(rate, sides)
