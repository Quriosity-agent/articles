# 大模型能取代视频扩散吗？看 NVLabs 的《末班车》把半个橙子递给了谁

[English](2026-12-07-sana-video-code-en.md) · [NVLabs / Sana 研究博客](https://nvlabs.github.io/Sana/Can-LLMs-Replace-Video-Diffusion/) · 2026 年 12 月 7 日

地铁末班车还没来。穿黄雨衣的 Maya 给拄拐杖的老人让座，递给他一个橙子。老人剥出一长条螺旋形的皮，把一半果肉还给她。她上车，他留在站台上。

这场戏最容易拍漂亮的是剥橙子的特写，最容易拍丢的是**老人把一半还给她**。少了这个动作，两个人之间就只剩单向的好意。NVLabs 用同一份六镜头剧本做了三版《末班车》，恰好把这两件事分开了。

![第 18 秒递出橙子，第 34 秒两版代码动画已经在分橙子，右侧老人还在剥皮](imgs/sana-video-code/orange.jpg)

*上排 18 秒，下排 34 秒。左起为 Fable 5.2 写实目标版、Fable 动漫版、MiniMax H3 纯文本版。[三联对照片](https://huggingface.co/datasets/Efficient-Large-Model/Sana-assets/resolve/main/Can-LLMs-Replace-Video-Diffusion/media/films/story-script.mp4)的脚本要求 40 秒，实际发布文件为 45 秒、24 fps。时间点按文件计。*

## 一份剧本，三种结果

Fable 5.2 生成代码，用 Blender 搭场景、安排角色和摄影机。动漫版沿用场景，换成取自 VRoid Studio 样例的角色和卡通着色。MiniMax H3 这一版则按文字生成各个镜头。对照的关键是，前两版可以让同一张长椅、同一套动作和机位跨镜头继续存在。

按[研究团队的逐镜核对](https://nvlabs.github.io/Sana/Can-LLMs-Replace-Video-Diffusion/#script-to-film)，两个代码版本都完成了六个镜头指定的动作。H3 版里，Maya 递橙子时站了起来，身后又多了一位老人。切到手部时已经在剥皮，接过橙子的动作没交代；该分给 Maya 的时候还在剥。最后她上了车，却没回头。

| 《末班车》版本 | 画面完成度 / 10 | 跨镜头一致性 / 10 |
| --- | ---: | ---: |
| Fable 写实目标版 | 4.8 | 7.8 |
| Fable 动漫版 | 6.3 | 8.3 |
| H3 纯文本版 | 8.3 | 4.3 |

这两列是 Claude 和 Astra（GPT-6.2）对每版 24 帧盲评的均分，动作是否完成由团队另行标记。三版里，动漫版的一致性得分最高，H3 的画面完成度最高。静帧评分回答不了手指是不是自然地剥开了橙皮，研究者自己也指出代码版的动作有些僵硬。

## 先让代码排戏，再让扩散模型看样片

同一场戏的第二轮对照更适合拿来设计工作流。团队给 H3 增加两个输入：每个镜头的首帧，以及 Fable 渲染的无纹理灰模视频。首帧给外观，灰模则把人物在哪儿、镜头怎么走交代给视频模型。

![上排对照远景里长椅和时钟的位置，下排对照递橙子时的近景](imgs/sana-video-code/guide.jpg)

*第 4 秒和第 20 秒，左起为 Fable、纯文本 H3、带引导的 H3。[引导实验原片](https://huggingface.co/datasets/Efficient-Large-Model/Sana-assets/resolve/main/Can-LLMs-Replace-Video-Diffusion/media/films/story-last-train.mp4)*

看上排墙上的钟。右图把座位和时钟带回了左图的正面构图，中图却是从老人身后斜拍。再看下排，右图的画面中心已经移到墙面。这组引导让头尾远景更听话，近景里 H3 仍会自行切镜、另选角度。需要卡死眼神和手部交接的地方，不能把灰模当成锁定机位的开关。

团队还把流程倒过来：让 H3 先处理第一轮样片，再让 Fable 看着结果改自己的场景。下图**左右两边最后都是代码渲染**，区别只在于第二轮有没有看过 H3 的版本。

![第二轮代码渲染对比，右侧老人的外套纹理更清楚，长椅和墙面构图相近](imgs/sana-video-code/feedback.jpg)

*第 12 秒和第 28 秒，左侧没有 H3 反馈，右侧看过反馈。可放大比较老人外套的织物质感和墙面受光。[反馈实验原片](https://huggingface.co/datasets/Efficient-Large-Model/Sana-assets/resolve/main/Can-LLMs-Replace-Video-Diffusion/media/films/story-h3-rounds.mp4)*

## 什么值得反复算？

[牛顿摆实验](https://nvlabs.github.io/Sana/Can-LLMs-Replace-Video-Diffusion/#physical-dynamics)里，团队用前四秒拟合六个数，预测到了后四秒的八次碰撞。碰撞早了一帧，能回去改参数。换到一段无人机拍摄的灯塔视频，沿原航线看着很清楚，转到没拍过的一侧，树木就拖成了长条。[缺失的视角](https://nvlabs.github.io/Sana/Can-LLMs-Replace-Video-Diffusion/#unseen-content)没有对应观测，再跑几轮也不等于找到了真实背面。扩散能补出可信的样子，仍不能证明那里原来就长这样。

成本差异也很大。[原文成本表](https://nvlabs.github.io/Sana/Can-LLMs-Replace-Video-Diffusion/#test-time-cost)里，场景与摄影机重建从首轮 28 美元增到合计 29 美元；剧本成片从 62 美元增到至少 853 美元，耗时栏为 48 小时。H3 的 4.80 美元则是按当时 768p API 单价折算的每分钟单轮费用。把多轮制作总账除以一次出片报价，算不出谁便宜多少倍。

## 给短剧团队的分工

[之前的玻璃熊](../2026-12-03/2026-12-03-code-as-pixels-glass.md)多了一盏灯，这次站台上多了一个人。两次都说明，一张好看的图很容易掩盖道具和角色数量的变化。下一场戏，我会先把剧本写成三个能验收的状态：整颗橙子在 Maya 手里，老人接过去，两个人最后各拿一半。

先在可编辑的场景里排好交接，再让视频模型试皮肤、衣料和光线。交接丢了就回去改走位或剪点，材质不可信再换渲染。**这组实验支持让代码接管一部分导演和剪辑工作，还不足以让它替代写实视频生成。**
