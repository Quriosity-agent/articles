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

## Does the next revision need another bear?

Suppose the director picks the second bear and asks, “Cool the glass down a little, but leave the warm light overhead alone.” With [Nano Banana’s conversational editing](https://ai.google.dev/gemini-api/docs/image-generation), you can send the image and that sentence together. For one concept still, that may be the quickest route. But if the director wants five grades side by side, it helps to know that only one variable changed.

Look back at the Python draft. The script computes the background seen through the glass, then adds a warm reflection separately. Put a color adjustment between those operations and all five versions can share the same window distortion and reflection. There’s a catch: **those separate components exist in the draft.** If all you have is the finished render, you’ll need to isolate the reflection or make a mask. The render doesn’t come with editable layers.

Now change the brief: “Move the bear 137 pixels to the right.” Code can make that translation exactly, but the photograph never recorded the lobby behind the bear. Use a clean plate from the same camera position if one exists. Otherwise, the missing area needs to be inferred or generated. You can verify the displacement exactly. You can only judge whether the invented lobby looks plausible.

This is where [Code as Pixels](https://arxiv.org/html/2612.17346v1#S3) goes beyond scripting Photoshop. It leaves the generator’s weights alone but gives the agent control over sampling. The agent picks a starting step and sets λ to tune how closely the result follows the source. The sampler protects the area outside the mask at every step. Code can place a window frame precisely in the draft. The generator can still move it, just as it can add a lamp.

## Does protecting the background save GPU work?

The second mask covered 27.21% of the image. In the [renderer’s sampling loop](https://github.com/Hongyang-Du/code_as_pixels/blob/main/src/code_as_pixels/ti2i/renderer.py), the model first predicts an update over the full latent image. The sampler then restores the area outside the mask to the source at the current noise level. **The mask decides which updates survive. It doesn’t mean the GPU skipped the other 72.79% of the work.** Starting later can save sampling steps, a separate source of savings.

One way to skip actual computation is to store intermediate features from the first pass. If the next edit touches only an ear, identify which locations it affects in each layer, recompute those and read the rest from the cache. Convolutions use neighboring pixels, and attention can carry changes farther away. The affected area can grow well beyond the ear.

A separate project, [SIGE](https://arxiv.org/abs/2211.02048), tested this approach. For edits covering roughly 1% of the image, the authors reported a **7.2×** speedup for Stable Diffusion on an RTX 3090 and **4.6×** for DDPM on an Apple M1 Pro GPU. These are different models, not a comparison of the two GPUs or measurements of the glass bear. The cache also takes memory and time to build.

## A reusable tool for the next revision

If I were building this into a video editor, I’d start with a small tool: “Tint the transmitted light and keep the warm reflection.” A **visual operator** here means an image operation with defined inputs, adjustable parameters and checks for an acceptable result. This is a product proposal, not a library the authors have shipped.

| Save on the first pass | Reuse on the next revision |
| --- | --- |
| Glass mask, transmitted background and reflection layer | Try five grades of the same shot by rerunning only the color adjustment and composite |
| Coordinate map for the distorted windows | Reuse the refraction approximation while the silhouette and camera stay fixed |
| Outside-mask pixel checks and reference crops of the base and face | Flag background changes and let a reviewer check for new props |

For a different camera angle, keep the method and checks but rebuild the mask and coordinate map. Video adds motion tracking, occlusion handling and checks for flicker between frames.

I’d time two tasks on the same brief: getting from the photograph to an approved still, then producing five comparable grades of that still. Count scripting, layer separation, cache setup, inference and manual fixes. Direct generation might win on the first image. The test for the operator is whether the next four revisions save enough time to pay for separating the layers.
