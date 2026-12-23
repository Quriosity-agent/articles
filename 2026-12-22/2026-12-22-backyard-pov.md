---
source: https://github.com/RezAIT00/agent-demos/tree/main/prompts/backyard-pov
scene: https://github.com/RezAIT00/agent-demos/releases/tag/backyard-pov-scene
date: 2026-12-22
---

# 20 个 AI 用 Blender 拍了 60 秒：回头看时，后门为什么还在原位？

[English](2026-12-22-backyard-pov-en.md) · 2026 年 12 月 22 日 · [项目目录](https://github.com/RezAIT00/agent-demos/tree/main/prompts/backyard-pov) · [一分钟成片](https://github.com/RezAIT00/agent-demos/blob/d913075819323a6cda208ba3755c515f49295f4c/prompts/backyard-pov/generations/opus-5.6-claude-code-team/backyard-pov.mp4)

第 5.3 秒，从厨房旁边看出去，后门关着，玻璃上透着院子里的光。第 42.1 秒，人在草坪上转身，门洞里黑了一块。走回屋里，门扇仍向里开着，墙边还挂着出门前看到的那件衣服。

![第 5.3 秒从屋内看门，第 42.1 秒从院里看回同一处门洞](imgs/backyard-pov/return.jpg)

*本文四组画面均截自 RezAIT00 发布的 Backyard POV 成片。对公开 MP4 进行探测，规格为 1920 × 1080、30 帧每秒、1,800 帧、60 秒，带立体声音轨。*

作者让一个总控智能体带着 20 个 Claude Opus 5.6 智能体，在 Blender 里做了一次第一人称散步。整个镜头没有实拍素材，也没有交给视频生成模型续帧。**门的位置能保持一致，因为门只搭了一次。更难的是，负责房屋、镜头、声音和人体的四组人马，得同意门在第几帧开了多少。**

## 20 份提示词，先约好一个原点

打开[总任务书](https://github.com/RezAIT00/agent-demos/blob/d913075819323a6cda208ba3755c515f49295f4c/prompts/backyard-pov/prompt.md)，会看到一个容易被忽略的要求：每个智能体都要在合成后的场景里看自己的工作。负责树的智能体不能只交一棵单独看很漂亮的树。人在树下抬头时，枝叶挡掉多少阳光，才是这棵树在片子里真正的效果。

具体怎么把二十份工作拼起来？[平面图脚本](https://github.com/RezAIT00/agent-demos/blob/d913075819323a6cda208ba3755c515f49295f4c/prompts/backyard-pov/generations/opus-5.6-claude-code-team/source/core/layout.py)把后门门槛中心定为坐标原点，单位是米，往院子走是 Y 轴正方向，往屋里走是负方向。这个文件只由总控修改。其他人各管各的场景部件，装配脚本把它们链接起来，渲染请求进同一条队列。

这比反复在提示词里描述厨房在门的哪一边便宜得多。镜头从屋里转到屋外，物体在画面里的左右关系会变，世界坐标不用变。

## 第 12 秒，门开了，人却闭眼了

我按成片的时间码查了[门的逐帧记录](https://github.com/RezAIT00/agent-demos/blob/d913075819323a6cda208ba3755c515f49295f4c/prompts/backyard-pov/generations/opus-5.6-claude-code-team/source/core/door.json)和[动作事件表](https://github.com/RezAIT00/agent-demos/blob/d913075819323a6cda208ba3755c515f49295f4c/prompts/backyard-pov/generations/opus-5.6-claude-code-team/source/core/events.json)。把两个文件对起来，这段看似普通的开门就有意思了。

| 时间 | 场景里发生了什么 |
|---|---|
| 10.80 秒 | 开始下压把手，门扇仍关着 |
| 11.23 秒左右 | 门扇开始挣脱密封条 |
| 12.00 秒 | 门扇已经转过 45.2°，把手回到水平，画面却几乎全黑 |
| 12.97 秒 | 门碰到限位，随后回弹 |
| 42.10 秒 | 摄影机从院子回望，门仍开着约 97° |

![从 10.8、12、13、15 秒截取的四帧，第二帧几乎全黑](imgs/backyard-pov/threshold.jpg)

*第二格不是漏帧。事件表里的一次眨眼从第 357 帧开始，第 360 帧闭合，第 368 帧睁开。右下角又是一次眨眼。*

视线被眼皮遮住，声音却不能断。[混音引擎](https://github.com/RezAIT00/agent-demos/blob/d913075819323a6cda208ba3755c515f49295f4c/prompts/backyard-pov/generations/opus-5.6-claude-code-team/source/audio/engine.py)读取门扇角度，把它换算成门洞实际敞开的面积，再结合耳朵在门槛内外的位置，调整院子里的声音传进来的程度。门刚开一道缝，人还在屋里，室外声就已经可以透进来。

这是整套工程里我最想复用的设计。改开门速度时，只要更新动作记录并重跑依赖它的环节，画面和混音就有了共同的时间依据。给两个智能体各写一句「自然地开门」，很难让它们自己对到这个精度。

## 人眼和一台沿轨道滑行的摄像机差在哪儿？

[相机脚本](https://github.com/RezAIT00/agent-demos/blob/d913075819323a6cda208ba3755c515f49295f4c/prompts/backyard-pov/generations/opus-5.6-claude-code-team/source/work/CAMERA/build_camera.py)从落脚点出发，推算身体和颈部的位置，加上步态、呼吸与晃动。目光先移向目标，头部随后跟上。镜头在走路时有起伏，却不必把每一次身体晃动原样传到画面上。

明暗变化也有时间差。[曝光脚本](https://github.com/RezAIT00/agent-demos/blob/d913075819323a6cda208ba3755c515f49295f4c/prompts/backyard-pov/generations/opus-5.6-claude-code-team/source/post/adapt.py)读取亮度和视线信息，用快、慢两种响应计算适应过程，提前写好[每一帧的眼睛参数](https://github.com/RezAIT00/agent-demos/blob/d913075819323a6cda208ba3755c515f49295f4c/prompts/backyard-pov/generations/opus-5.6-claude-code-team/source/core/eye.json)。下面是我按帧索引读出的数值：

| 时刻 | 视线 | 模拟瞳孔直径 | 曝光补偿参数 |
|---|---|---:|---:|
| 0.6 秒 | 坐在屋里 | 4.84 mm | +1.37 EV |
| 20.1 秒 | 草坪上低头 | 3.17 mm | −2.35 EV |
| 27.0 秒 | 抬头看树冠 | 3.10 mm | −2.60 EV |
| 58.6 秒 | 回到室内 | 4.53 mm | +0.67 EV |

![27 秒抬头看树冠，58.6 秒回到屋里再看门](imgs/backyard-pov/light.jpg)

这些数值是创作者模拟人眼的参数，不是生理测量。提前算好曲线还有一个制作上的好处：半夜渲染中断，单独补第 811 帧时，不必先把前 810 张成片渲染一遍，才能知道这一刻眼睛适应到了哪里。

## 草地真的是代码写出来的吗？

![第 20.1 秒低头看鞋、草叶、裸地和树影](imgs/backyard-pov/shoes.jpg)

一部分是。作者说草坪上散布着约 26,700 簇草。翻到[模型和扫描素材清单](https://github.com/RezAIT00/agent-demos/blob/d913075819323a6cda208ba3755c515f49295f4c/prompts/backyard-pov/generations/opus-5.6-claude-code-team/CREDITS-models.md)，能看到大量外部模型、纹理和扫描资源，清单也注明有些下载后没用。单凭这份清单数不出成片实际用了多少张贴图。

[草地脚本](https://github.com/RezAIT00/agent-demos/blob/d913075819323a6cda208ba3755c515f49295f4c/prompts/backyard-pov/generations/opus-5.6-claude-code-team/source/work/LAWN/build.py)做的是素材本身做不到的事：鞋底落下时，附近草叶用大约四帧压低；脚抬起后，先弹回一部分，再慢慢恢复。远处的叶子、近处的草、屋里的窗帘和风声还共用[同一套风的变化函数](https://github.com/RezAIT00/agent-demos/blob/d913075819323a6cda208ba3755c515f49295f4c/prompts/backyard-pov/generations/opus-5.6-claude-code-team/source/core/wind.py)。

声音同样有实物来源。作者列出了[录音与授权清单](https://github.com/RezAIT00/agent-demos/blob/d913075819323a6cda208ba3755c515f49295f4c/prompts/backyard-pov/generations/opus-5.6-claude-code-team/CREDITS-sound.md)，制作笔记称用 61 段真实录音合成声场。没有用 AI 视频模型，不等于没有用现成素材。代码在这里负责让不同来源的东西对同一个脚步、同一阵风作出反应。

## 这 60 秒花了多少钱？

按[制作日志](https://github.com/RezAIT00/agent-demos/blob/d913075819323a6cda208ba3755c515f49295f4c/prompts/backyard-pov/generations/opus-5.6-claude-code-team/generation.json)，第一份任务在 18:40 发出，21:18 批准最终渲染，次日 01:59 完成带声音的版本。总计 **7 小时 19 分钟**，不含后续质检。[制作笔记](https://github.com/RezAIT00/agent-demos/blob/d913075819323a6cda208ba3755c515f49295f4c/prompts/backyard-pov/generations/opus-5.6-claude-code-team/NOTES.md)给出的最终渲染窗口约 4 小时 36 分钟。单张 RTX 3090 同时还在跑另一个项目，Blender Cycles 用 48 个采样和降噪，平均每帧约 9.2 秒墙钟时间。

我按日志里列的价格复算了 20 个执行智能体的用量：

| 类别 | Token 数 | 按日志单价折算 |
|---|---:|---:|
| 普通输入 | 6,074 | $0.02 |
| 一小时缓存写入 | 14,393,869 | $115.15 |
| 缓存读取 | 663,475,679 | $132.70 |
| 输出 | 4,225,090 | $84.50 |
| 合计 | 682,100,712 | **$332.37** |

缓存读取占 token 总量的 **97.3%**。所以 6.82 亿不是模型新写了这么多字。332.37 美元也只是按标价折算的执行智能体费用，没有算总控、显卡、人工和后续质检。把它除以 60 得到每秒 5.54 美元，不能直接拿去和视频模型的成片报价比。

## 拿到工程，能改什么？

[独立发布的场景包](https://github.com/RezAIT00/agent-demos/releases/tag/backyard-pov-scene)约 1.08 GB。解压时保留目录结构，用 Blender 5.2 或更新版本打开主文件。它链接 14 个场景部件，附有贴图。发布说明建议渲染时留出约 19 GB 内存和 6 GB 显存。只克隆 Git 仓库拿不到同样的场景，直接渲染场景也不会自动带上眨眼、眩光、视野边缘柔化和声音。

这次我核对了公开成片、源码和逐帧数据，没有重新渲染整个工程。作者也明确说，制作中途加了一条不让手入镜的限制。门把手转动时它在画外，门框还占据了约两秒的画面。这个镜头很好地解决了空间连续性，却没有接受手指握住把手这道近景考题。

如果要试这套方法，我会先挑一个修改要求：**把开门推迟半秒，其他地方尽量不动。** 在 30 帧的时间线上，这意味着门锁、门扇、视线、过门的脚步和声音都得重新对齐。能找出哪些文件受影响、哪些帧可以保留，才知道这 20 个智能体留下的是一次好看的演示，还是一套经得起导演改稿的工程。

延伸阅读：[让大语言模型先搭白模，能解决转身后的空间一致性吗？](../2026-12-18/2026-12-18-ai-video-blockout.md)
