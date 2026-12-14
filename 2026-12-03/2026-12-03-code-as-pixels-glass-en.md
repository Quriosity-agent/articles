# Code as Pixels: Why the Second Glass Bear Beat the Third

[中文](2026-12-03-code-as-pixels-glass.md) · [Hongyang Du’s post](https://x.com/HongyangDu182/status/2128380275042521266) · [Project demo](https://hongyang-du.github.io/code_as_pixels/) · [Run log](https://hongyang-du.github.io/code_as_pixels/data/cases/ti2i_02_bear_to_glass/tree.json) · December 3, 2026

The brief was to change the yellow bear in the plaza to glass. Look at the windows behind its ears, then at the black base between its feet.

| Original b0 | Selected result b2 |
| --- | --- |
| ![Original b0](imgs/code-as-pixels-glass/b0-final.webp) | ![Selected result b2](imgs/code-as-pixels-glass/b2-final.webp) |

In the second image, you can see the building’s window grid through the bear’s head. That detail sells the glass. But a miniature lamp has appeared on the base. The original had only the big lamp overhead. **For the next shot in a film, I’d keep this as a material reference and send it back for a prop fix.**

## Three attempts from one photograph

[The previous article](2026-12-03-code-as-pixels-en.md) followed an extra sheep removed partway through sampling. Here the [Code as Pixels](https://github.com/Hongyang-Du/code_as_pixels) coding agent starts with an existing photograph. It can inspect the output, revise its code and rerun the image model without changing the model’s weights.

| First attempt b1: glossy yellow plastic | Third attempt b3: the face disappears into shadow |
| --- | --- |
| ![First attempt b1: glossy yellow plastic](imgs/code-as-pixels-glass/b1-final.webp) | ![Third attempt b3: the face disappears into shadow](imgs/code-as-pixels-glass/b3-final.webp) |

The first bear picks up highlights, but the window frames stop at its outline. The third loses the yellow and much of the face with it. The second keeps a recognizable bear and lets the windows show through, even if the belly still looks dense. That’s my visual assessment. What the log confirms is that the system chose b2.

Check the [run log](https://hongyang-du.github.io/code_as_pixels/data/cases/ti2i_02_bear_to_glass/tree.json): every attempt lists b0 as its `parent_branch`. The agent can carry a lesson forward without carrying forward every mistaken pixel. The third attempt didn’t paint over the second bear. The second remained available for selection.

## How code sketches glass

| Second attempt: edit region in green | Second attempt: programmatic draft |
| --- | --- |
| ![Second attempt: edit region in green](imgs/code-as-pixels-glass/b2-mask_overlay.webp) | ![Second attempt: programmatic draft](imgs/code-as-pixels-glass/b2-draft.webp) |

The second script approximates the bear’s curved surfaces with overlapping ellipses. OpenCV’s `remap` changes where the script samples pixels, bending straight lines inside the silhouette. The script adds bright edges and warm reflections over the transmitted pattern. Look closely at the draft: the windows already bend. Those 2D operations suggest refraction without a 3D model of the bear.

The draft doesn’t explain every pixel of the render. The extra lamp is visible in the selected output but absent from the draft. The comparison alone can’t tell us which setting, if any, put it there.

## What did the winning image cost?

The run used a Qwen backbone, seed 42 and a 40-step schedule. The log gives each branch’s starting step, mask coverage and number of model function evaluations (NFE).

| Branch | Start step | Mask coverage | NFE |
| --- | ---: | ---: | ---: |
| b1 | 13 | 27.26% | 54 |
| b2 (selected) | 17 | 27.21% | 46 |
| b3 | 25 | 27.49% | 30 |

The last attempt took just 30 evaluations. Producing all three options took **130**. Quoting only the winner’s 46 would leave out the cost of exploring alternatives. The scripts and guidance settings also changed, so this run doesn’t establish step 17 as the best place to start a glass edit.

For shot continuity, I’d add one check before approval. Crop the face, arms and base at identical coordinates in the original and each candidate, then compare them side by side. The windows tell you whether the glass looks convincing. The crops tell you whether you’re still on the same set.
