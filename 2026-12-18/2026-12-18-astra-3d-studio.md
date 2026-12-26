---
source: https://x.com/0xmovez/status/2133949526553567667
repo: https://github.com/0xCodez/astra-3d-studio
date: 2026-12-18
---

# 为什么做 72 帧动画要先渲染 73 帧？读懂 Movez 的 Astra 3D 工作室

[English](2026-12-18-astra-3d-studio-en.md) · 2026 年 12 月 18 日 · [Movez 原文](https://x.com/0xmovez/status/2133949526553567667) · [示例仓库](https://github.com/0xCodez/astra-3d-studio)

一盏台灯，镜头绕它转一圈，三秒后回到起点。每秒 24 帧，交付 72 帧。假如你让 AI 做这段动画，怎么知道它真的绕回来了？

Movez 在九节 3D 制作教程里引用了 Amir 的一个 Blender 练习：**低清预览先多渲染一帧，用它验收，交付时把它拿掉。** 这个小动作比“几句提示词出了大片”更值得学。它把“看着挺顺”变成了一个可以交给程序反复检查的问题。

![Movez 展示的镜头和台灯，分别以成片、素模和线框呈现](imgs/astra-3d-studio/mv3.jpg)

## 多出来的那一帧看什么

按从 0 开始的编号，第 71 帧的时间是 2.958 秒，第 72 帧才正好是 3 秒。先输出 0 到 72，共 73 张，比较第 0 和第 72 张。灯罩轮廓对不上，先查相机轨迹；轮廓对得上，桌面反光却跳了，去查灯光、材质动画或采样噪声。交付只取 0 到 71，否则播放器回到第 0 帧时，同一姿态会连放两次。

再把第 70、71、0、1 帧连起来看。镜头可以在终点骤停，下一轮又突然加速，首尾两张图仍会一模一样。**位置闭合，不代表速度连续。** 这也是为什么六张关键帧适合挑构图，却替不了一条低清动态预览。

这个练习和仓库里的默认动画要分开看。[模板的运动代码](https://github.com/0xCodez/astra-3d-studio/blob/1d816abe0d856c2ac40818a4912c6ee3f1b3d5f7/templates/scene/motion.js)写的是八秒一轮的校准陀螺。它按绝对时间算姿态，所以直接跳到第 5 秒，和从头播到第 5 秒，用的是同一个公式。如果换成布料或碰撞模拟，就得保存模拟缓存，或者从相同的初始状态重算，不能指望一个时间滑块自动复现历史。

![渲染、检查、修改和再次渲染的流程，来自 Movez 原文](imgs/astra-3d-studio/mv6.jpg)

## 下载工作室，为什么只看到一个陀螺

[项目文档](https://github.com/0xCodez/astra-3d-studio/blob/1d816abe0d856c2ac40818a4912c6ee3f1b3d5f7/docs/brief.md)给的例子是黄铜潮汐表，表盘上有蓝色珐琅和转动的月亮。装好依赖后，示例命令是：

```sh
npm run doctor
npm run brief -- "A brass tide dial with a blue enamel face and a turning moon" --slug tide-dial
npm run dev
```

打开本地的 `/work/tide-dial/`，看到陀螺就对了。`brief` 把需求写进 `work/tide-dial/BRIEF.md`，准备好能转动、能检查的 Three.js 场景，**这一步根本没调用语言模型**。还得把简报交给编程代理或美术师，换掉校准物，才会有潮汐表。想先看成品能怎么拆，可以直接打开[镜头检查示例](https://0xcodez.github.io/astra-3d-studio/examples/inspection/?model=lens)。

我读了仓库里两处决定验收能力的代码：

- [拍摄脚本](https://github.com/0xCodez/astra-3d-studio/blob/1d816abe0d856c2ac40818a4912c6ee3f1b3d5f7/tools/capture.mjs)用 Playwright 打开浏览器，等页面主动报告画面就绪，再读取指定时刻的图像。脚本会捕捉页面异常、资源加载错误，还会阻止外部资源请求。少了一张贴图，应该先修依赖，别让 AI 把缺图当成灯光问题。
- [几何检查](https://github.com/0xCodez/astra-3d-studio/blob/1d816abe0d856c2ac40818a4912c6ee3f1b3d5f7/templates/scene/qa.js)逐个投影静态网格和实例网格的顶点，检查有没有越出相机视锥，尺寸等数值是否有限，三角形数量是否大于零。若单位是米，最低点到地面的距离还必须小于 0.5 毫米。

最后一条很有意思。表壳悬空，只有一颗装反的螺钉碰到桌面，最低点测试也可能通过。表针被外壳完全遮住，顶点仍然可以全在画面里。对这只表，我会加两项专门的验收：转完一圈，指针和表盘最小间隙是多少？从交付机位看，月亮有几帧被挡住？这两项是我的建议，不是模板已有的能力。

## 同一辆车，为什么要看三遍

![原文的街景与出租车分解图：成片、素模与线框](imgs/astra-3d-studio/mv5.jpg)

假设导演说“出租车像玩具”。直接让模型“更写实一点”，它很可能加一层雨水和霓虹。我的做法是锁住相机和时间，只切换画面显示方式。

| 先看哪一版 | 能定位什么 | 下一轮只改什么 |
|---|---|---|
| 线框 | 轮拱是不是折成了多边形，车窗边缘有没有厚度 | 截面、细分和倒角 |
| 统一灰材质 | 车轮有没有压在路面上，街道与车身的比例是否可信 | 尺寸、接触和主光方向 |
| 最终材质 | 车漆、轮胎、湿路面是不是都反出一样宽的亮斑 | 分开调整粗糙度和表面细节 |

同一镜头能重拍，才能知道这一轮修改有没有用。还要固定随机种子、浏览器和渲染环境；[Playwright 的截图对比说明](https://playwright.dev/docs/test-snapshots)也提醒，硬件和系统差异可能改变像素输出。

## 我会怎样用这九节课做一个镜头

**先选交付物。** 要网页上能拖、能绕看的产品，用 Three.js。要精修一条三秒广告，先试 Blender 脚本和 Cycles。要在复杂场景里实时走位，再考虑 Unreal，用 Sequencer 留住镜头，通过 [Movie Render Pipeline](https://dev.epicgames.com/documentation/en-us/unreal-engine/movie-render-pipeline-in-unreal-engine) 输出。只有现成引擎限制了某个关键效果，才值得把时间花在自写 C++ 渲染器上。它们是几条可选路线。

**简报写到能拍的程度。** 比如：“雨停后的修表铺，桌面靠左有一扇窗，右面是暗墙。镜头从表盘正前方绕到侧面，末尾让观众看清指针离开表面的高度。先交三张灰模和一条低清预览，暂时不要景深。”这里有场地、光线、机位和验收条件。几个人或几个代理并行时，先统一单位、原点、转轴和材质名，再分表壳、机械结构和灯光。

![原文把场景简报写成勘景记录](imgs/astra-3d-studio/mv16.jpg)

**让最贵的计算排在最后。** 按原文举的三小时预算，头 15 到 20 分钟就要看白模。假如镜头侧移后表针根本看不见，此时调高机位比等 4K 渲完再返工便宜。至于素材，原文也写到先生成参考图、用 Tripo 做资产、回 Blender 修形、再进 Unreal 拍摄。代码能调度这条链，并不意味着每个物体和每张贴图都来自代码。

原文里有两次提示、62 分钟做出城市的案例，也有 23 小时、68 次提示、中途两次重来的游戏。交付物不同，不能拿提示次数给下一个项目报价。我更想测的是：**导演第二天要求把相机再向右移半米，团队能保留多少已经通过的工作？** 如果表还在转，指针仍有间隙，原来的灯位没有走样，只需要检查新露出来的背面，这套工作室才真正省了钱。

延伸阅读：[从白模到视频，哪些空间信息值得保留](2026-12-18-ai-video-blockout.md)。本文依据原文和[仓库版本 1d816ab](https://github.com/0xCodez/astra-3d-studio/tree/1d816abe0d856c2ac40818a4912c6ee3f1b3d5f7)阅读分析，未复跑作者的制作计时。配图均来自 Movez 原文。

<details><summary>原文配图索引（19 张）</summary>

[封面](imgs/astra-3d-studio/mv0.jpg) · [五种制作组合](imgs/astra-3d-studio/mv1.jpg) · [工具对比](imgs/astra-3d-studio/mv2.png) · [镜头与台灯](imgs/astra-3d-studio/mv3.jpg) · [Unreal 工作流](imgs/astra-3d-studio/mv4.jpg) · [街景与出租车](imgs/astra-3d-studio/mv5.jpg) · [审片循环](imgs/astra-3d-studio/mv6.jpg) · [提示词示例](imgs/astra-3d-studio/mv7.jpg) · [插件设置](imgs/astra-3d-studio/mv8.jpg) · [几何检查](imgs/astra-3d-studio/mv9.jpg) · [场景案例](imgs/astra-3d-studio/mv10.jpg) · [代理分工](imgs/astra-3d-studio/mv11.jpg) · [飞行器资产](imgs/astra-3d-studio/mv12.jpg) · [时间与费用案例](imgs/astra-3d-studio/mv13.jpg) · [Blender 视窗](imgs/astra-3d-studio/mv14.jpg) · [任务拆分](imgs/astra-3d-studio/mv15.jpg) · [勘景简报](imgs/astra-3d-studio/mv16.jpg) · [资产来源](imgs/astra-3d-studio/mv17.jpg) · [会话设置](imgs/astra-3d-studio/mv18.jpg)

</details>
