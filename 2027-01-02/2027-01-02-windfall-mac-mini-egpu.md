---
source: https://x.com/chaoxiao/status/2139202677364199929
canonical: https://www.jeffgeerling.com/blog/2026/windfall-gpu-driver-for-macos/
project: https://github.com/geerlingguy/windfall
benchmarks: https://windfall.jeffgeerling.com/
revision: 8607fbd713211e6e2e3b6c0801b269196ab97c3d
date: 2027-01-02
---

# M4 Mac mini 外接显卡追平 M5 Ultra？用 Windfall 渲染 70 帧，结果反过来了

[English](2027-01-02-windfall-mac-mini-egpu-en.md) · [@chaoxiao 原帖](https://x.com/chaoxiao/status/2139202677364199929) · [Jeff Geerling 的测试](https://www.jeffgeerling.com/blog/2026/windfall-gpu-driver-for-macos/) · [Windfall](https://github.com/geerlingguy/windfall) · [14 组 Mac 数据 CSV](sources/windfall-mac-mini-egpu/mac-results.csv)

一张图，0.95 秒对 1.1 秒，M4 Mac mini 外接 RTX PRO 6000 Max-Q 赢了。换成一段 70 帧的动画，Mac Studio 用了 7 分 41 秒，Mac mini 跑到 11 分 26 秒才交片。多等了 3 分 45 秒。

两组结果都来自 Jeff Geerling，软件都是 Blender 4.2 的 Cycles。要是你正打算给 Mac mini 添块显卡，我会先问一句：**你每天等得最久的，是出一张预览、跑一段动画，还是等本地模型写完一段话？**

![Jeff Geerling 的 M4 Mac mini 外接 RTX PRO 6000 Max-Q 测试台](imgs/windfall-mac-mini-egpu/dock.jpg)

*图：Jeff Geerling，[原始测试台](https://www.jeffgeerling.com/blog/2026/windfall-gpu-driver-for-macos/)。显卡、独立电源和扩展坞都在 Mac 机身之外。本文复核公开数据和代码，没有在本机安装驱动或重跑硬件测试。*

## 红框圈对了，但 187 美元只买到连接这一步

[Geekbench 7 的公开记录](https://browser.geekbench.com/v7/gpu/564747)里，主机确实是 2024 款 Mac mini，芯片是普通 M4，内存 **32 GB**，Metal 设备写着 NVIDIA RTX PRO 6000 Blackwell Max-Q。它跑了 357,621 分。按[项目数据表](https://github.com/geerlingguy/windfall/blob/8607fbd713211e6e2e3b6c0801b269196ab97c3d/docs/charts/index.html)，M4 内置 GPU 是 55,821 分，80 核 GPU 的 M5 Ultra 是 363,052 分。外接方案达到原来的 **6.41 倍**，距这次 Ultra 的成绩只差 **1.50%**。

![原帖对 Geekbench 7 Metal 和 Llama 3.2 3B 生成速度的标注](imgs/windfall-mac-mini-egpu/post.jpg)

*图：[原帖](https://x.com/chaoxiao/status/2139202677364199929)。注意下半张图第一行的小字：跑出 346 token/s 的主机是 Ampere Altra。项目后来列出的 M4 mini 配同型号卡的成绩是 338.4。*

价格要拆开看。187 美元是 JMT ADT-UT3G 扩展坞和线材的价格。还要另配电源和显卡。Geerling 从一台借测的戴尔工作站拆出了这张 96 GB 专业卡；按他当时给出的约 1.3 万美元估价，光卡就比拿来比较的整台 Mac Studio 贵。**有闲置显卡可以复用，和从零买齐这套设备，是两笔完全不同的账。**

## Mac 为什么能认出一张英伟达卡？

[苹果官方的 eGPU 支持](https://support.apple.com/en-us/102363)仍要求 Intel Mac。Windfall 自己补了几步：

1. **接通硬件。** 扩展坞通过雷电或 USB4 隧道传输 PCIe 事务。普通 USB-C 转接头即使插得进去，也不一定能把显卡接到这条总线上。
2. **把显卡交给应用。** [Mac 端的 DriverKit 扩展](https://github.com/geerlingguy/windfall/blob/8607fbd713211e6e2e3b6c0801b269196ab97c3d/hosts/mac/README.md)管理显卡的命令队列和寄存器。运行在应用里的 WindfallMetal 负责映射显存、提交任务。
3. **让显卡读懂计算程序。** [编译器](https://github.com/geerlingguy/windfall/blob/8607fbd713211e6e2e3b6c0801b269196ab97c3d/metal/README.md)把 Metal 的中间表示 AIR 转成 Mesa 的 NIR，再由 AMD 的 ACO 或英伟达的 NAK 生成目标机器码。应用原来交给 Metal 的一部分工作，就能落到外接卡上。

这条路径解释了为什么 llama.cpp 能跑，也解释了为什么不能看到 RTX 就默认 CUDA 软件能用。项目给 llama.cpp 打了补丁，让它能选中外接卡并调用合适的计算内核。3D 绘制、视频编解码又各有接入方式。[兼容表](https://github.com/geerlingguy/windfall/blob/8607fbd713211e6e2e3b6c0801b269196ab97c3d/README.md#apple-silicon-macs)把这些能力分开列，某张卡能跑 Geekbench，不能据此断言常用剪辑软件会自动认出它。

## 70 帧为什么改写了排名？

![Blender 单场景 Cycles 测试，外接专业卡在这项测试领先](imgs/windfall-mac-mini-egpu/blender.jpg)

*图：[Geerling 的单场景测试](https://www.jeffgeerling.com/blog/2026/windfall-gpu-driver-for-macos/)。横条表示每分钟采样数，右端小字才是耗时。*

| 设备 | 自建场景，单帧 | 《Sprite Fright》镜头，70 帧 | 相对 M4 内置 GPU 的整段速度 |
|---|---:|---:|---:|
| M4 mini 内置 GPU | 6.8 秒 | 46:10 | 1.00× |
| M4 mini + RTX 3080 Ti | 3.6 秒 | 36:19 | 1.27× |
| M4 mini + RTX 4080 SUPER | 1.9 秒 | 26:46 | 1.72× |
| M4 mini + RTX PRO 6000 Max-Q | 0.95 秒 | 11:26 | 4.04× |
| M5 Ultra 内置 GPU | 1.1 秒 | 7:41 | 6.01× |

[测试脚本](https://github.com/geerlingguy/windfall/blob/8607fbd713211e6e2e3b6c0801b269196ab97c3d/docs/charts/blender-bench.sh)写得很清楚：单帧是 1920×1080、128 采样，先编译预热，默认再跑三次取最快。专业卡第一次启动连编译用了 28 秒，图里的 0.95 秒是热身后的成绩。

动画换成了[另一个场景](https://github.com/geerlingguy/windfall/blob/8607fbd713211e6e2e3b6c0801b269196ab97c3d/docs/charts/README.md)，2048×858、每帧 16 采样。为适配 Blender 4.2，测试关闭了细分，部分植被也没保留下来。它测的是这个修改过的镜头，不能拿上面的 0.95 秒直接乘以 70。

还能排除一个很诱人的解释：专业卡第一帧 9.59 秒，片尾重新跑第一帧是 9.65 秒。**至少这次复测看不出明显的持续降速。** 场景、采样和编译策略都变了，现有数据不足以把多出来的 225 秒全算在雷电带宽上。

## 小模型留在一张卡上，大模型再考虑拆开

[Windfall 的测试页](https://windfall.jeffgeerling.com/)把读入提示词和逐字生成分开测。下面是 Llama 3.2 3B Instruct，Q4_K_M 量化，分别测 512 个输入 token 和 128 个输出 token，单位均为 token/s。

| 设备 | 处理提示词 | 生成文本 | 生成速度相对 M4 |
|---|---:|---:|---:|
| M4 mini 内置 GPU | 555.12 | 45.92 | 1.00× |
| M4 mini + RTX 3060 12 GB | 1,800 | 117.2 | 2.55× |
| M4 mini + RX 9070 XT | 2,699.9 | 205.5 | 4.48× |
| M4 mini + RTX PRO 6000 Max-Q | 8,152 | 338.4 | 7.37× |
| M5 Ultra 内置 GPU | 10,170.19 | 284.92 | 6.20× |

[原始生成速度图](imgs/windfall-mac-mini-egpu/llama.jpg)里的 117 和 206 都有出处。更有意思的是最后两行：Ultra 读得更快，外接专业卡写得更快。给一长段字幕挑一个标签，和给一句梗概扩写一页剧本，不能只看同一列。

要不要连 M4 那颗 GPU 一起用？[项目的双 GPU 对照实验](https://github.com/geerlingguy/windfall/blob/8607fbd713211e6e2e3b6c0801b269196ab97c3d/metal/llama.cpp/README.md#multi-gpu-acceleration)里，同一个 3B 模型全放在 RTX A2000 上能写 98.5 token/s，分给 A2000 和 M4 一起做，只剩 63.8。生成一个 token 时，后半段网络要等前半段算完。多一个设备也多了一次交接。

![Qwen3-Next 80B 分层推理，M4 与 RX 9070 XT 合作达到约 41.4 token/s](imgs/windfall-mac-mini-egpu/qwen.jpg)

*图：[Geerling 的 Qwen3-Next 测试](https://www.jeffgeerling.com/blog/2026/windfall-gpu-driver-for-macos/)。第一行由专业卡独立运行，中间两行才是双 GPU。*

换成 33.1 GB 的 Qwen3-Next 80B A3B（UD-IQ3_XXS），M4 单靠内置 GPU 装不下，16 GB 的 RX 9070 XT 也装不下。程序把 49 层中的 23 层放到外接卡，26 层留在 M4。权重各留各的，生成时过边界的是每个 token 几 KB 的中间结果。这样就能从 M4 加 CPU 的 20.37 提到 **41.44 token/s**。

这里没有凭空多出一整块 48 GB 的统一内存。换个不支持分层的软件，仍然可能报显存不足。

## 如果拿来剪片，我会先测回放

同一张 RX 9070 XT，4K HEVC 编码从 M4 默认的 57.9 提到 78.1 fps，解码却从 157.2 降到 94.7 fps。更有意思的是，作者把 M4 自己的编码器切到速度优先后，得到了 101.5 fps。[测试备注](https://github.com/geerlingguy/windfall/blob/8607fbd713211e6e2e3b6c0801b269196ab97c3d/docs/charts/index.html)没有给出这些设置的等画质对照，不能只按帧率判输赢。

模型权重可以长驻显卡，视频帧却可能需要来回搬。举个量级：一帧 3840×2160 的未压缩 RGBA8 约 33 MB，60 帧每秒单向就接近 2 GB/s。作者这套 USB4 连接的传输量级约为 3 GB/s。真实视频可能用 YUV，也可能全程留在显卡上。这笔算术的用途是提醒你检查帧在哪里，不是给所有视频工作流定一个速度上限。

我的选择很具体：手边已有一张闲置卡，常跑能装进显存的本地模型，值得拿备用机试。为了一条剪辑时间线专门买卡，我会先拿常用素材测连续回放掉帧、拖动定位和整段导出，再决定是否掏钱。

最后还有一项成本。[公开安装包仍要求关闭系统完整性保护（SIP）](https://github.com/geerlingguy/windfall/blob/8607fbd713211e6e2e3b6c0801b269196ab97c3d/README.md#apple-silicon-macs)。作者在 M4 MacBook Air 加 RTX PRO 6000 上验证过付费开发者自行签名、保留 SIP 的[有限功能路径](https://github.com/geerlingguy/windfall/blob/8607fbd713211e6e2e3b6c0801b269196ab97c3d/hosts/mac/README.md#with-sip-on)，不能推广到全部应用和显卡。按[苹果的安全建议](https://developer.apple.com/documentation/security/disabling-and-enabling-system-integrity-protection)，我不会为了常驻外接显卡，在主力工作机上长期关掉 SIP。

---

**数据说明：** [随文 CSV](sources/windfall-mac-mini-egpu/mac-results.csv)从 Windfall [`8607fbd7` 的图表源文件](https://github.com/geerlingguy/windfall/blob/8607fbd713211e6e2e3b6c0801b269196ab97c3d/docs/charts/index.html)提取 14 行 Mac 配置，包括双 GPU。空白表示该表没有数据。生成倍率按吞吐量相除，动画倍率按整段用时相除。不同卡的测试日期、驱动修订和调优设置不完全一致。
