---
source: https://x.com/etneng1/status/2138529700897255555
related_post: https://x.com/daca9527/status/2138277426497225056
project: https://github.com/nihui/h3-ncnn-vulkan
release: https://github.com/nihui/h3-ncnn-vulkan/releases/tag/20261222
date: 2026-12-31
---

# A 128 GB Video Model on a 1.75 GiB VRAM Budget? Inside MiniMax H3 on Vulkan

[中文](2026-12-31-h3-ncnn-vulkan.md) · December 31, 2026 · [@etneng1’s memory figures](https://x.com/etneng1/status/2138529700897255555) · [@daca9527’s introduction](https://x.com/daca9527/status/2138277426497225056) · [Project repository](https://github.com/nihui/h3-ncnn-vulkan)

You have a 6 GB graphics card and a shot to make. A red ceramic teapot turns slowly on a table, steam curling from its spout. The director wants five seconds of video with sound. Then a note comes back: “Slow the turn down. Give it ten.”

At 1280 × 736, nihui’s MiniMax H3 implementation puts the two shots at **4.50 GiB and 8.125 GiB of VRAM**, respectively. The first looks worth trying. The second exceeds the capacity of your card. All you changed was the length of the shot.

Two posts about the same software give seemingly conflicting advice. One calls 4 GB of RAM and 6 GB of VRAM the minimum. The other quotes **1.75 GiB** of VRAM. There is no single minimum for every shot. The smaller figure comes from the [project’s memory estimates](https://github.com/nihui/h3-ncnn-vulkan/blob/d91ad3f7e91391324f3dfdfb5fb96c1c5e41735f/README.md?plain=1#L149-L182) for **640 × 352, 124 frames at 24 fps, with weights streamed from disk**. It tells you nothing about how long a 2 GB card would take to turn a prompt into a playable file.

![The project overview in @daca9527’s post lists precision by component, streamed weights and stereo audio output.](imgs/h3-ncnn-vulkan/post.png)

*Source: @daca9527’s post. The first line distinguishes the precision of the text encoder and diffusion model from that of the vision and VAE components.*

Nihui packaged MiniMax H3 as a standalone application using the ncnn inference framework and Vulkan. There are builds for Windows, Linux and macOS, with no separate CUDA, PyTorch, Python or FFmpeg installation required for inference. You still need a working Vulkan device and driver, plus space for the model files and paging.

## Which part of the 128 GB runs over and over?

I applied the [project’s download filters](https://github.com/nihui/h3-ncnn-vulkan/blob/d91ad3f7e91391324f3dfdfb5fb96c1c5e41735f/README.md?plain=1#L89-L106) to a [pinned snapshot of the model directory](https://huggingface.co/nihui-szyl/h3-ncnn/tree/61c41b418728c618d89d8626f706f0144a2c3c4c/h3). The default text-to-video-and-audio workflow (T2VA) calls for 17 files totaling **127,498,194,981 bytes, or about 127.50 GB**. Here is where most of those bytes go, in decimal gigabytes.

| Files on disk | Approximate size | Job |
|---|---:|---|
| Text encoder and embeddings | 50.32 GB | Turn the words “a red ceramic teapot rotates” into conditioning data |
| Diffusion Transformer (DiT) core | 40.14 GB | Repeatedly update the intermediate video and audio representations |
| Modulation builder weights and precomputed table | 27.08 GB | Validate the table or compute modulation parameters for other schedules |
| Video decoder | 9.69 GB | Turn the intermediate representation into frames |
| Audio decoder | 0.26 GB | Reconstruct the sound |

The surprise is in the first row. **The files that process the prompt outweigh the core that repeatedly denoises the shot.** Once the text encoder has done its job, the rest of the pipeline needs its output. The whole encoder doesn’t have to stay on the GPU until the last frame is ready. The default schedule also has a precomputed table of about 0.94 GB, but the project still requires the roughly 26.14 GB of builder weights for validation and other schedules.

Dividing 128 GB by 1.75 GiB won’t give you a compression ratio. Multiplying 128 GB by the number of denoising steps won’t tell you how much data the SSD reads, either. Different files serve different stages. Downloading the entire `h3/` directory would take about **206.04 GB**, before allowing tens of GiB of temporary space for paging. [File sizes and audit data](sources/h3-ncnn-vulkan/audit.json)

## Even the 40 GB core won’t fit. What now?

Freeze the action inside one denoising step. The GPU needs the weights for the operation at hand, the video and audio it’s working on, and space for intermediate results. Even if it can fetch one layer at a time, the temporary data from a single operation can still exhaust VRAM.

Three design choices work together in the [December 22 release](https://github.com/nihui/h3-ncnn-vulkan/releases/tag/20261222):

1. **Decide what stays in memory at each stage.** The [memory planner](https://github.com/nihui/h3-ncnn-vulkan/blob/d91ad3f7e91391324f3dfdfb5fb96c1c5e41735f/src/memory_budget.cpp#L793-L850) reads the network structure and weight layout. With room to spare, it can keep more frequently used weights resident. With a tighter budget, it can leave some on disk and bring them in as needed. The `H3_WEIGHT_TMPDIR` variable lets you put the paging directory on a fast SSD with plenty of free space.
2. **Do less work at once.** The feed-forward network processes a batch of input rows at a time and can reuse weights across batches. On supported devices, a fused operation looks up modulation parameters directly rather than expanding a copy for every position. The video decoder can also work in tiles when it turns the result into pixels.
3. **Keep the full clip in view.** On the Flash Attention path, a small batch of queries reads through the full sequence of keys and values in chunks. When the model works on the spout near the end of the shot, it can still use information from the beginning. It saves space on the huge table of attention scores without cutting the turn into two unrelated scenes.

The numbers changed substantially in a month. For 640 × 352 and 124 frames, the [November 25 release](https://github.com/nihui/h3-ncnn-vulkan/blob/2b4fc142676da973f9b1dca8d0ddb13efa392e8c/README.md#requirements) listed 3,072 MiB. The [December 10 version](https://github.com/nihui/h3-ncnn-vulkan/blob/cddc76b661c5ceb1c5df67fc32e474adb7a2028c/README.md#requirements) listed 2,304 MiB. By December 22 the figure was **1,792 MiB**, a **41.7%** reduction from the first table. Those are changes in published budgets, not three measurements of peak usage.

![December 10 and December 22 VRAM budgets in MiB at different resolutions and frame counts.](imgs/h3-ncnn-vulkan/vram-budget.png)

*Source: nihui’s 20261222 release. Note the word “estimated” at the bottom. The table below converts four resolutions to GiB at 1,024 MiB per GiB.*

| Frame size | 124 frames, about 5.17 s | 243 frames, about 10.13 s |
|---|---:|---:|
| 640 × 352 | 1.75 GiB | 2.875 GiB |
| 832 × 480 | 2.875 GiB | 3.875 GiB |
| 1280 × 736 | 4.50 GiB | 8.125 GiB |
| 1920 × 1088 | 9.125 GiB | 17.00 GiB |

For RAM and VRAM separately, the project took the higher minimum estimate from an RX 9060 XT and an RTX 3060, rounded it up to a multiple of 128 MiB, then checked each pair of budgets on both GPUs with `--estimate-memory`. The top-left result also calls for a **1,408 MiB system RAM budget**. The OS, drivers and other applications need room too. Some entries in the table even exceed the physical memory of the test cards.

Then there’s a **20.38-second** example at 1280 × 736 with a budget of just **6.625 GiB**, less than the ten-second shot. Four keyframes define three segments of 158, 158 and 175 frames, joined to give 489 frames. Breaking one continuous take into three shots with specified handoffs brings down the peak. Someone still has to check whether the rotation speed, steam and sound match at the joins.

## Has the teapot finished turning after 40.40 seconds?

No. The [published timings](https://github.com/nihui/h3-ncnn-vulkan/blob/d91ad3f7e91391324f3dfdfb5fb96c1c5e41735f/README.md?plain=1#L38-L59) cover **the second DiT step at 832 × 480 and 124 frames**. All four frameworks ran with a 14 GiB system RAM limit and swap disabled. H3’s effective VRAM planning limits were **15,747 MiB on AMD and 11,328 MiB on NVIDIA**. These are budget ceilings, not measured usage. Neither run used the 1.75 GiB configuration.

![The top chart times the second step of a 124-frame text prompt. The lower chart uses a 56-frame shot with first and last frames.](imgs/h3-ncnn-vulkan/step-time.png)

*Source: nihui’s 20261222 release. Only the upper chart applies here. The lower one changes the inputs, frame count and timing window.*

| Time for the same step, lower is better | RX 9060 XT | RTX 3060 |
|---|---:|---:|
| ComfyUI (ROCm / CUDA) | 23.02 s | 41.32 s |
| DiffSynth-Studio (ROCm / CUDA) | 25.17 s | 45.87 s |
| stable-diffusion.cpp (Vulkan) | 19.12 s | 41.49 s |
| h3-ncnn-vulkan (Vulkan) | **16.52 s** | **40.40 s** |

Against ComfyUI, H3 cut the time for this step by **28.24%** on AMD and just **2.23%** on the RTX 3060. On AMD it also took **13.60%** less time than stable-diffusion.cpp, which uses Vulkan too. That comparison makes the way each implementation schedules work and moves data worth studying. Vulkan alone can’t explain the difference.

How long might you wait? The [denoising loop](https://github.com/nihui/h3-ncnn-vulkan/blob/d91ad3f7e91391324f3dfdfb5fb96c1c5e41735f/src/pipeline.cpp#L266-L294) moves from one sampling point to the next, updating video and audio together. The default 50 points give **49 updates**. Suppose every update took as long as the second one:

- RX 9060 XT: 49 × 16.52 seconds ≈ **13 minutes 29 seconds**.
- RTX 3060: 49 × 40.40 seconds ≈ **33 minutes**.

That arithmetic gives a sense of scale, **neither a measured render time nor a lower bound**. Cache hits and disk waits can vary from step to step. Prompt encoding, audio and video decoding, and file output also take time. To predict performance on a 2 GB card, we’re missing the one measurement that matters: an entire run under heavy paging.

## Can a smaller card deliver the same picture?

Changing where a weight lives and when it gets fetched shouldn’t, by itself, cost you a wisp of steam. The text encoder and DiT retain BF16 weights. The vision module and VAEs use FP32. No INT4 or FP8 conversion is required. But [some hardware uses FP16 cooperative matrices](https://github.com/nihui/h3-ncnn-vulkan/commit/64a6cfaad1ab25bd762950c0cbe46f42d773d0fa) for computation, and devices can take different execution paths. Without matched outputs and quality tests at the same seed and settings, frame-for-frame equivalence remains unproven.

Two other controls deserve separate treatment. [Rough modes](https://github.com/nihui/h3-ncnn-vulkan/blob/d91ad3f7e91391324f3dfdfb5fb96c1c5e41735f/README.md?plain=1#L244-L263) reuse attention caches, which the project warns can change motion and sound. Few-step adapters such as pi-H3 change the sampling process. [The few-step work we covered earlier](../2026-12-21/2026-12-21-tbc-oscillatory-video-en.md) aims to run the model fewer times. The interesting advance here is making each pass fit in less space.

## How far I got on a Mac mini

I verified the official macOS archive and launched the portable executable on an M4 Pro Mac mini with 48 GB of unified memory. MoltenVK recognized the GPU. With the tokenizer and network descriptions in place, but without the large weight files, I tried:

```sh
h3-ncnn-vulkan --estimate-memory --ram-budget 1408 --vram-budget 1792 \
  -p "A red ceramic teapot rotates on a table." -s 640,352 -f 124 -o teapot.webm
```

The program recognized the task, then stopped at the missing `transformer-core.ncnn.bin` file. It returned no estimate. The [preflight code](https://github.com/nihui/h3-ncnn-vulkan/blob/d91ad3f7e91391324f3dfdfb5fb96c1c5e41735f/src/pipeline.cpp#L480-L530) explains why: the program prepares the modulation table, checks weight files and plans memory before inference. **Avoiding a full load of the weights still requires access to the files.** This test confirmed startup and device detection. It produced neither a video nor a Mac performance measurement.

If the director insists on a ten-second turn, I’d try **832 × 480 at 243 frames** on that 6 GB card first. Judge the whole motion and sound before moving to a larger GPU for the high-resolution pass. The next useful benchmark would hold the shot, seed, GPU and SSD constant, vary only the VRAM budget, and record the cold run, the second run and total bytes read. When a shot goes through ten revisions in a day, the question that matters is simple: **after I change one line, how soon can I watch it again?**
