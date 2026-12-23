---
source: https://x.com/JamesDa55049936/status/2135571109789778247
repository: https://github.com/NVlabs/nanolize
examples: https://github.com/nanolize/code2video-nano
showcase: https://nanolize.github.io/nanolize-code2video-page/
date: 2026-12-23
---

# How NVIDIA’s nano-code2video Makes a Film: Two Shots and a Closer Look at the 53.2% Saving

[中文](2026-12-23-nanolize-code2video.md) · December 23, 2026 · [路遥 / X](https://x.com/JamesDa55049936/status/2135571109789778247)

At 39.8 seconds the space elevator docks. The director wants the audience to wait another half second. Where would you make the change?

Start with [audio.py](https://github.com/nanolize/code2video-nano/blob/701287507fbae9b01802431abd4f904e9cea17bf/wandering-earth-elevator/with-skill/audio.py#L1-L3). The file opens with a cue called `DOCK = 39.8`. The impact sound, the score and the camera all take timing from it. Move the sound alone and the picture gets ahead. Change the constant alone and the rest of the move may still feel wrong. Following that number through the project reveals both the appeal and the cost of making a film in code.

## Two repositories, different jobs

[NVlabs/nanolize](https://github.com/NVlabs/nanolize) includes tools for shrinking existing codebases. The [nano-code2video skill](https://github.com/NVlabs/nanolize/blob/b184db3dbd47c0a0b7ee6bf2fb9164c314239319/nano-skill/nano-code2video/SKILL.md) is a production guide for a coding agent, with six technical references and a browser capture script. There’s no new text-to-video model here. The skill changes how an agent organizes a project, previews shots and checks the finished file.

[The companion repository](https://github.com/nanolize/code2video-nano) contains the briefs and rendering sources. Two of the 21 briefs were each tested with two models, giving **23 comparisons and 46 versions**. Each pair uses the same coding model on the same brief, with and without the skill. Neither side is a video diffusion price benchmark.

The guide asks the agent to read only the relevant stack references, set the delivery specs up front, turn repeated parts into functions and describe shot changes in a table. It recommends inspecting six to eight keyframes together before committing to a full render. These choices could reduce repeated context reads, setup troubleshooting and render iterations. The comparison doesn’t isolate the contribution of each.

## Shot one: Is the elevator rising or is Earth falling away?

| Without the skill | With the skill |
|---|---|
| ![Baseline elevator preview](imgs/nanolize-code2video/lift-base.webp) | ![Elevator preview with the skill](imgs/nanolize-code2video/lift-skill.webp) |

*Source: [Wandering Earth Elevator showcase](https://nanolize.github.io/nanolize-code2video-page/#wandering-earth-elevator). These are the project’s preview images, not local renders or a blind comparison of matched frames.*

The [prompt and execution contract](https://github.com/nanolize/code2video-nano/blob/701287507fbae9b01802431abd4f904e9cea17bf/wandering-earth-elevator/PROMPT.md) share a file. The opening request specifies 60 seconds at 4K. The contract immediately overrides it with **45 seconds at 1920 × 1080 and 24 fps, or 1,080 frames**. Both versions use the latter. Reading only the creative prompt would give a very different impression of the rendering workload.

The skill version has three source files. Three choices in them stand out.

**Coordinate altitude and camera movement.** The [SHOTS table in scene.py](https://github.com/nanolize/code2video-nano/blob/701287507fbae9b01802431abd4f904e9cea17bf/wandering-earth-elevator/with-skill/scene.py#L45-L77) records altitude, camera distance, azimuth, vertical offset, tilt, focal length and a heading adjustment at each time. Cubic interpolation fills in the gaps. The code samples climb velocity 24 times per second and checks that it never goes negative. That catches an accidental dip in the ascent, not a poor composition.

**Move the ground away.** The [scene transforms](https://github.com/nanolize/code2video-nano/blob/701287507fbae9b01802431abd4f904e9cea17bf/wandering-earth-elevator/with-skill/scene.py#L89-L96) lower the parent nodes carrying the ground and Earth. Above 30 kilometers, they also progressively shrink them. The same shot can inspect nearby machinery and eventually fit the planet in frame. What matters is the relative motion of the ground, camera and elevator. This is cinematic staging, not a real-time orbital simulation.

**Share cues between picture and sound.** The scene imports timing constants from the audio script. Docking is both a row in the camera table and a cue for impacts and music. Now consider the director’s request. The camera node after 39.8 seconds is at 40.4. Move docking to 40.3 and a 0.6-second transition collapses to 0.1 seconds. The sound can remain in sync while the camera suddenly races ahead. I’d retime the neighboring nodes and watch the whole approach before signing off.

The [render script](https://github.com/nanolize/code2video-nano/blob/701287507fbae9b01802431abd4f904e9cea17bf/wandering-earth-elevator/with-skill/render.sh) sends the shot to Blender Cycles as a PNG sequence, synthesizes stereo sound and encodes with FFmpeg. It checks frame count, duplicates, luminance changes, stream durations and audio peaks before renaming the pending file. **The agent can spend less time building and revising the project. Cycles still has 1,080 frames to render.**

## Shot two: Why a lamp takes two seconds to appear

| Without the skill | With the skill |
|---|---|
| ![Baseline alley preview](imgs/nanolize-code2video/rain-base.webp) | ![Alley preview with the skill](imgs/nanolize-code2video/rain-skill.webp) |

*Source: [Slow Light in a Rainy Alley](https://nanolize.github.io/nanolize-code2video-page/#slow-light-in-a-rainy-alley). Play the pair together to compare the timing of the light on the walls and puddles.*

This [Three.js brief](https://github.com/nanolize/code2video-nano/blob/701287507fbae9b01802431abd4f904e9cea17bf/slow-light-in-a-rainy-alley/PROMPT.md) sets the speed of light to five meters per second. A camera ten meters from the bulb sees it switch on about two seconds late. A brick six meters from the lamp and nine from the camera becomes visibly illuminated after about three seconds: the light has traveled fifteen meters.

The [shader](https://github.com/nanolize/code2video-nano/blob/701287507fbae9b01802431abd4f904e9cea17bf/slow-light-in-a-rainy-alley/with-skill/scene.js#L529-L549) compares that two-leg path with the distance light has covered. Move the camera and the second leg changes. Even if the lamp stays put, the visible boundary of the light changes. An expanding bright sphere centered on the lamp would give the wrong result.

Next, [draw(t)](https://github.com/nanolize/code2video-nano/blob/701287507fbae9b01802431abd4f904e9cea17bf/slow-light-in-a-rainy-alley/with-skill/scene.js#L745-L779) places the camera and updates the action. Separate passes handle reflections, the wet ground and the main view, followed by fog, bloom and grading. [capture.cjs](https://github.com/nanolize/code2video-nano/blob/701287507fbae9b01802431abd4f904e9cea17bf/slow-light-in-a-rainy-alley/with-skill/capture.cjs) converts frame indices to seconds and distributes them across six browser workers. If frame 20 comes back before frame 19, a queue restores the order before encoding. A slower computer delays delivery, not the lamp.

## Where 53.2% comes from

I extracted the [23 sets of figures](sources/nanolize-code2video/comparisons.csv) from the [showcase](https://nanolize.github.io/nanolize-code2video-page/) and recalculated them two ways. Code size is measured in tokens, not file bytes. Session tokens cover the agent’s work beyond the final source.

| Measure | Baseline total | With skill | Mean of individual reductions | Reduction in total |
|---|---:|---:|---:|---:|
| Code tokens | 787,701 | 304,963 | 51.4% | 61.3% |
| Session tokens | 263,163,006 | 98,525,984 | 68.7% | 62.6% |
| Reported cost, USD | 276.39 | 143.30 | 53.2% | 48.2% |

All three headline percentages check out. The first calculation gives each pair one vote. For a budget covering all 23 runs on each side, expensive baselines carry more weight, so the last column is more useful. **Sixteen comparisons mark at least one cost as estimated. The page doesn’t provide a full production bill covering GPU rental and human review.**

[Neon City](https://nanolize.github.io/nanolize-code2video-page/#neon-city) is instructive. The page reports 74% less code, but only 0.95% fewer session tokens and a 15.47% cost reduction. The elevator went from 26 source files to three, with session tokens down 78.79%. The size of the delivered folder tells you little about how much work the agent did along the way.

Quality is a separate question. Six comparisons explicitly note the absence of blind visual review or independent image scoring. Three pairs have unequal running times. The elevator’s [baseline script](https://github.com/nanolize/code2video-nano/blob/701287507fbae9b01802431abd4f904e9cea17bf/wandering-earth-elevator/no-skill/render.sh) also retains checks that source files haven’t changed and can retry bad frames. Those features might be dispensable for a demo. They can be valuable on an overnight job.

## The test I’d run on the second cut

I’d ask for two revisions: delay docking by half a second and move the alley lamp two meters farther away. Measure time to approval, unintended changes and how much of the previous render can be reused. Both examples default to full-sequence output. Editable source doesn’t automatically give you partial rerenders.

In [NVLabs’ Last Train](../2026-12-07/2026-12-07-sana-video-code-en.md), the question was whether a prop could survive a change of shot. Here the test is more specific: **when the director moves one cue, which lights, movements, sounds and camera beats should follow, and which must stay put?** Preserving those relationships is worth more than a smaller file count.

*Scope: Nanolize `b184db3`, examples `7012875`. I verified the entry point, scene and brief paths for all 46 versions locally and checked the entry scripts with Bash’s syntax checker. I did not render the full films or repeat the agent sessions.*
