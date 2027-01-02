---
source: https://x.com/chaoxiao/status/2139202677364199929
canonical: https://www.jeffgeerling.com/blog/2026/windfall-gpu-driver-for-macos/
project: https://github.com/geerlingguy/windfall
benchmarks: https://windfall.jeffgeerling.com/
revision: 8607fbd713211e6e2e3b6c0801b269196ab97c3d
date: 2027-01-02
---

# Can an M4 Mac mini With an eGPU Match an M5 Ultra? A 70-Frame Blender Shot Flips the Result

[中文](2027-01-02-windfall-mac-mini-egpu.md) · [Original post by @chaoxiao](https://x.com/chaoxiao/status/2139202677364199929) · [Jeff Geerling's tests](https://www.jeffgeerling.com/blog/2026/windfall-gpu-driver-for-macos/) · [Windfall](https://github.com/geerlingguy/windfall) · [14 Mac results as CSV](sources/windfall-mac-mini-egpu/mac-results.csv)

One image took 0.95 seconds on an M4 Mac mini with an external RTX PRO 6000 Max-Q. An M5 Ultra Mac Studio needed 1.1 seconds. Switch to a 70-frame shot and the Studio finished in 7 minutes 41 seconds. The mini was still rendering 3 minutes 45 seconds later, finishing at 11:26.

Jeff Geerling ran both tests in Blender 4.2's Cycles. If you're considering an eGPU for a Mac mini, start with the part of your workday you spend waiting. **Is it a single preview, an animated shot, or a local model finishing a page of dialogue?**

![Jeff Geerling's M4 Mac mini test setup with an external RTX PRO 6000 Max-Q](imgs/windfall-mac-mini-egpu/dock.jpg)

*Photo: [Jeff Geerling's test bench](https://www.jeffgeerling.com/blog/2026/windfall-gpu-driver-for-macos/). The GPU, power supply and dock sit outside the Mac. I checked the published measurements and code, without installing the driver or rerunning the hardware benchmarks.*

## What $187 actually buys

The [public Geekbench 7 result](https://browser.geekbench.com/v7/gpu/564747) identifies a 2024 Mac mini with a standard M4, **32 GB of memory** and an NVIDIA RTX PRO 6000 Blackwell Max-Q as its Metal device. It scored 357,621. In the [project's results table](https://github.com/geerlingguy/windfall/blob/8607fbd713211e6e2e3b6c0801b269196ab97c3d/docs/charts/index.html), the built-in M4 GPU scored 55,821 and the 80-core M5 Ultra GPU scored 363,052. That's **6.41×** the built-in score, just **1.50%** short of that Ultra run.

![The original post highlights scores for Geekbench 7 Metal and Llama 3.2 3B generation](imgs/windfall-mac-mini-egpu/post.jpg)

*Source: [the X post](https://x.com/chaoxiao/status/2139202677364199929). Check the small print on the top bar of the lower chart: the host generating 346 tokens/s was an Ampere Altra. The project's updated table lists 338.4 for the M4 mini with the same model of card.*

The $187 buys a JMT ADT-UT3G dock and cable. You still need a power supply and a GPU. Geerling pulled the 96 GB card from a Dell workstation he had on loan. At his estimate of roughly $13,000, the card alone cost more than the entire Mac Studio in this comparison. Reusing a card you own and buying the whole setup from scratch are very different propositions.

## How an NVIDIA card becomes a Metal device

[Apple's official eGPU support](https://support.apple.com/en-us/102363) still requires an Intel Mac. Windfall provides the missing pieces on Apple silicon:

1. **A hardware connection.** The dock tunnels PCIe over Thunderbolt or USB4. A USB-C plug alone tells you nothing about whether an adapter can carry PCIe traffic.
2. **A device the application can use.** A [DriverKit extension on the Mac](https://github.com/geerlingguy/windfall/blob/8607fbd713211e6e2e3b6c0801b269196ab97c3d/hosts/mac/README.md) controls the card's command ring and registers. WindfallMetal maps video memory and submits work from inside the application.
3. **Code the GPU can execute.** The [compiler](https://github.com/geerlingguy/windfall/blob/8607fbd713211e6e2e3b6c0801b269196ab97c3d/metal/README.md) translates Metal's intermediate representation, AIR, into Mesa's NIR. ACO generates machine code for AMD cards; NAK does it for NVIDIA.

That explains how a Metal application can run on an RTX card. It doesn't establish that a CUDA application will run. Even llama.cpp needed a patch to select the device and use suitable kernels. Rendering to a window and accelerating video each have separate paths. The [compatibility matrix](https://github.com/geerlingguy/windfall/blob/8607fbd713211e6e2e3b6c0801b269196ab97c3d/README.md#apple-silicon-macs) lists them separately for good reason: a successful Geekbench run tells you little about whether your editor will pick up the card.

## Why the 70-frame shot changes the ranking

![The external RTX leads this particular single-scene Cycles test](imgs/windfall-mac-mini-egpu/blender.jpg)

*Source: [Geerling's single-scene test](https://www.jeffgeerling.com/blog/2026/windfall-gpu-driver-for-macos/). The bars measure samples per minute. The small labels on the right give elapsed time.*

| Device | Custom scene, one frame | 70 frames of Sprite Fright | Shot speed vs. built-in M4 |
|---|---:|---:|---:|
| M4 mini, built-in GPU | 6.8 s | 46:10 | 1.00× |
| M4 mini + RTX 3080 Ti | 3.6 s | 36:19 | 1.27× |
| M4 mini + RTX 4080 SUPER | 1.9 s | 26:46 | 1.72× |
| M4 mini + RTX PRO 6000 Max-Q | 0.95 s | 11:26 | 4.04× |
| M5 Ultra, built-in GPU | 1.1 s | 7:41 | 6.01× |

The [benchmark script](https://github.com/geerlingguy/windfall/blob/8607fbd713211e6e2e3b6c0801b269196ab97c3d/docs/charts/blender-bench.sh) renders the custom scene at 1920×1080 and 128 samples. It warms up the kernels, then takes the best of three runs by default. The professional card's first start took 28 seconds including compilation. That 0.95-second result is warm.

The animation uses [different scene content](https://github.com/geerlingguy/windfall/blob/8607fbd713211e6e2e3b6c0801b269196ab97c3d/docs/charts/README.md), 2048×858 and 16 samples per frame. To get the shot working in Blender 4.2, the test disables subdivision and loses some vegetation. It's a measurement of that adapted shot. Multiplying the still time by 70 won't predict it.

One tempting explanation doesn't hold up well. The RTX rendered the first frame in 9.59 seconds and repeated it at the end in 9.65. There's little sign of a sustained slowdown in that check. With the scene, sampling and compilation strategy all changing, the data can't pin those extra 225 seconds on Thunderbolt alone.

## Keep a small model on one GPU. Split a big one when necessary.

[Windfall's benchmark page](https://windfall.jeffgeerling.com/) measures reading the prompt and generating the answer separately. These are Llama 3.2 3B Instruct Q4_K_M results, in tokens per second, for a 512-token prompt and a 128-token generation test.

| Device | Prompt processing | Generation | Generation vs. M4 |
|---|---:|---:|---:|
| M4 mini, built-in GPU | 555.12 | 45.92 | 1.00× |
| M4 mini + RTX 3060 12 GB | 1,800 | 117.2 | 2.55× |
| M4 mini + RX 9070 XT | 2,699.9 | 205.5 | 4.48× |
| M4 mini + RTX PRO 6000 Max-Q | 8,152 | 338.4 | 7.37× |
| M5 Ultra, built-in GPU | 10,170.19 | 284.92 | 6.20× |

The 117 and 206 in the [original generation chart](imgs/windfall-mac-mini-egpu/llama.jpg) check out. The last two rows are more revealing: the Ultra reads faster, while the external professional card writes faster. Tagging a long subtitle transcript and turning a one-line synopsis into a page of dialogue reward different columns.

Should the built-in GPU pitch in? In a [separate two-GPU experiment](https://github.com/geerlingguy/windfall/blob/8607fbd713211e6e2e3b6c0801b269196ab97c3d/metal/llama.cpp/README.md#multi-gpu-acceleration), an RTX A2000 running the entire 3B model produced 98.5 tokens/s. Splitting it with the M4 brought that down to 63.8. For each generated token, the second group of layers waits for the first. Another device adds a handoff.

![Qwen3-Next 80B runs at about 41.4 tokens per second with layers split between the M4 and an RX 9070 XT](imgs/windfall-mac-mini-egpu/qwen.jpg)

*Source: [Geerling's Qwen3-Next test](https://www.jeffgeerling.com/blog/2026/windfall-gpu-driver-for-macos/). The top bar is one external GPU. Only the middle two use both GPUs.*

Now try the 33.1 GB UD-IQ3_XXS version of Qwen3-Next 80B A3B. Neither the M4 GPU nor the 16 GB RX 9070 XT could hold it alone. The program put 23 of 49 layers on the card and left 26 on the M4. The weights stayed put. Only a few kilobytes of intermediate results per generated token crossed the boundary. That took generation from 20.37 tokens/s with the M4 and CPU to **41.44 tokens/s**.

The setup hasn't created a single 48 GB pool of unified memory. An application that can't split the work may still run out of memory.

## For video editing, test playback first

With the RX 9070 XT, 4K HEVC encoding rose from the M4's default 57.9 to 78.1 fps. Decoding fell from 157.2 to 94.7 fps. Geerling also got 101.5 fps from the M4 encoder itself by prioritizing speed. The [test notes](https://github.com/geerlingguy/windfall/blob/8607fbd713211e6e2e3b6c0801b269196ab97c3d/docs/charts/index.html) don't establish equal image quality across those settings, so frame rate alone won't settle the choice.

A model can keep its weights on a card. Video frames may have to travel. For scale, an uncompressed 3840×2160 RGBA8 frame takes about 33 MB. At 60 fps that's nearly 2 GB/s one way, against roughly 3 GB/s on the USB4 setup Geerling describes. Real pipelines may use YUV or keep frames on the card throughout. The arithmetic tells you what to check, not how fast every video application will run.

If I owned a spare GPU and regularly ran a model that fit on it, I'd try this on a test Mac. Before buying a card for editing, I'd measure dropped frames in playback, seek latency and full export time with the footage I actually use.

One more cost matters. The [public package still requires disabling System Integrity Protection](https://github.com/geerlingguy/windfall/blob/8607fbd713211e6e2e3b6c0801b269196ab97c3d/README.md#apple-silicon-macs). Geerling tested [a more limited, developer-signed setup with SIP enabled](https://github.com/geerlingguy/windfall/blob/8607fbd713211e6e2e3b6c0801b269196ab97c3d/hosts/mac/README.md#with-sip-on) on an M4 MacBook Air with an RTX PRO 6000. That result doesn't cover every card or app. In line with [Apple's security guidance](https://developer.apple.com/documentation/security/disabling-and-enabling-system-integrity-protection), I wouldn't leave SIP off on a production workstation to keep an external GPU running.

---

**Data note:** The [companion CSV](sources/windfall-mac-mini-egpu/mac-results.csv) extracts 14 Mac configurations, including split runs, from the [chart source at `8607fbd7`](https://github.com/geerlingguy/windfall/blob/8607fbd713211e6e2e3b6c0801b269196ab97c3d/docs/charts/index.html). Blank cells mean no result in that table. Generation ratios divide throughput; film ratios divide the baseline shot time by the device's time. Dates, driver revisions and tuning vary by card.
