---
source: https://x.com/BeyondTheBoxCN/status/2138092714302542075
demo: https://x.com/ravisparikh/status/2137637143711531039
repository: https://github.com/voyager-so/physika
release: https://github.com/voyager-so/physika/releases/tag/v0.4.2
benchmarks: https://github.com/voyager-so/physika/blob/v0.4.2/docs/benchmarks.md
date: 2026-12-30
---

# How Much Faster Is Physika in Blender? An 8.5× Win for Jelly, a Loss for a Handkerchief on Mac

[中文](2026-12-30-physika-blender-cloth-benchmarks.md) · December 30, 2026 · [BeyondTheBoxCN](https://x.com/BeyondTheBoxCN/status/2138092714302542075) · [Ravi Parikh’s demo](https://x.com/ravisparikh/status/2137637143711531039) · [Physika v0.4.2](https://github.com/voyager-so/physika/releases/tag/v0.4.2)

Two green jellies land on plates. The timer on the right stops at 8.3 seconds. The one on the left reaches 45.2. Pause there, divide the numbers and Physika looks about 5.4 times as fast. So why does the caption say 8.5×?

Let the video run for another second.

![Two frames from the same demo. Blender’s timer is still running at 45.2 seconds and stops at 70.3. Physika reads 8.3 in both frames.](imgs/physika-blender-cloth-benchmarks/jelly-timers.jpg)

*Frames at 2.83 and 3.67 seconds in the [launch video](https://x.com/ravisparikh/status/2137637143711531039). Each half is a complete comparison. The fine print lists four AMD EPYC 7R13 threads for Blender and an NVIDIA L4 for Physika.*

The 45.2 seconds in the [Chinese post](https://x.com/BeyondTheBoxCN/status/2138092714302542075) was an intermediate reading. The final ratio is **70.3 ÷ 8.3 ≈ 8.47×**. That times a bake: computing and caching how the object moves and deforms from frame to frame. Shading, lighting and rendering the final shot are separate costs. I checked the frames, read the 0.4.2 source and recalculated the published timings. I did not rerun the GPU benchmarks.

## Where does 28× come from?

The [launch post](https://x.com/ravisparikh/status/2137637143711531039) advertises up to 28×. The closest match in the [timing table](https://github.com/voyager-so/physika/blob/v0.4.2/docs/benchmarks.md#how-long-it-takes) is a 5,041-point cloth falling on sharp spikes. Blender needed quality 80 and took 120.2 seconds. Physika took about 4.3 seconds. The authors report 27.8×. A wide robe actually reaches 30.8×, but both programs ran just once for that row, and the authors say the Blender robe looked wrong. Neither shot is a good proxy for everyday costumes.

The comparison also changes here. Blender 5.2.1 ran on **eight CPU threads** against one L4 in the same machine. Of 61 cloth scenes, the authors found no passing Blender setup for 19 and could only get two others to pass on four threads. That left 40. They chose the fastest settings that passed during timing, generally reporting the median of three runs. The time spent finding those settings is excluded. One scene with a stray vertex stayed in the table even though Physika failed its own check.

| Shot | Blender | Physika | Authors’ visual preference |
| --- | ---: | ---: | --- |
| 306-point handkerchief over a bottle | 0.5 s | 1.9 s | Similar |
| Walking in a T-shirt | 39.7 s | 12.0 s | Similar |
| Long leather coat, worn open | 51.7 s | 12.9 s | Blender kept it on the shoulders |
| Heavy blanket over someone turning in bed | 84.2 s | 7.5 s | Blender gave softer folds |
| Cape tied at the neck, running | 125.7 s | 6.6 s | Similar |

Which number should you budget for?

- **A typical shot in the table.** Physika finished first in 34 of 40. Dividing Blender time by Physika time for each published row gives a median of about **1.65×**. The authors report 1.6× to one decimal place. For the ten scenes above 5,000 points the median was **4.2×**.
- **One serial batch of all 40.** The columns sum to 1,679.3 and 228.8 seconds, a **7.34×** ratio. That robe alone accounts for 699.9 seconds in Blender. Drop it from both totals and the ratio falls to **4.75×**. This is arithmetic on the published table, not a separate batch run.
- **A Mac mini workflow.** The authors’ [same-machine Mac test](https://github.com/voyager-so/physika/blob/v0.4.2/docs/benchmarks.md#on-a-mac) used a ten-core M2 Pro with 16 GB of memory. Physika was **slower in 18 of 21** scenes below roughly 4,000 points. The handkerchief took Blender 0.4 seconds and Physika 4.3. The project has [Metal and CUDA code paths](https://github.com/voyager-so/physika/tree/v0.4.2/cloth/src/card) and [supports Apple silicon](https://github.com/voyager-so/physika/blob/v0.4.2/docs/cloth.md#which-computer-it-needs). The authors don’t yet have a fair large-cloth comparison on Mac.

## Should adding geometry make silk heavier?

![Red silk sliding past the chin and gathering around the shoulders of a statue](imgs/physika-blender-cloth-benchmarks/silk.jpg)

*Red silk in the Physika demo. Whether the chin catches the cloth is a contact problem. How it folds over the shoulders also depends on the fabric.*

Take one square meter of fabric weighing 200 grams. An artist increases the vertex count from 1,000 to 4,000 for finer wrinkles. Leave a fixed mass of 0.2 grams per vertex and the cloth goes from 200 to 800 grams. A request for more detail has changed the weight of the prop.

[Physika’s mass calculation](https://github.com/voyager-so/physika/blob/v0.4.2/cloth/src/solver.cpp#L619-L637) shows one way around that problem. The variable `twice` is twice the area of a triangle. Each corner gets `density × twice / 6`. Add the three contributions and you get mass per unit area times area. Split a triangle into four without changing the material or total area, and the cloth still weighs 200 grams. Resolution can still affect the folds, but the artist no longer has to compensate for extra mass.

The [solver](https://github.com/voyager-so/physika/blob/v0.4.2/cloth/src/solver.cpp#L1-L7) puts inertia, stretch, bending, contact and friction into one minimization problem and iteratively corrects vertex positions with Newton’s method. [Soft bodies](https://github.com/voyager-so/physika/blob/v0.4.2/docs/soft-body.md) have a different consideration: objects with an interior, such as jelly, are treated as solids that resist changes in volume when compressed. That helps explain how a different bake button can change the shape of the result in the same Blender file.

## What’s a usable first take worth?

![Several cushions collide as they land on a sofa](imgs/physika-blender-cloth-benchmarks/sofa.jpg)

*Cushions from the [same demo](https://x.com/ravisparikh/status/2137637143711531039). A still can hide a momentary intersection. Check the frames on both sides of contact.*

In the [61 cloth scenes](https://github.com/voyager-so/physika/blob/v0.4.2/docs/benchmarks.md#cloth-against-blender), Physika passed 58 on the first bake. Blender passed eight with default settings plus self-collision, 17 on a single bake of the authors’ preconfigured files and 42 after scene-specific tuning that went as far as 47 settings.

The test allows some shallow penetration. The authors also list six shots that passed Physika’s checks but missed the intended action. The coat slipped off the shoulders, running trousers bunched into shorts and towels stacked like boards. **A test for cloth cutting through a body doesn’t know the director wants the coat to stay on.**

For [59 separate soft-body scenes](https://github.com/voyager-so/physika/blob/v0.4.2/docs/benchmarks.md#soft-bodies-against-blender), the authors explicitly decline to report comparable timings across the set. By their visual judgment, identical starting settings gave Physika 41 wins and 18 ties. Once Blender could be tuned per scene, including switching to Cloth with internal springs or pressure, the split became four Physika wins, 50 ties and five Blender wins. That’s a different proposition for an experienced animator and for an agent that has to discover those settings.

For an agent testing a curtain, I’d preserve the original file. With the extension installed, the [CLI](https://github.com/voyager-so/physika/blob/v0.4.2/docs/cloth.md#command-line-and-python) can bake a cloth object named `Curtain` into a separate file:

```sh
physika doctor --json
physika bake curtain.blend --cloth "Curtain" -o curtain-baked.blend --json
```

Check the device and cache, then inspect the curtain opening, bunching and settling from two cameras. For a costume, add a curve tracking the collar relative to the shoulders. Flag frames outside the intended range and have an artist review the surrounding motion. The [0.4.2 release notes](https://github.com/voyager-so/physika/releases/tag/v0.4.2) specifically address caches going missing on the first save, so close the file, reopen it and scrub the timeline.

On a Mac, I’d start a low-poly tablecloth in native Blender. For a cape at full sprint, I’d test the shot most likely to break and **start the clock at the first bake, stopping only when the director keeps a take**. A coat that slips off four times faster still needs another pass.
