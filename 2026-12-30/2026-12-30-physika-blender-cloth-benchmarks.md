---
source: https://x.com/BeyondTheBoxCN/status/2138092714302542075
demo: https://x.com/ravisparikh/status/2137637143711531039
repository: https://github.com/voyager-so/physika
release: https://github.com/voyager-so/physika/releases/tag/v0.4.2
benchmarks: https://github.com/voyager-so/physika/blob/v0.4.2/docs/benchmarks.md
date: 2026-12-30
---

# Physika 给 Blender 加速多少？果冻快了 8.5 倍，Mac 上的小手帕却慢了

[English](2026-12-30-physika-blender-cloth-benchmarks-en.md) · 2026 年 12 月 30 日 · [黑箱之外](https://x.com/BeyondTheBoxCN/status/2138092714302542075) · [Ravi Parikh 的演示](https://x.com/ravisparikh/status/2137637143711531039) · [Physika v0.4.2](https://github.com/voyager-so/physika/releases/tag/v0.4.2)

两只绿果冻同时掉进盘子。右边的计时器停在 8.3 秒，左边跳到 45.2 秒。看到这里按暂停，拿两个数字相除，Physika 大约快了 5.4 倍。可视频顶上明明写着 8.5 倍。

再往后走不到一秒，答案就出来了。

![同一段演示的两帧：左图 Blender 计时还在走，右图停在 70.3 秒，Physika 两帧都是 8.3 秒](imgs/physika-blender-cloth-benchmarks/jelly-timers.jpg)

*从[发布演示](https://x.com/ravisparikh/status/2137637143711531039)截取第 2.83 秒和 3.67 秒的画面，左右各是一组完整对照。底部小字注明 Blender 用 AMD EPYC 7R13 的 4 个线程，Physika 用 NVIDIA L4。*

[中文帖](https://x.com/BeyondTheBoxCN/status/2138092714302542075)读到的 45.2 秒是中途数字。最终是 **70.3 ÷ 8.3 ≈ 8.47 倍**。这里计的是烘焙：把物体在每一帧的位置和形变算好、存进缓存。材质、灯光和最后渲染出片还要另算。以下是我逐帧核对演示、读 0.4.2 源码并复算作者表格的结果，没有在本地重跑这组 GPU 测试。

## 那么，28 倍从哪里来？

[发布帖](https://x.com/ravisparikh/status/2137637143711531039)说最高 28 倍。最接近的是[计时表](https://github.com/voyager-so/physika/blob/v0.4.2/docs/benchmarks.md#how-long-it-takes)里一块落到尖刺上的布：5,041 个点，Blender 的质量步数开到 80，烘焙 120.2 秒，Physika 约 4.3 秒，作者列为 27.8 倍。表里还有一件达到 30.8 倍的宽袍，但双方都只跑了一次，作者还说 Blender 那版穿出来的样子不对。它们都不能代表普通衣服。

这张表换了比较条件：同一台机器，Blender 5.2.1 用 **8 个 CPU 线程**，Physika 用一张 L4。61 个布料场景中，作者给 Blender 找不到合格设置的有 19 个，另有 2 个只在 4 线程下合格，所以最后列了 40 个。选用计时当次通过检查的最快配置，通常取三次的中位数，不算寻找参数花的时间。表内还注明，有一个带孤立点的场景 Physika 自己也没过关。

| 要做的镜头 | Blender | Physika | 作者对成片观感的判断 |
| --- | ---: | ---: | --- |
| 306 个点的小手帕盖住瓶口 | 0.5 秒 | 1.9 秒 | 相近 |
| 人穿着 T 恤走路 | 39.7 秒 | 12.0 秒 | 相近 |
| 长皮衣敞着穿 | 51.7 秒 | 12.9 秒 | Blender 更好，衣服留在肩上 |
| 人翻身时压着厚毯 | 84.2 秒 | 7.5 秒 | Blender 的褶皱更柔软 |
| 系在脖子上的披风随人奔跑 | 125.7 秒 | 6.6 秒 | 相近 |

同一张表可以回答三个问题：

- **随便挑其中一场呢？** Physika 在 40 场里赢了 34 场。用每行公布的秒数算 `Blender ÷ Physika`，中位数约 **1.65 倍**。作者取一位小数报 1.6 倍。超过 5,000 个点的 10 场，中位数约 **4.2 倍**。
- **把这 40 场串行各烘一次呢？** 两列相加是 1,679.3 秒和 228.8 秒，相除 **7.34 倍**。那件宽袍一项就吃掉 Blender 699.9 秒。两边都扣掉它，整批倍率立刻降到 **4.75 倍**。这是按表推算的总量，不是另跑的批处理。
- **换到 Mac mini 呢？** [同机实测](https://github.com/voyager-so/physika/blob/v0.4.2/docs/benchmarks.md#on-a-mac)用的是 10 核、16 GB 的 M2 Pro。在约 4,000 点以下的 21 场里，Physika 有 **18 场更慢**。同一块小手帕，Blender 0.4 秒，Physika 4.3 秒。项目有 [Metal 和 CUDA 两条 GPU 路径](https://github.com/voyager-so/physika/tree/v0.4.2/cloth/src/card)，[支持 Apple 芯片](https://github.com/voyager-so/physika/blob/v0.4.2/docs/cloth.md#which-computer-it-needs)，但作者还没有给出公平的大布料 Mac 对照。

## 给红绸多切几刀，它应该变重吗？

![红绸从雕像面部滑下，折痕聚集在下巴和肩颈处](imgs/physika-blender-cloth-benchmarks/silk.jpg)

*Physika 演示中的红绸。下巴能不能挡住布是接触问题；滑到肩上以后折成什么形状，还要看布料本身。*

想象一块面积 1 平方米、每平方米 200 克的布。为了让褶皱更细，美术把网格从 1,000 个点加密到 4,000 个点。若沿用每个顶点 0.2 克的固定设置，整块布就从 200 克变成了 800 克。你只想增加细节，却连道具的重量也改了。

[Physika 的三角形质量计算](https://github.com/voyager-so/physika/blob/v0.4.2/cloth/src/solver.cpp#L619-L637)能看出一个关键差别。源码里的 `twice` 是三角形面积的两倍。每个角分到 `density × twice / 6`，三个角相加刚好是面密度乘面积。只要面积和材料不变，把一个三角形切成四个，总质量还是那 200 克。网格仍会影响褶皱精度，但不用为了抵消加密带来的额外重量重调一遍。

[求解器](https://github.com/voyager-so/physika/blob/v0.4.2/cloth/src/solver.cpp#L1-L7)把惯性、拉伸、弯曲、接触和摩擦放进同一个最小化问题，用牛顿法反复修正顶点位置。[软体](https://github.com/voyager-so/physika/blob/v0.4.2/docs/soft-body.md)又不同，像果冻这样有内部的对象按实体处理，压扁时会抵抗体积变化。这解释了为什么同一份 Blender 文件，换一个烘焙按钮，结果的形状也会变。

## 最值钱的可能是第一次就能看

![多只靠枕从空中落向沙发，彼此接触挤压](imgs/physika-blender-cloth-benchmarks/sofa.jpg)

*同一段[作者演示](https://x.com/ravisparikh/status/2137637143711531039)中的靠枕。单帧看不出有没有短暂穿插，验收还得回放接触前后。*

[61 个布料场景](https://github.com/voyager-so/physika/blob/v0.4.2/docs/benchmarks.md#cloth-against-blender)里，Physika 一次通过 58 个。Blender 开自碰撞、其余用默认值时通过 8 个；用作者事先配置过的文件各烘一次，Blender 通过 17 个；逐场精调，最多试到 47 套设置，最终通过 42 个。

这里的“通过”允许一定程度的浅穿插。作者甚至列了六个 Physika 通过检查却演错了的镜头：长皮衣滑下肩，跑步长裤卷成短裤，毛巾堆起来像木板。**算法能检查布有没有穿过身体，却不知道导演要求这件外套一直穿在身上。**

[另有 59 个软体场景](https://github.com/voyager-so/physika/blob/v0.4.2/docs/benchmarks.md#soft-bodies-against-blender)，作者明确说没有可比的整组耗时。按他们自己的目测，同一套初始设置下 Physika 胜 41 场，18 场相近。让 Blender 逐场换参数、甚至改用带内部弹簧或压力的 Cloth 后，变成 Physika 胜 4 场，50 场相近，Blender 胜 5 场。对熟练动画师和对一个要自己尝试参数的 AI，这组结果的意义完全不同。

假如要让智能体试一件窗帘，我会先留好原文件。装好扩展后，[命令行](https://github.com/voyager-so/physika/blob/v0.4.2/docs/cloth.md#command-line-and-python)可以这样把名为 `Curtain` 的布料烘到新文件：

```sh
physika doctor --json
physika bake curtain.blend --cloth "Curtain" -o curtain-baked.blend --json
```

先查设备和缓存，再从两台相机看拉开、堆叠、回落三个时刻。换成衣服，我会给它多一条要求：把领口相对肩膀的位置画成曲线，偏离设计范围就标出那几帧。接着让人只看这些帧和前后动作。[0.4.2 的发行说明](https://github.com/voyager-so/physika/releases/tag/v0.4.2)还专门修了首次保存时缓存可能丢失的问题，因此最后一步是关闭文件、重新打开、拖动时间轴。

在 Mac 上做一块低模桌布，我会先用 Blender 原生。要反复试高速披风，我会拿那条最容易穿帮的动作做对照，**从第一次按下烘焙，到导演愿意留下这一条为止，全程计时。** 一件四倍速滑下肩膀的皮衣，照样得返工。
