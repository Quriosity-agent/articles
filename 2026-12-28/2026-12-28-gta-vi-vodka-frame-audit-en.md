---
source: https://www.flysheep6.com/archives/99217
date: 2026-12-28
---

# GTA VI at 200 FPS on PC? Why One Screenshot Shows Both 40 and 158

[中文](2026-12-28-gta-vi-vodka-frame-audit.md) · December 28, 2026 · [Original post and images: Flysheep](https://www.flysheep6.com/archives/99217)

Look in the top left. Next to a white **40** is a green **158** in parentheses. If you want to know how many times this PC renders the world of GTA VI each second, which number do you trust?

![Ultrawide monitor at 21:52 of elapsed time. The overlay shows 40 (158) fps at the top and DLSS 4× near the bottom.](imgs/gta-vi-vodka-frame-audit/ultrawide-2152.jpg)

The clue is on the same line: **25.3 ms**. Divide 1,000 milliseconds by 25.3 and you get about 39.5 frames per second. Apply the 4× frame generation setting shown in the panel and you get 158.1. **Both counters make sense. One shows the underlying rendering rate. The other counts generated frames too.**

[The Flysheep post](https://www.flysheep6.com/archives/99217) also says output can exceed 200 fps with frame generation and suggests that RTX 3060 owners could try the game. Read those statements together and you might think a 3060 hit 200. The hardware visible in this photo is a Ryzen 7 9800X3D and an **RTX 5090 D**. The author does not label it as a 3060 test.

[Rockstar’s platform list](https://support.rockstargames.com/articles/4QfG4FmZCf5W1gS8jy4UVT/grand-theft-auto-vi-platform-editions-and-versions) names PS5 and Xbox Series X|S. What follows is an audit of public demonstrations of community ports. I checked the images and technical documentation. I did not download or run the game package or benchmark any hardware.

## What four photographs can establish

Here are the four monitor photos the page labels `larp 1.31`, sorted by elapsed time on the overlay. Open the timestamps to inspect the originals. The last column gives the panel’s low-frame-rate reading, a reason to look more closely at the footage around those moments.

| Elapsed | Frame time | Base fps | Including generated frames, fps | 1% low |
| --- | ---: | ---: | ---: | ---: |
| [21:25](imgs/gta-vi-vodka-frame-audit/ultrawide-2125.jpg) | 26.5 ms | 38 | 148 | 12 |
| [21:52](imgs/gta-vi-vodka-frame-audit/ultrawide-2152.jpg) | 25.3 ms | 40 | 158 | 10 |
| [23:41](imgs/gta-vi-vodka-frame-audit/ultrawide-2341.jpg) | 22.7 ms | 44 | 176 | 11 |
| [26:12](imgs/gta-vi-vodka-frame-audit/ultrawide-2612.jpg) | 23.9 ms | 42 | 163 | 12 |

For all four photos, dividing 1,000 by the frame time and rounding to the nearest integer reproduces the white number. The green reading is between 3.88 and 4 times the white one, consistent with the 4× setting. The photos do not specify the counters’ sampling windows, so I would not expect an exact fourfold relationship on every refresh.

I find the evidence convincing for **moments at around 40 rendered fps and over 150 output fps**. The four snapshots span 4 minutes and 47 seconds, with no continuous record in between. They cannot give us a session average. None shows 200 fps either. At a hypothetical base rate of 60 fps, 4× would yield 240 on paper. Sustaining that through a car chase is a different claim.

Then there is the “5K” label. The display does have 5,120 horizontal pixels. Include the height and the workload looks different.

| Image | Resolution | Pixels per frame |
| --- | ---: | ---: |
| Internal render in the photos | 2560 × 720 | 1,843,200 |
| Ultrawide output in the photos | 5120 × 1440 | 7,372,800 |
| Standard 16:9 4K UHD | 3840 × 2160 | 8,294,400 |

The ultrawide output has about 89% as many pixels as 4K UHD. The initial render has fewer pixels than 1920 × 1080. Upscaling and frame generation also cost GPU time, so the pixel ratio alone cannot predict frame rate.

## The 60 fps claim comes from a different test

Now look at the screenshot labeled “2K.” The purple VODKA panel shows version `1.1.2`. The page title says `v1.12`. The two spellings alone do not establish that they refer to exactly the same build.

![The VODKA title bar reads 60 fps. The purple panel shows 120 fps and 60 actual fps. The DLSS 5 neural rendering box in the launcher on the right is unchecked.](imgs/gta-vi-vodka-frame-audit/vodka-120.jpg)

The panel shows **1280 × 720** internally and **2560 × 1440** at output. The title bar reads 60 fps. The overlay reports 16.6 ms, 60 actual fps and DLSS 2×. The biggest number is 120 FPS. Here “original 60” makes sense as 60 frames before frame generation. It does not mean 60 fps at native 1440p.

Three smaller numbers tell me more than the 120: **a 1% low of 28, a 0.1% low of 18 and a longest frame of 85.6 ms in the past minute**. At 60 fps, that one frame took more than five normal frame intervals. A menu is open in the screenshot. We cannot tell whether the spike happened while switching menus, loading assets or driving. The most useful footage would be the seconds on either side of that 85.6 ms frame.

Generated frames can make a sideways camera pan look smoother. But the roughly 6.3 ms average interval implied by 158 output fps is not a measurement of how quickly the car reacts when you hit the brakes. [NVIDIA’s FrameView guide](https://images.nvidia.com/content/geforce/technologies/frameview/frameview-1-9-user-guide-web-version.pdf#page=17) tracks rendered frame rate and PC latency separately. We have neither an input latency measurement nor a record of which frames the monitor actually displayed.

## Was DLSS 5 on? Look at the checkbox

In that 120 fps screenshot, the launcher’s DLSS 5 neural rendering box is unchecked. The upscaling and frame generation fields below both say DLSS. There is no contradiction.

- **Super Resolution** reconstructs a higher-resolution output from a lower-resolution render.
- **Frame Generation** inserts images between rendered frames, changing the output count.
- **DLSS 5’s 3D-Guided Neural Rendering** changes how lighting and materials appear. [NVIDIA’s developer overview](https://developer.nvidia.com/blog/whats-new-for-game-developers-dlss-5-with-3d-guided-neural-rendering-nvidia-ace-updates-and-new-rtx-kit-capabilities/) describes it as a separate capability.

The post also includes two portraits labeled DLSS 5 on and off. Side by side, the character has turned his head, his shoulders have shifted relative to the pickup, and the sky has changed. Both window titles say `larp`, not VODKA.

| Labeled on by the source | Labeled off by the source |
| --- | --- |
| ![The character turns his head with a white pickup behind him.](imgs/gta-vi-vodka-frame-audit/larp-on.jpg) | ![The character faces the camera. The framing and clouds have also changed.](imgs/gta-vi-vodka-frame-audit/larp-off.jpg) |

These are useful art references. To isolate the effect on facial lighting, freeze the frame, camera, exposure and weather and change only the neural rendering setting. The empty checkbox in one test does not disprove a separate demonstration. The portraits cannot establish that neural rendering was active for the 120 fps reading, either.

## What evidence would help a 3060 owner?

Start with [NVIDIA’s hardware matrix](https://www.nvidia.com/en-us/geforce/technologies/dlss/). RTX 30 cards support DLSS Super Resolution. They do not support NVIDIA’s listed DLSS Frame Generation, multi-frame generation or DLSS 5 3D-Guided Neural Rendering. A 3060 cannot reproduce the DLSS 4× configuration shown in the monitor photos. Other interpolation technologies would need their own tests.

Then check capacity. The [desktop RTX 3060](https://www.nvidia.com/en-us/geforce/graphics-cards/30-series/rtx-3060-3060ti/) comes in 8 GB and 12 GB versions. The 9.8 GB in the portrait comparison is labeled RAM. The VODKA screenshot lists 10.1 GB of system memory and 10.6 GB of video memory separately. The ultrawide photos show VRAM readings of 15.0 to 15.8 GB. These are usage figures for specific configurations, not minimum requirements. System RAM is not the figure to compare with the capacity of a graphics card.

When we [examined PortWatch VI](../2026-12-13/2026-12-13-portwatch-vi-en.md), we saved a [community snapshot](../2026-12-13/sources/portwatch-vi/lab-snapshot.json). At the time, vodka with ray tracing on scored 27.1 fps after normalization to a reference PC, with 1440p upscaled to 4K and frame generation off. That test started with four times as many pixels per frame as the VODKA screenshot. Dividing 60 by 27.1 would mistake a change in test conditions for a speedup between builds.

If I could ask for one more piece of evidence, it would be **a frame-time trace from an identified 8 GB or 12 GB RTX 3060, with frame generation off, driving through the same busy intersection twice**. Keep the passes separate and you can see whether the hitch returns on the same turn. The [VIrage test protocol](https://github.com/VIrage-bench/VIrage/blob/v1.1.0/docs/portwatch.md) makes a similar distinction between warm-up and measurement.

For someone who wants to play the game, that second trip through the intersection is more informative than a counter briefly touching 200.

*Images: [Flysheep’s original post](https://www.flysheep6.com/archives/99217). The figures are transcriptions and calculations from the images, not independent verification of the package or test environment.*
