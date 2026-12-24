---
source: https://x.com/rustaceans_rs/status/2135631704865808428
date: 2026-12-23
---

# Is fframes 30 Times Faster Than Remotion? Count the 99,000 Circles First

[中文](2026-12-23-fframes-render.md) · 2026-12-23 · [Original post](https://x.com/rustaceans_rs/status/2135631704865808428)

A ten-second 4K clip took 4.07 seconds to export with fframes and 131.64 seconds through one Remotion pipeline. Divide the two and you get 32.31. The project's measurements can account for [the headline figure](https://x.com/rustaceans_rs/status/2135631704865808428).

Before budgeting four seconds for a job that currently takes two minutes, look at what fills those ten seconds.

## A hundred thousand moving parts

The [benchmark specification](https://github.com/dmtrKovalenko/fframes/blob/5a062f9a5ff783ef30f8a47344eb3b45b4df9754/render-bench/vs-remotion/README.md) describes 20 panels with 99,000 overlapping circles. Every circle moves and changes color, and 10,000 change radius. Add 1,000 changing digits. The Remotion implementation gives each drawable a keyed component reading the current frame. Over 300 frames that amounts to roughly 30 million element updates.

This SVG stress test deliberately draws over the same pixels repeatedly. Both versions use the same animation math. The clock includes drawing, conversion, encoder setup, encoding, muxing and writes. It excludes compilation, browser launch, bundling and a three-frame warm-up. There is no audio. MediaBunny's time also excludes copying the finished file out of browser-private storage.

## Put all four pipelines on one Mac

The main project table mixes M4 Max and M5 Max runs. I took the [raw M4 Max run](https://github.com/dmtrKovalenko/fframes/blob/5a062f9a5ff783ef30f8a47344eb3b45b4df9754/render-bench/vs-remotion/measurements/m4-max-skia-fast-shapes.json) and divided each export time in milliseconds by 4,074.223.

| Pipeline | Complete MP4 export | Time relative to GPU baseline |
|---|---:|---:|
| fframes + Skia GPU | 4.074 s | 1.00× |
| fframes CPU, tiny-skia | 81.141 s | 19.92× |
| Remotion + FFmpeg | 118.680 s | 29.13× |
| Remotion + MediaBunny | 131.637 s | 32.31× |

Row two tells us the most. Changing drawing and encoding paths inside the same Rust framework produces nearly a twentyfold gap. The CPU version uses software x264; the GPU version uses hardware VideoToolbox. Remotion with FFmpeg also uses hardware encoding on this Mac, but still has to turn a hundred thousand objects into pixels. Neither the language nor the encoder alone explains the table.

Each pipeline ran once. The raw record flags a dirty working tree, and the authors document a separate graphics dependency. All exports target H.264 at 30 fps and 8 Mbps. That does not establish equal visual quality. These are recalculations of published measurements, not an independent run.

## A review comment a coding agent can act on

![The native fframes player with a filmstrip and audio lanes below the frame](imgs/fframes-render/preview.webp)

In the [Hello World source](https://github.com/dmtrKovalenko/fframes/blob/5a062f9a5ff783ef30f8a47344eb3b45b4df9754/examples/hello-world/src/hello_world.rs), the video defines its frame rate, canvas and duration. For every call to `render_frame`, the program evaluates properties such as color at that frame and returns a vector scene. A background transition at six seconds has a timeline you can find in the code.

Now take a review note: “The number overlaps the unit here.” Circle the problem in the [native preview](https://github.com/dmtrKovalenko/fframes/tree/5a062f9a5ff783ef30f8a47344eb3b45b4df9754#readme) and submit. The player can emit a JSON line with the frame, text and marks. A drawing also produces a full-resolution annotated PNG. A remote agent gets a local path, so the image needs a separate transfer. That turns “here” into a reproducible frame and region. The actual edit and review still have to happen.

## When I would switch

Chart animation, dense captions and template batches are good candidates for a trial. For interviews, first measure where the time goes. If drawing takes 20% of the job and decoding, editing and delivery account for the rest, even a 30-fold drawing speedup makes the whole job only **1.24 times as fast**: 1 ÷ (0.8 + 0.2 ÷ 30).

Use a real project on one machine with identical assets and output settings. Time the cold build, the delay from a caption edit to the updated frame, and the complete export separately. Then inspect small type, transparent edges and sync. For a thousand exports of one template, the last timing may decide the budget. For fifty revisions in a day, the second one probably matters more.
