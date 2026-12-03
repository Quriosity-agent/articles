# Code as Pixels: How an Image Model Lost Its Fifth Sheep at Step 34

[中文](2026-12-03-code-as-pixels.md) · [Author’s post](https://x.com/HongyangDu182/status/2128380275042521266) · [Interactive project page](https://hongyang-du.github.io/code_as_pixels/) · [Source code](https://github.com/Hongyang-Du/code_as_pixels) · December 3, 2026

Ask for four sheep and a trumpet. The image model gives you five. Usually you would rewrite the prompt, change the seed, or inpaint the finished picture. [Code as Pixels](https://github.com/Hongyang-Du/code_as_pixels) tries a different intervention: **let a coding agent edit a preview from the denoising run, then have the same image model render the change.** FLUX does not get new weights. The workflow changes who can touch the image and when.

![Four panels show the five-sheep preview, a code draft that erases one sheep, its edit mask, and the rendered image with four sheep](imgs/code-as-pixels/sheep-masked-reentry.png)

*Top left: preview at step 34. Top right: Python’s draft. Bottom left: edit mask. Bottom right: the rendered branch. All four panels are from the authors’ [published trace](https://hongyang-du.github.io/code_as_pixels/data/cases/case01_four_sheep_trumpet/tree.json), not an independent generation run.*

## Why fix it at step 34 and resume at step 30?

The first 50-step pass leaves intermediate states behind. At step 34 the agent can inspect a decoded estimate of the clean image instead of staring at noise. The extra sheep is on the far right. In the saved trace, Python samples background colors at the edge and pulls up some foreground grass texture to cover it. The top-right panel shows the handoff: plausible enough grass and sky, not a finished photograph.

The [sampler](https://github.com/Hongyang-Du/code_as_pixels/blob/eaa126202287f0fec7e51928dfb1166374c8804a/src/code_as_pixels/t2i/engine.py#L204) encodes the draft back to latent space. It uses the mask to distinguish modified from unmodified regions, returns to the noise level at step 30, and resumes denoising. The saved branch records **20 additional model evaluations**. Going back a few steps gives the model room to reconstruct textures and edges. A late edit is more likely to preserve the rough patch. The mask is not a locked Photoshop layer: when the sampler rolls back, it rebuilds the outside input at the new noise level, and that area can still change during denoising. The sky and wool are visibly not pixel-identical.

## What does this add to an ordinary Codex image edit?

Codex can already write Pillow code to erase a sheep. A standalone image editor can already accept a request to remove the rightmost one. The extra capability here is **feeding the code edit into the same sampling trajectory**. Code handles the count, coordinates and mask; the model renders the edges and texture. That needs access to intermediate latents and the sampler. Sending a finished image to a black-box edit API does not give you that access.

For edits of an existing photo, the authors can instead draft a change on the source image before rendering. The implementation offers a more source-anchored FlowEdit path and controls for looser redraws. For graphics or text that need exact pixels, it also has a `code_only` mode that skips the image model. [Implementation overview](https://github.com/Hongyang-Du/code_as_pixels/blob/eaa126202287f0fec7e51928dfb1166374c8804a/README.md#overview)

## Where do the benchmark claims hold?

- **Text-to-image.** Adding the workflow to Qwen-Image takes GenEval 2 from **41.18 to 77.98** and OneIG from **53.74 to 56.35**. DPG-Bench slips from **88.99 to 88.86**. The latter is above the reported GPT-Image-2 figure of **85.98**, but it is not an improvement over the underlying Qwen model. The site lists reported closed-model figures separately and does not rank them alongside its own results. [Project tables](https://hongyang-du.github.io/code_as_pixels/#bench) · [Table data](https://hongyang-du.github.io/code_as_pixels/app.js?v=6e341896e2)
- **Image editing.** In the authors’ same-judge GEditBench v2 arena, the LongCat variant gets **1095.0 Elo**, narrowly above **Nano-Banana at 1090.1**. That is not Nano-Banana-Pro. Nor does the variant win on every column: its ImgEdit Macro is **3.942**, below Nano-Banana’s **3.979**. [Editing results](https://github.com/Hongyang-Du/code_as_pixels/blob/eaa126202287f0fec7e51928dfb1166374c8804a/README.md#benchmark-summary-with-flowedit_fresh)

You can browse saved branches on the [project page](https://hongyang-du.github.io/code_as_pixels/) without downloading weights. Live generation is documented for CUDA and requires a configured vision agent. I checked the published trace, implementation and tables; I did not rerun the GPU benchmark. The sheep case shows that a count error can be corrected in place. It does not establish what you would need for a stricter production request: remove the subject and leave every other pixel alone.
