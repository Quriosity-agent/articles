---
source: https://x.com/Stefan_3D_AI/status/2138983012218130829
project: https://github.com/iamNCJ/MatDuet
paper: https://arxiv.org/abs/2612.49288v1
revision: be7b808aa00f7bf4bc54322a32d19a454e7ad7c1
date: 2027-01-01
---

# Testing MatDuet in Blender: Why More “Rust Coverage” Left Less Rust

[中文](2027-01-01-matduet-blender-materials.md) · [Stefan 3D AI’s post](https://x.com/Stefan_3D_AI/status/2138983012218130829) · [Material downloads](https://matduet-agent.github.io/#gallery) · [Paper](https://arxiv.org/abs/2612.49288v1) · [Code](https://github.com/iamNCJ/MatDuet)

Imagine getting this note from an art director on a weathered ship hull: “Let more white paint show through. Keep that stripe of rust along the left seam.”

I downloaded [the hull material](https://matduet-agent.github.io/assets/video-gallery/ab9bfab7767200b2/material.blend) from MatDuet’s gallery, found a control labelled `PARAM rust coverage` and turned it **up**, from about 0.52 to 0.62. More paint showed through. The stripe stayed put.

| 0.42 | Original, about 0.52 | 0.62 |
|:---:|:---:|:---:|
| ![Rust almost completely obscures the paint](imgs/matduet-blender-materials/rust-0.png) | ![Patches of rust interrupt the original white paint](imgs/matduet-blender-materials/rust-1.png) | ![Only a narrow band of rust remains at the left edge](imgs/matduet-blender-materials/rust-2.png) |

*Local Cycles renders. Each starts from the same file with a single control set to the value shown. Watch the vertical beam on the left. The rivets and chipped blue paint on the right are useful landmarks.*

In [Stefan’s demo](https://x.com/Stefan_3D_AI/status/2138983012218130829), MatDuet makes the surface material, not a model of the ship. Starting from a photograph or a description, the full pipeline writes a Python program that builds a material node graph in Blender. The gallery offers the assembled result as a ready-to-open `.blend` file.

What I wanted to know was this: when the director asks for a change tomorrow, **can I find the rule that put the rust there?**

## Why the stripe survived

Follow `rust coverage` through [the node graph](https://matduet-agent.github.io/assets/video-gallery/ab9bfab7767200b2/graph.svg) to a `Map Range` node. It compares a local pattern value against two thresholds, 0.075 apart. Below the lower threshold, this branch returns zero. Above the upper threshold it returns one. In between, it makes a smooth transition.

Suppose the pattern reads 0.56 at one spot. With the control at 0.42, that reading clears the upper threshold of 0.495. Set the control to 0.62 and it falls short of even the lower threshold. **The label says coverage. The number sets the bar for rust to appear.**

Another branch works from position alone. It subtracts the beam’s half-width from its centre to find the left edge, then draws two gradients of different widths there. Two `Maximum` nodes keep the larger values at each point. Even when the spots in the middle disappear, the edge still gets its rust.

To test that explanation I left the setting at 0.62, disconnected just those two edge inputs and set them to zero.

| 0.62, edge rules intact | 0.62, edge inputs disconnected |
|:---:|:---:|
| ![A rusty stripe beside the black seam](imgs/matduet-blender-materials/rust-2.png) | ![The stripe is gone but the seam and holes remain](imgs/matduet-blender-materials/rust-3.png) |

Counting brown pixels would also count lighting and shadows. Instead I rendered a separate greyscale mask of the factor that mixes paint and rust colours. I counted pixels with a weight above 0.5 towards rust, out of all 409,600 pixels in the 640 × 640 frame.

| Control | Edge rules | Pixels above 0.5 | Share of frame |
|---:|:---:|---:|---:|
| 0.42 | On | 167,938 | 41.00% |
| 0.52003 (original) | On | 59,080 | 14.42% |
| 0.62 | On | 22,399 | 5.47% |
| 0.62 | Off | 0 | 0% |

These are [measurements of one intermediate mask in this framing](sources/matduet-blender-materials/report.json), not the physical extent of corrosion on a hull. Even at zero the plate looks worn. Separate controls still give it a dark seam, holes and chipped paint.

## Changing leather colour and thread count

We tried two more downloads. The left column shows the original settings; each render on the right changes one control.

| Original | One edit |
|:---:|:---:|
| ![Almost black tufted leather with metal studs](imgs/matduet-blender-materials/leather-0.png) | ![Wine-red leather with the same folds and studs](imgs/matduet-blender-materials/leather-1.png) |
| ![A fine linen weave with 42 threads per tile](imgs/matduet-blender-materials/weave-0.png) | ![A coarser weave with 21 threads per tile](imgs/matduet-blender-materials/weave-1.png) |

On the [leather](https://matduet-agent.github.io/assets/video-gallery/0e15cea2548d6302/material.blend), only the base colour changed. The studs kept their metallic colour and the folds still converge at the same points. On the [linen](https://matduet-agent.github.io/assets/video-gallery/d296d38f25e83c50/material.blend), I took the thread count from 42 per tile to 21. Look at the lower right: the bundles widen, and the gaps and the shadows at the crossings change with them.

Following connections back from the material output, we counted **103 nodes for leather, 134 for linen and 168 for the hull**, with 22, 24 and 20 controls labelled `PARAM` respectively. All three original graphs had zero Image Texture nodes. That finding applies to these three downloads, not necessarily the whole gallery.

## From a photograph to a hundred nodes

A bright patch in a leather photograph might be worn pigment or the reflection of a lamp. Moving the light would help. The catch is that the artist may have supplied just one photograph.

The team at Stanford, UC San Diego and NVIDIA split the job into four steps:

1. **Move a virtual light.** [VideoNeuMat](https://github.com/iamNCJ/MatDuet/blob/be7b808aa00f7bf4bc54322a32d19a454e7ad7c1/README.md#L92-L117) generates 81 frames from an image or text. For the first 40 frames, the light orbits a surface under a fixed camera. For the next 41, the light stays put while the camera circles at an angle. MatDuet takes six frames from each phase. These are plausible observations, not measurements of the original leather.
2. **Choose the wiring.** A coding agent writes a Python function that builds the Blender material. Giving the hull separate branches for patches and edges is a decision at this level. The agent puts editable values in `main_params()` and connects them through labelled nodes. [Shader instructions](https://github.com/iamNCJ/MatDuet/blob/be7b808aa00f7bf4bc54322a32d19a454e7ad7c1/templates/first.md#L34)
3. **Fit values with the wiring fixed.** [diff-bpy](https://github.com/iamNCJ/diff-bpy/tree/c1cc663e788b2fe650fbb986b19ca12bc6396215) translates the node operations into PyTorch. Texture and colour errors against the six frontal lighting references tell the solver which way to move the exposed values. It can move a threshold. It can’t invent a missing edge branch.
4. **Check the result in Blender.** Cycles renders the agent’s version and the fitted one. The fitted version has to pass validation and strictly lower the average LPIPS distance across the six lights. Angled views help the agent spot problems with depth, occlusion and parallax in the next round, but don’t decide this contest. The agent can then rewire the graph. [The exporter](https://github.com/iamNCJ/MatDuet/blob/be7b808aa00f7bf4bc54322a32d19a454e7ad7c1/export_best.py) keeps the valid program with the best frontal score across rounds, which needn’t be the last one.

![Marble relief from the post: generated video at left, Blender material at right, with different scrolls and borders](imgs/matduet-blender-materials/marble.jpg)

*At [about 7.5 seconds in the original clip](https://x.com/Stefan_3D_AI/status/2138983012218130829), the AI-generated reference on the left has two curling leaves above the central flower. The Blender shader on the right replaces them with arcs.*

One qualification to the caption in that clip: [Appendix B](https://arxiv.org/pdf/2612.49288v1#page=17) says the proxy used to fit parameters shades a flat plane. It approximates displacement by perturbing surface normals. Cycles, which checks the result, actually displaces the surface and computes the resulting visibility changes. **A material with real displacement can still get the depth of the original carving wrong.**

## What did it beat?

[Table 1](https://arxiv.org/pdf/2612.49288v1#page=8) compares MatDuet with Material Apprentice, VLMaterial, BlenderAlchemy and VIGA. MatDuet recorded the lowest LPIPS and DreamSim distances on all four datasets. Here’s the strongest LPIPS rival in each case. Lower scores indicate a closer perceptual match under this metric.

| Dataset | Materials | Best rival | Rival LPIPS | MatDuet | Relative drop |
|---|---:|---|---:|---:|---:|
| MatSynth | 89 | BlenderAlchemy and VIGA, tied | 0.4323 | 0.3195 | 26.1% |
| Blender | 44 | VLMaterial | 0.3900 | 0.3399 | 12.8% |
| Substance | 64 | BlenderAlchemy | 0.4086 | 0.3234 | 20.9% |
| Real photos | 64 | BlenderAlchemy | 0.4533 | 0.4110 | 9.3% |

For the first three datasets the researchers could render the source materials under six lights and from six viewpoints. For the last they only had the input photograph. On those photos the vision-model judge actually rated BlenderAlchemy higher, 9.88 to 9.32. That was neither a human blind test nor a check against the physical samples under new lights.

[Table 2](https://arxiv.org/pdf/2612.49288v1#page=8) helps explain why the two kinds of optimisation take turns. On MatSynth, letting the agent finish all rounds, fitting each round’s program afterwards and picking the best result scored 0.3570 LPIPS. Feeding the fitted results back to the agent between rounds scored 0.3195. My reading: once you’ve exhausted what the knobs can do, it’s easier to see which wire is missing.

## What you can try today

To edit a material, download a `.blend` from the [gallery](https://matduet-agent.github.io/#gallery) and look for `PARAM` in Blender’s Shader Editor. To generate one from your own photo, the [public runner](https://github.com/iamNCJ/MatDuet/blob/be7b808aa00f7bf4bc54322a32d19a454e7ad7c1/run_material.py#L105-L116) expects a square video following the prescribed trajectory. Photos and prompts go through VideoNeuMat first. The released runner supports Codex or Claude Code and exports `best_shader.py`. The [paper’s experiments](https://arxiv.org/pdf/2612.49288v1#page=15) used Claude Code with Opus 5 and Gemini 3.1 Pro for visual critique. The scores above don’t automatically carry over to other setups.

We tested **editing the delivered materials**. We didn’t regenerate the videos or rerun the paper’s benchmarks. With Python 3.13 and `bpy==5.2.0`, run `python replay.py` with [the script](sources/matduet-blender-materials/replay.py) in an empty directory. It verifies the three downloads and renders eight images and four floating-point masks with Cycles on CPU. The seven renders repeated across two runs matched pixel for pixel. [Test records](sources/matduet-blender-materials/report.json)

Back to the art direction: for more white paint, raise the threshold. To remove the stripe too, change two connections. The value of getting the graph is that the second note needn’t undo the first.
