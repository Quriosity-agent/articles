---
source: https://github.com/mino-minomushi/NatuPy
paper: https://github.com/mino-minomushi/NatuPy/blob/1a670c3200bfa291daf37f8d082a164c81fd90ea/paper/NatuPy_paper_en.pdf
revision: 1a670c3200bfa291daf37f8d082a164c81fd90ea
date: 2026-12-29
tested: 2027-01-01
---

# NatuPy’s 19-Point Breast Simulation: Why a 0.985 Correlation Still Leaves an 18% Gap

[中文版](2026-12-29-natupy-breast-motion.md) · [NatuPy 0.1.0](https://github.com/mino-minomushi/NatuPy) · [Ru’s technical report](https://github.com/mino-minomushi/NatuPy/blob/1a670c3200bfa291daf37f8d082a164c81fd90ea/paper/NatuPy_paper_en.pdf) · Released December 29, 2026; retested January 1, 2027

A runner looks stiff if the chest rises and falls as one rigid piece. A spring on a bone can introduce a little lag. But how far down should the tissue travel at foot strike? Should the skin near the collarbone follow it?

I ran NatuPy’s [character binding example](https://github.com/mino-minomushi/NatuPy/blob/1a670c3200bfa291daf37f8d082a164c81fd90ea/examples/character.py) on a Mac. At frame 5, the vertex at the tip moved an extra **8.2 mm** upward, the vertex above it moved **2.9 mm**, and the one near the collarbone moved **0 mm**. Five frames later the first two moved down by 12.2 and 11.6 mm. These offsets are added *after* skeletal skinning. The example uses a synthetic motion, three test vertices and a softness setting of 1.3, not a recording of a person.

Those few lines of output tell me more about the library than a polished render would. **The ratio of motion between two places on the same surface changes over time.** Translating the whole patch on a single bone cannot produce that effect.

![Finite-element displacement during running, with the 19 output locations in white](imgs/natupy-breast-motion/banner.png)

*Source: [NatuPy](https://github.com/mino-minomushi/NatuPy/blob/1a670c3200bfa291daf37f8d082a164c81fd90ea/docs/banner.png) ([MIT](imgs/natupy-breast-motion/LICENSE)). Color shows finite-element displacement from standing. The white dots mark the 19 samples on one side. This particular running sequence was used for fitting.*

## What makes it cheap enough for Python?

The author divided soft tissue on one adult body shape into **2,688 hexahedral elements**. The finite-element model went through bows, twists, squats, landings, walks and runs. The author then fitted a much smaller set of equations to the simulated motion. The repository ships those equations, their coefficients and some reference displacements. The original finite-element solver is absent.

During playback, nobody has to tell the library when the character starts running. An [input helper](https://github.com/mino-minomushi/NatuPy/blob/1a670c3200bfa291daf37f8d082a164c81fd90ea/src/natupy/drive.py) turns chest poses into three vectors: gravity minus linear acceleration, angular velocity and angular acceleration. An arm swing value completes the input. At push-off, the rib cage accelerates upward while the tissue lags behind. As the rib cage slows, the tissue may still be moving up. Two frames with identical skeletal poses can look different because the last foot strike left the tissue moving at different speeds.

The [solver](https://github.com/mino-minomushi/NatuPy/blob/1a670c3200bfa291daf37f8d082a164c81fd90ea/src/natupy/model.py) tracks five coupled degrees of freedom. Twelve one-sided constraints behave like elastic straps: they exert little pull while slack, then resist further motion as they tighten. These are fitted mathematical constraints. You cannot identify each one with a particular anatomical structure or garment seam.

The model maps that state to three displacement components at each of 19 locations. It also learns to compensate for errors using recent input. [Four lag paths for 49 combinations of inputs produce 196 features](https://github.com/mino-minomushi/NatuPy/blob/1a670c3200bfa291daf37f8d082a164c81fd90ea/docs/MODEL.md). A regression estimates how much to adjust the displacement. That last step is particularly vulnerable when a shot looks nothing like the fitting sequences.

![Front and side views of the 19 points, with N3 at the tip](imgs/natupy-breast-motion/points.svg)

*Source: [the author’s point layout](https://github.com/mino-minomushi/NatuPy/blob/1a670c3200bfa291daf37f8d082a164c81fd90ea/docs/points.svg). The 19 points are outputs, not 19 springs. Each side has its own instance. The right uses a mirrored model.*

## Where the curves part company

I picked a row in the [validation table](https://github.com/mino-minomushi/NatuPy/blob/1a670c3200bfa291daf37f8d082a164c81fd90ea/validation/results.csv) with no warning about the reference simulation: 743.54 mL per side, a regular bra and a running input held out of fitting. I followed the author’s procedure, running four cycles and taking all 111 samples from the fourth. Here is the vertical displacement at N3, the tip.

![Vertical displacement at N3 over a running cycle, comparing the saved reference with the local replay](imgs/natupy-breast-motion/run.png)

*Solid: the finite-element reference saved in the repository. Dashed: my local NatuPy replay. Dots mark each curve’s minimum and maximum. [Replay and plotting script](sources/natupy-breast-motion/replay.py)*

Look at the first trough. The solid line falls **28.06 mm** below standing height. The dashed line bottoms out at **19.65 mm**, about 12 milliseconds later. At the last peak, the dashed line also falls about 5 mm short. Together those differences shrink the full excursion from 73.69 mm to 60.30 mm, a loss of **18.2%**.

The two traces still have a Pearson correlation of **0.985**. Multiply every value in a curve by 0.8 and its correlation with the original will still be 1. Timing can look convincing even when the motion lacks weight. In the 400 mL unsupported case, the very same running input produced the opposite error: the range grew from 57.37 mm to 61.08 mm. Turning up the amplitude across every shot would make that case worse.

### What does the 0.61 mm figure measure?

I ran the [official validation script](https://github.com/mino-minomushi/NatuPy/blob/1a670c3200bfa291daf37f8d082a164c81fd90ea/validation/validate.py). All 16 running comparisons and 36 dance comparisons matched the published numbers. A separate suite of 92 tests passed. This reproduces a comparison against saved data. I did not rerun the finite-element solver or compare the output with human subjects.

**The 0.61 mm result comes from 21 previously unevaluated combinations of volume and support in one gentle dance.** For each combination the script computes a root mean square error across 19 points, three coordinate components and all scored frames. It averages the resulting 21 numbers. These are not 21 people, and the figure places no ceiling on the error at a single point. In the running example above, a 2.43 mm component RMSE coexists with a 13.39 mm error in one point’s vertical range.

The technical report contains a useful warning about the history correction. It helped in 15 of those 21 dance cases. The other six deteriorated enough to raise the mean error from 0.602 to 0.607 mm. For a production test I would keep a reel of the worst shots. That would tell an animator where to intervene more reliably than the average score.

## The cost on an M4 Pro

I used an Apple M4 Pro and Python 3.15.1 with the same settings as the chart. I resampled the input signals by periodic linear interpolation, warmed up for three cycles, then measured seven batches of five cycles each. The table reports the median of the seven per-frame averages. Both sides ran sequentially; I did not double the single-side time.

| Input rate | One side per frame | Both sides per frame | Both sides per second of animation |
|---|---:|---:|---:|
| 30 fps | 0.684 ms | 1.394 ms | 41.8 ms |
| 60 fps | 0.465 ms | 0.909 ms | 54.5 ms |
| 120 fps | 0.340 ms | 0.684 ms | 82.1 ms |

Why does a frame get cheaper as the frame rate rises? Each integration step advances at most 2 ms. One frame takes 17 substeps at 30 fps, nine at 60 and five at 120. At higher rates the solver still has to convert state into 19 output displacements more often per second, so the last column rises.

At 60 fps, computing both sides consumed about **5.5%** of a 16.67 ms frame budget. I timed only the loop calling `step()`. Pose extraction, mesh deformation, cloth collisions and rendering are extra. To repeat the test, run `python3 validation/validate.py --check` from the root of [revision 1a670c3](https://github.com/mino-minomushi/NatuPy/tree/1a670c3200bfa291daf37f8d082a164c81fd90ea), then run the [benchmark script](sources/natupy-breast-motion/replay.py) from there with Python 3.10 or later. Pass `--plot run.png` to plot the original sampling rate instead of measuring time. Only the plot needs Matplotlib.

## The shot I would test first

I would lock the camera in profile and have an adult character in a fitted shirt run a few steps, stop and turn. Keep the performance identical for three takes: straight skeletal skinning, one bone driven by N3, then a mesh weighted by distance to all 19 points. Does the shirt silhouette move as a block at foot strike? Does it separate from the skin as the runner stops? Disable any existing springs in that region for the last two takes so the same impact doesn't register twice. This is a proposed shot test. My local tests covered the numbers and binding example, not a full character render.

The key step in the [binding guide](https://github.com/mino-minomushi/NatuPy/blob/1a670c3200bfa291daf37f8d082a164c81fd90ea/docs/USAGE.md) is to calculate weights once in the rest pose. Each frame, rotate the weighted local offsets into the coordinate system of the skinned vertices before adding them. A tight garment could start with the same offsets. Folds and collisions in loose fabric still need separate treatment. [Humanoit’s foot model](../2026-12-18/2026-12-18-humanoit-feet-en.md) deals with ground contact. [Physika’s cloth simulation](../2026-12-30/2026-12-30-physika-blender-cloth-benchmarks-en.md) handles how cloth folds. NatuPy answers a narrower question: given this motion of the rib cage, how will these 19 locations follow?

The library supports nine discrete volumes and four support conditions. Some sports bra references suffer from crushed elements or cloth self-intersection. Raised arms, external pressure and lying down are outside the model’s scope. **In a close-up of a character folding her arms across her chest, contact is the whole point of the shot.** Adjusting softness changes how the surface moves but tells the model nothing about where an arm touches it. I would author that contact deformation separately and use NatuPy for the run.
