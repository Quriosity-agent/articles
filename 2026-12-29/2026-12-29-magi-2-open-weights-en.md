# MAGI-2 Can Deliver 30 Seconds at 1080p. Why Do the Downloadable Weights Stop at 720p?

[中文](2026-12-29-magi-2-open-weights.md) · [ModelScope, December 29, 2026](https://mp.weixin.qq.com/s/5DdCMRAEJnYsj3HqArAR8w) · [Sand.ai technical post](https://sand.ai/blog/magi-2) · [Inference repository](https://github.com/SandAI-org/MAGI-2/blob/7d76568cc97cae2c9788b4173a9a31cbf7e2f91c/README.md)

Imagine a 30-second commercial. An actor walks through a garden, the camera pushes in on her earring, and the final two seconds have to sell the product with a legible label. You watch the MAGI-2 reel, download the weights and pass `--resolution 1080p` to the [official command-line tool](https://github.com/SandAI-org/MAGI-2/blob/7d76568cc97cae2c9788b4173a9a31cbf7e2f91c/inference/pipeline/entry.py#L53-L59). It accepts only 540p and 720p.

The two specifications describe different stages of production. **Sand.ai shows a finished 1080p clip after upscaling. The released base model generates up to 720p directly, with stereo sound.** The gap matters most where a client is likely to look first: faces and lettering.

## Why consult the same reference twice?

![Character, costume and three locations for Into the Giant Flower World](imgs/magi-2-open-weights/flower-references.png)

![ModelScope video poster showing the character next to a stone bench under a giant flower](imgs/magi-2-open-weights/flower-shot.jpg)

On the reference board, the earring, headdress and embroidery are easy to inspect. Under the giant flower, the face takes up a tiny fraction of the frame. Enlarge the wide shot alone and where does the detail in that earring come from?

[Section 4 of Sand.ai's account](https://sand.ai/blog/magi-2) describes a second look at the source material. The base model establishes how faces move and where text appears. A dedicated upscaler then refines the clip across space and time in a compressed feature representation. **It receives the original reference images again.** That gives it access to appearance details while preserving the motion established earlier. The images above illustrate the scale problem; they are not a before-and-after upscaling test.

One request can therefore deliver a finished clip through several stages. The [public model card](https://huggingface.co/sand-ai/MAGI-2) lists Turbo-VAED as a video decoder. Installing it does not give the public pipeline the 1080p upscaling stage shown in the launch material.

## One name, two sets of input rules

| Feature | Launch demos and ModelScope | Public PyTorch entry point |
|---|---|---|
| Output | Up to 30 seconds at 1080p, 25 fps | 540p or 720p at 12.5 or 25 fps; the docs report memory for a 30-second run |
| References | Up to 10 images, 5 videos and 5 audio clips | Up to 50 images, 10 videos and 10 standalone audio clips |
| Reference duration | 30 seconds total each for video and audio | 2 to 30 seconds per clip; 60 seconds total each for video and standalone audio |
| Prompt enhancement (PE) | On by default in the interface described by ModelScope | Optional external language model for text or first-frame requests; skipped without a key. Reference requests use the supplied text directly. |

Sources: [ModelScope](https://mp.weixin.qq.com/s/5DdCMRAEJnYsj3HqArAR8w) and [the reference specification at commit 7d76568](https://github.com/SandAI-org/MAGI-2/blob/7d76568cc97cae2c9788b4173a9a31cbf7e2f91c/README.md#references). The local path accepts more files but reads reference video at 12.5 fps and resizes it to roughly the pixel area of 896 × 512. A fast hand movement may disappear between samples. Try adding a sharp still of the instant of contact and compare the result.

## Who calls the cut?

![Lu Su and Zhuge Liang facing each other across a table in the boat scene](imgs/magi-2-open-weights/boat.jpg)

For the boat scene, the creator supplied three beats: Lu Su sits down, the two talk, and Zhuge Liang reveals that he knows why Lu Su came. The model could choose when to show Lu Su's reaction. [Sand.ai identifies](https://sand.ai/blog/magi-2) this clip and the Sudoku demonstration as examples from a pre-training checkpoint with PE off. Neither tells us how often the released weights will succeed on a new script.

An ad can demand the opposite: the brand wants the product on screen at exactly four seconds.

![ModelScope cut-control poster with 15 shots across 30 seconds and a marker at 4.00 seconds](imgs/magi-2-open-weights/cut-timeline.jpg)

ModelScope describes 50-millisecond control and separately reports an average deviation of at most 0.1 seconds for a racing clip. At 25 fps, each frame lasts 40 milliseconds. Those figures correspond to 1.25 and 2.5 frames respectively. Neither tells us the worst error. The poster above labels 15 shots, while the prose mentions 16 cut points. Fifteen two-second shots have 16 boundaries if you count the start and end, but only 14 internal cuts. Without a counting rule we cannot call that 16 frame-perfect transitions.

The [café example in the repository](https://github.com/SandAI-org/MAGI-2/blob/7d76568cc97cae2c9788b4173a9a31cbf7e2f91c/assets/sample_enhanced_t2v.json#L122-L211) offers a better test. It specifies a ceramic tap at 2.4 seconds and dialogue from 5.6 to 7.4 seconds. The [caption formatter](https://github.com/SandAI-org/MAGI-2/blob/7d76568cc97cae2c9788b4173a9a31cbf7e2f91c/inference/prompt_enhancement/pe_markdown.py) turns these fields into Markdown the model reads. A timestamp here is a direction to the model, not a locked keyframe in an editor.

Score timing and synchronization separately. Counting from frame zero at 25 fps, the cup should touch the saucer at frame 60. Suppose contact and the tap both land at frame 63. They are in sync, but 120 milliseconds late. If the tap lands on time and the image is late, the viewer hears the cup before it lands. **Moving the entire clip three frames earlier fixes the first problem and leaves the second intact.**

## Why download nearly a terabyte for 27B active parameters?

The launch post describes 480B total parameters and about 28B active. The [weight card](https://huggingface.co/sand-ai/MAGI-2#model) lists 482B and about 27B. For storage planning, the files give a more useful answer.

We read the [published weight index](https://huggingface.co/sand-ai/MAGI-2/blob/b2622a9d6c127c66ca73d28a73fdd7050f9e171c/model.safetensors.index.json): 41 shards, 856 tensor entries and **965,086,119,424 bytes** of recorded tensor data. Add about 56 GB for the Qwen3.5-27B text encoder and the three audio/video components, and the published sizes total about **1.025 TB**, before containers or outputs.

Why not download only the 27B? Video, audio and text tokens share a timeline. In 36 of the 40 layers, each head selects eight of its 256 experts for the current token. The next token can need a different set. Sparse routing saves computation on a particular token, but all the candidate weights still need somewhere to live.

The [multi-head design](https://sand.ai/blog/magi-2) changes how GPUs share work, too. They first exchange fixed-size slices by head, then select experts locally. Sand.ai reports roughly 22% faster **pre-training** against LatentMoE at matched compute for the 480B experiment. That figure does not predict a 22% reduction in render time for a commercial.

The [native BF16 configuration](https://github.com/SandAI-org/MAGI-2/blob/7d76568cc97cae2c9788b4173a9a31cbf7e2f91c/README.md) uses eight GPUs with about 240 GB each. At 720p, 25 fps and 30 seconds, peak memory reaches about 233 GB on a GPU. The four-B300 example from ModelScope offloads layers to a host with about 1 TiB of RAM and generates just 50 frames, or two seconds. Those figures cannot be combined into a verified four-GPU run at 1080p for 30 seconds.

## Two checks before a production trial

First, check permissions. [Section I.6 of the community license](https://github.com/SandAI-org/MAGI-2/blob/7d76568cc97cae2c9788b4173a9a31cbf7e2f91c/LICENSE#L19) includes internal selection, R&D and evaluation by a for-profit organization in its definition of commercial use. A company testing the released code or weights under these terms needs separate written commercial authorization. Check the applicable service terms separately for a hosted offering.

Then test a shot you actually have to deliver. Hold the script and references fixed, vary the seed and record identity drift in wide shots, label errors, worst cut offset and sound synchronization. Count how many attempts it takes to get one acceptable clip. That number is more useful for a production budget than the length of the longest successful generation.

*Scope: We checked the release materials, inference interface, weight index and license. We did not download the full weights or run multi-GPU inference. The reference board and video posters come from the ModelScope article; none are local generations.*
