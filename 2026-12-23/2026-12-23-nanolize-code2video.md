---
source: https://x.com/JamesDa55049936/status/2135571109789778247
repository: https://github.com/NVlabs/nanolize
examples: https://github.com/nanolize/code2video-nano
showcase: https://nanolize.github.io/nanolize-code2video-page/
date: 2026-12-23
---

# NVIDIA 的 nano-code2video 怎么拍视频？读完两个镜头的源码，再算那笔 53.2% 的账

[English](2026-12-23-nanolize-code2video-en.md) · 2026 年 12 月 23 日 · [路遥 / X](https://x.com/JamesDa55049936/status/2135571109789778247)

第 39.8 秒，太空电梯对接。假设导演想让观众多等半秒，下一版该改哪里？

打开这个镜头的工程，最值得先看的文件居然是 [audio.py](https://github.com/nanolize/code2video-nano/blob/701287507fbae9b01802431abd4f904e9cea17bf/wandering-earth-elevator/with-skill/audio.py#L1-L3)。对接时刻 `DOCK = 39.8` 就写在开头。机械撞击声、配乐和摄影机都来这里读时间。只改声音，画面会抢跑；只改一处常量，又不一定能把整段动作移干净。沿着这个数字往下追，正好能看懂代码做视频的长处和代价。

## 先分清下载到的两套东西

[NVlabs/nanolize](https://github.com/NVlabs/nanolize) 里有一套缩减现有代码库的工具。帖子说的 [nano-code2video](https://github.com/NVlabs/nanolize/blob/b184db3dbd47c0a0b7ee6bf2fb9164c314239319/nano-skill/nano-code2video/SKILL.md) 则是一份给编程助手读的制作指南，配了六份技术参考和一个浏览器捕帧脚本。它没有训练出一个新的文生视频模型。它改变的是助手怎么组织工程、试镜头和验收成片。

[另一个仓库](https://github.com/nanolize/code2video-nano)才放了影片的创作要求和渲染源码。21 个题目里有两个分别用两种模型做了对照，所以是 **23 组、46 个版本**。每组两边都是同一个编程模型写代码，一边不用技能，一边加技能。这里没有拿扩散模型做价格对照。

这份指南要求助手只读当前技术栈需要的参考资料，把时长、帧率和输出尺寸先定下来，重复使用的零件写成函数，镜头变化尽量写成表格。先把六到八张关键帧拼成一张图看构图和光照，修完再跑全片。这样有机会减少助手反复读文件、排查环境和等待渲染的开销。至于每一步各省了多少，公开对照没有单独测。

## 镜头一：太空电梯动了，还是地球在往下走？

| 不用技能 | 使用技能 |
|---|---|
| ![太空电梯基线版](imgs/nanolize-code2video/lift-base.webp) | ![太空电梯技能版](imgs/nanolize-code2video/lift-skill.webp) |

*图源：[项目展示页，太空电梯](https://nanolize.github.io/nanolize-code2video-page/#wandering-earth-elevator)。两张都是官方预览图，不是本地重渲染，也不能当作同帧画质盲测。*

[原始提示和执行要求](https://github.com/nanolize/code2video-nano/blob/701287507fbae9b01802431abd4f904e9cea17bf/wandering-earth-elevator/PROMPT.md)放在同一份文件里。开头写着 4K、60 秒，紧接着的交付条款明确改为 **1920 × 1080、24 fps、45 秒，共 1,080 帧**。两版都按后者交付。只读提示词，会把这场实验的渲染量看错。

技能版只有三个源文件。顺着它们看，有三处很像真实的摄影决策。

**先定摄影机和高度的关系。** [scene.py 的 SHOTS 表](https://github.com/nanolize/code2video-nano/blob/701287507fbae9b01802431abd4f904e9cea17bf/wandering-earth-elevator/with-skill/scene.py#L45-L77)记录每个时点的高度、相机距离、方位、高低、俯仰、焦距和朝向修正。程序在相邻记录间做三次插值，还按每秒 24 个时点检查上升速度没有变负。它能发现高度曲线意外回落，却不能判断构图好不好。

**让地面远离镜头。** [场景变换](https://github.com/nanolize/code2video-nano/blob/701287507fbae9b01802431abd4f904e9cea17bf/wandering-earth-elevator/with-skill/scene.py#L89-L96)把地面和地球所在的父节点往下移。高度超过 30 公里后，又逐步缩小它们。这样，同一段镜头既可以贴着机械结构看，又能把地球收进画面。地表、相机和电梯之间的相对运动决定观众看见什么；这里没有按真实时间模拟一次轨道飞行。

**把画面和声音绑在同一组事件上。** `scene.py` 从声音脚本导入时间点。对接时刻既出现在镜头表里，也触发撞击声和音乐变化。现在回到导演的修改：39.8 秒后面紧跟着一个 40.4 秒的镜头节点。把对接推迟到 40.3 秒，原先 0.6 秒的过渡只剩 0.1 秒。即使音画仍同步，相机也可能突然加速。改这一版，至少要把相邻节点一起重排，再看对接前后的连续画面。

[渲染脚本](https://github.com/nanolize/code2video-nano/blob/701287507fbae9b01802431abd4f904e9cea17bf/wandering-earth-elevator/with-skill/render.sh)让 Blender Cycles 输出 PNG 序列，生成立体声，再用 FFmpeg 合成。它检查帧数、重复帧、亮度变化、音视频时长和声音峰值，检查通过才把临时文件改名为成片。**这里省的是写工程和反复试错的成本，1,080 帧照样要画。**

## 镜头二：雨巷里，一盏灯为什么两秒后才亮？

| 不用技能 | 使用技能 |
|---|---|
| ![雨巷基线版](imgs/nanolize-code2video/rain-base.webp) | ![雨巷技能版](imgs/nanolize-code2video/rain-skill.webp) |

*图源：[项目展示页，Slow Light in a Rainy Alley](https://nanolize.github.io/nanolize-code2video-page/#slow-light-in-a-rainy-alley)。可以在原页同步播放，观察灯光抵达墙面和积水的先后。*

这个 [Three.js 题目](https://github.com/nanolize/code2video-nano/blob/701287507fbae9b01802431abd4f904e9cea17bf/slow-light-in-a-rainy-alley/PROMPT.md)把光速设成每秒 5 米。相机离灯泡 10 米，观众要等约两秒才看见灯亮。如果一块墙砖离灯 6 米、离相机 9 米，照到砖上再进入镜头的光走了 15 米，约第三秒才能看见。

[着色器](https://github.com/nanolize/code2video-nano/blob/701287507fbae9b01802431abd4f904e9cea17bf/slow-light-in-a-rainy-alley/with-skill/scene.js#L529-L549)正是在比较这两段路程之和与光已经走过的距离。相机一移动，第二段距离就变了。哪怕灯的位置不动，观众看到的光照边界也会改变。简单地在灯周围画一个向外扩大的亮球，拍不出同样的效果。

接下来，[draw(t)](https://github.com/nanolize/code2video-nano/blob/701287507fbae9b01802431abd4f904e9cea17bf/slow-light-in-a-rainy-alley/with-skill/scene.js#L745-L779)根据时间摆相机、更新动作，分几次处理反射、湿地面和主画面，再处理雾、辉光和调色。[capture.cjs](https://github.com/nanolize/code2video-nano/blob/701287507fbae9b01802431abd4f904e9cea17bf/slow-light-in-a-rainy-alley/with-skill/capture.cjs)把帧号换成秒数，分给六个浏览器工作进程。各进程读回像素，即使第 20 帧先于第 19 帧返回，队列也会按帧号送给编码器。电脑跑得慢，只会让出片更晚，不会让镜头里那盏灯晚一秒亮。

## 53.2% 是怎么算出来的？

我从[展示页](https://nanolize.github.io/nanolize-code2video-page/)提取了[23 组原始数字](sources/nanolize-code2video/comparisons.csv)，按两种方式复算。代码量按 token 计，不是文件字节数。会话 token 覆盖助手整次工作，不只算最后留下的代码。

| 指标 | 不用技能合计 | 使用技能合计 | 每组先算降幅，再平均 | 合计后再算降幅 |
|---|---:|---:|---:|---:|
| 代码 token | 787,701 | 304,963 | 51.4% | 61.3% |
| 会话 token | 263,163,006 | 98,525,984 | 68.7% | 62.6% |
| 页面列出的费用（美元） | 276.39 | 143.30 | 53.2% | 48.2% |

官方的三个百分比都能复算出来。前一种算法让每道题各投一票；如果你打算把这 23 组都做一遍，基线较贵的项目对预算影响更大，后一列更贴近这个问题。**其中 16 组至少有一侧的费用标为估算，页面也没有提供覆盖渲染机时和人工审片的完整账单。**

[霓虹城市](https://nanolize.github.io/nanolize-code2video-page/#neon-city)尤其值得看。页面报告代码量少了 74%，会话 token 却只少 0.95%，费用少 15.47%。太空电梯则从 26 个源文件变成 3 个，会话 token 少了 78.79%。两组放在一起，足以说明看成片目录有多小，猜不出助手中间花了多少工夫。

还有一项没法从表里读出来：质量。六组备注明确说没有进行盲评或独立图像评分，另有三组左右视频的时长不同。太空电梯的[基线脚本](https://github.com/nanolize/code2video-nano/blob/701287507fbae9b01802431abd4f904e9cea17bf/wandering-earth-elevator/no-skill/render.sh)还保留了坏帧重渲染、源文件冻结校验等流程。对于一次性演示，这些可能用不到；对一夜要跑完的长任务，重试机制就有价值。

## 我会拿第二版来验收

真要把这套方法放进制作流程，我会让同一批人再改两次：太空电梯的对接延后半秒，雨巷里把灯挪远两米。比较两边从接到修改到审片通过用了多久，哪些地方意外变了，前一次渲染哪些东西能复用。发布的两个示例默认都走整段输出，源码可编辑并不自动带来局部重渲染。

上一回看 [NVLabs 的《末班车》](../2026-12-07/2026-12-07-sana-video-code.md)，问题是跨镜头能否维持同一件道具。这次更具体：**导演改了一个时间点，灯光、动作、声音和摄影机中，哪些应该跟着走，哪些必须留在原地？** 能清楚写出这些关系，比单纯缩短文件更值得留下。

*核对范围：Nanolize `b184db3`，示例仓库 `7012875`。本地核对了 46 个版本的入口、主场景和创作要求路径，并用 Bash 做了入口脚本语法检查。未完整渲染影片，也没有复跑模型会话。*
