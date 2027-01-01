---
source: https://x.com/Lovislexus/status/2138341850373357757
original_post: https://x.com/alecharmon/status/2138082357391638889
project: https://github.com/alecharmon/smear
release: https://github.com/alecharmon/smear/releases/tag/v0.1.0
date: 2026-12-30
---

# smear 比 FFmpeg 快 14.3 倍？两条 WebM 转 MP4 命令，跑出了两种答案

[English](2026-12-30-smear-ffmpeg-en.md) · 2026 年 12 月 30 日 · [中文帖子](https://x.com/Lovislexus/status/2138341850373357757) · [Alec Harmon 的发布演示](https://x.com/alecharmon/status/2138082357391638889) · [smear 仓库](https://github.com/alecharmon/smear)

同一个 6 秒的 WebM，我让 smear 转两次 MP4。第一次用了 **5.450 毫秒**。第二次用了 **174.232 毫秒**，日志还告诉我，干活的是电脑上原来那份 FFmpeg。

两个文件都能播放，后缀也一样。区别在于，第一份交给一个只收 H.264 和 AAC 的客户，会被退回来。

这正是读懂“快 14.3 倍”的关键。用 Blood 写的 smear 接受熟悉的 FFmpeg 参数。碰到自己能处理的工作，它直接做；碰到处理不了的组合，它可以把整条命令交给原来的 FFmpeg。**命令写的是 smear，计时表里却不一定是 smear 的性能。**

![Alec Harmon 发布演示的封面](imgs/smear-ffmpeg/original.jpg)

*图源：Alec Harmon 的发布视频封面。下面的 Mac 测试另用合成样片，没有把演示视频当作测试输入。*

## MP4 是盒子，客户要的是盒子里的东西

打开项目的[样片生成代码](https://github.com/alecharmon/smear/blob/v0.1.0/dropin/tools/format_matrix.py#L101-L113)，可以看到它先把短片做成 VP9 视频、Opus 音频的 WebM。再看[格式矩阵里的输出命令](https://github.com/alecharmon/smear/blob/v0.1.0/dropin/tools/format_matrix.py#L65-L77)，同一行有两个都能产出 MP4 的选项。我在 Mac 上照着写了下面两条：

```bash
SMEAR_SAY=1 smear -y -i short.webm -c copy new.mp4
SMEAR_SAY=1 smear -y -i short.webm -c:v libx264 -crf 23 -preset fast -c:a aac -b:a 128k delivery.mp4
```

第一条是[换封装](https://ffmpeg.org/ffmpeg.html#Streamcopy)。程序取出已经压缩好的音视频包，写进新容器，整理索引和时间信息。它不需要还原每一帧，再决定哪些细节可以丢。结果仍是 VP9 和 Opus。第二条明确要求换成 H.264 和 AAC，这次需要解码再编码。

把作者的 Linux 数字放回[公开的测试命令集](https://github.com/alecharmon/smear/blob/v0.1.0/dropin/tools/everyday.txt#L49-L62)，就能看出，榜单里放在一起的其实是几种很不同的工作。

| 发布演示中的任务 | 作者报告的倍数 | 仓库中对应的操作 |
|---|---:|---|
| WebM → MP4 | 14.3× | 音视频流直接复制 |
| MOV → MKV | 13.4× | 换容器，保留编码 |
| 截取片段 | 13× | [示例](https://github.com/alecharmon/smear/blob/v0.1.0/dropin/tools/everyday.txt#L10-L12)用定位加流复制，切点受关键帧约束 |
| MOV → ProRes | 9× | 指定 ProRes 编码器，实际编码视频 |
| MP4 → HLS | 6.5× | 复制流，切分文件并生成播放列表 |
| MP4 → VP9 | 6.4× | 指定 VP9 编码器，实际编码视频 |

我没拿到能逐项对应这六个数字的 Linux 原始计时记录。表里能核实的是公开脚本怎么做这些任务。不能把 14.3× 当成 H.264 的编码加速，也不能反过来说项目所有提速都靠跳过编码。要判断 ProRes 和 VP9 那两项，还要核对实际执行路径、码率、画质和文件大小。

## Mac 实测：覆盖旧文件，连执行程序都变了

测试机是 Apple M4 Pro，使用 [smear v0.1.0 的 macOS arm64 版本](https://github.com/alecharmon/smear/releases/tag/v0.1.0) 和 FFmpeg 8.1。样片是 640 × 360、30 fps 的运动测试图，配 48 kHz 静音双声道。长版把短版无重编码循环十遍。两边各预热一次，交替运行，统计包含进程启动在内的耗时中位数。

| 操作 | 每边轮数 | 直接运行 FFmpeg | 运行 smear 命令 | 实际执行结果 |
|---|---:|---:|---:|---|
| 6 秒，换封装 | 11 | 24.172 ms | 5.450 ms | smear，快 4.44× |
| 约 60 秒，换封装 | 11 | 31.925 ms | 9.276 ms | smear，快 3.44× |
| 6 秒，转 H.264 + AAC | 7 | 183.440 ms | 174.232 ms | 两边都是 FFmpeg |

最后一行日志给出的理由是音频也需要 FFmpeg。这次两组中位数差了约 9 毫秒，但没有两套独立编码器可比。这个结果也不能用来推断所有 H.264 任务都会回退。

更意外的是第一轮测试。预热时输出文件还不存在，日志说 `done by smear: remuxed`。计时开始后，我复用文件名，日志变成了 `ffmpeg does it`，校验脚本当场报错。原来，即便传入了 `-y`，[输出文件检查](https://github.com/alecharmon/smear/blob/v0.1.0/dropin/place.blood#L49-L64)也可能把覆盖操作交回 FFmpeg。日志把属主、属组、特殊属性列在一起，没有指明本机具体触发了哪一项。

于是正式测试每轮都写新文件，另做一次不计时的覆盖。结果可重复。**对于反复导出到同一个预览路径的剪辑工具，首次导出和反复修改后导出，可能走的是两条路。**

## 省下的 18.722 毫秒，值得换吗？

速度快，如果少了一条音轨，当然不算赢。我用 FFmpeg 把每组最后一份输出从头解码到尾，再用 ffprobe 逐轨提取压缩包，按顺序比对内容哈希。6 秒样片的 **180 个视频包、301 个音频包**在两份换封装输出中都与输入一致。长样片的两条流也通过了同样的核验。

短片的两份 MP4 分别是 731,078 和 730,037 字节。容器写法可以不同，压缩内容仍然相同。这项检查不能替代对字幕、色彩信息、时间轴同步或客户设备兼容性的验收。

对我来说，最有用的数字是 **24.172 − 5.450 = 18.722 毫秒**。按这个差值估算，串行处理一千个这样的短片，大约省 19 秒。素材入库服务一天处理几十万个片段，这个差值就值得追。要是两小时的成片导出只有 5% 时间花在换封装上，即使这部分真快了 14.3 倍，其他环节不变，也只省约 5 分 35 秒。烧字幕、调色和合成照样得算。

这和[之前测两段视频拼接](../2026-12-24/2026-12-24-video-rendering.md)是同一个选型问题。我会先在素材入库和预览切片上试用，按实际日志统计多少任务由 smear 完成，再看整条队列节省了多少时间。成片交付先保留原流程，尤其是客户会拿编码规格验收的那一批。

## 复跑这组测试

[测试脚本](sources/smear-ffmpeg/compare.mjs) · [逐轮耗时、执行日志与输出核验记录](sources/smear-ffmpeg/results.json)

准备 Node.js 22+、带上述编解码器的 FFmpeg 和 ffprobe，在空目录放好脚本后运行：

```bash
SMEAR=/absolute/path/to/smear node compare.mjs
```

脚本自动生成素材，在独立的 `smear-test-*` 目录留下样片、各轮输出和 `results.json`。先看每组的 `route` 和单独记录的 `untimedOverwriteRoute`，再看 `median`。换一套素材或文件系统，最先变化的可能就是谁在干活。
