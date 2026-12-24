---
source: https://x.com/rustaceans_rs/status/2135631704865808428
date: 2026-12-23
---

# fframes 比 Remotion 快 30 倍？先看每帧那 9.9 万个圆

[English](2026-12-23-fframes-render-en.md) · 2026-12-23 · [原帖](https://x.com/rustaceans_rs/status/2135631704865808428)

一条 10 秒的 4K 视频，fframes 花 4.07 秒导出，Remotion 的一条导出路径花了 131.64 秒。相除得到 32.31 倍。[@rustaceans_rs 提到的数字](https://x.com/rustaceans_rs/status/2135631704865808428)能从项目记录里算出来。

但要判断自己的视频能不能从两分钟缩到四秒，得先看看这十秒里拍了什么。

## 没有摄影机，只有十万个在变的元素

[项目的基准说明](https://github.com/dmtrKovalenko/fframes/blob/5a062f9a5ff783ef30f8a47344eb3b45b4df9754/render-bench/vs-remotion/README.md)描述了 20 块面板。每帧要移动 99,000 个互相遮挡的圆，改变颜色，其中一万个还在变半径。再加 1,000 个变化的数字。Remotion 版本给每个绘制对象一个有独立标识、读取当前帧的组件。十秒共 300 帧，合计约三千万次元素更新。

这是刻意让同一片像素被反复绘制的 SVG 压力测试。两边使用同一套动画数学，计时覆盖绘制、转换、编码器初始化、编码、封装和写盘。编译、浏览器启动、打包和三帧预热不在内。没有音频，MediaBunny 也不计从浏览器私有文件系统复制成片到宿主机的时间。

## 把四条路径放回同一台 Mac

项目说明页的主表混用了 M4 Max 和 M5 Max。我取了[同一台 M4 Max 的原始记录](https://github.com/dmtrKovalenko/fframes/blob/5a062f9a5ff783ef30f8a47344eb3b45b4df9754/render-bench/vs-remotion/measurements/m4-max-skia-fast-shapes.json)，用每条路径的导出毫秒数除以 4,074.223。

| 导出方式 | 生成完整 MP4 的时间 | 耗时相对 GPU 版 |
|---|---:|---:|
| fframes + Skia GPU | 4.074 秒 | 1.00 倍 |
| fframes CPU，tiny-skia | 81.141 秒 | 19.92 倍 |
| Remotion + FFmpeg | 118.680 秒 | 29.13 倍 |
| Remotion + MediaBunny | 131.637 秒 | 32.31 倍 |

最有解释力的是第二行。同一个 Rust 框架，换掉绘制与编码路径，差距就接近 20 倍。CPU 版用软件 x264，GPU 版用硬件 VideoToolbox。Remotion + FFmpeg 在这台 Mac 上也走硬件编码，仍需先把十万个对象画成像素。把全部差距记在 Rust 或编码器名下，都解释不了这张表。

每条路径只跑了一次，原始记录还有未提交改动标记。作者给出了绘图库的依赖说明。输出同为 30 fps、目标 8 Mbps 的 H.264，但没有等画质结论。以上是对作者数据的重算，不是独立复跑。

## 比跑分更容易用到的功能：把批注交给代码助手

![fframes 原生预览器，画面下方是胶片条和音频轨道](imgs/fframes-render/preview.webp)

在 [Hello World 源码](https://github.com/dmtrKovalenko/fframes/blob/5a062f9a5ff783ef30f8a47344eb3b45b4df9754/examples/hello-world/src/hello_world.rs)里，视频定义了帧率、画布和时长。每次调用 `render_frame`，程序按当前帧求出颜色等属性，返回这帧的矢量场景。要改第 6 秒的背景过渡，可以直接找到那条时间线。

再设想审片人说：「这里的数字压住单位了。」在[原生预览器](https://github.com/dmtrKovalenko/fframes/tree/5a062f9a5ff783ef30f8a47344eb3b45b4df9754#readme)里圈出位置并提交，预览进程可以输出一行带帧号、文字和标记的 JSON。带绘图的意见还有一张全分辨率 PNG。远程助手拿到的是本地路径，图片仍要另传。这一步很重要：它能把「这里」变成可复查的帧号和区域，但修改和复审仍需执行。

## 我的迁移门槛

数据动画、密集字幕和批量图表值得先试。访谈片则要先量时间花在哪里。假设绘图只占总工时的 20%，其余都在解码、剪辑和交付。即使让绘图快 30 倍，整条流程也只会快约 **1.24 倍**：1 ÷ (0.8 + 0.2 ÷ 30)。

我会挑一条真实项目，用同一台机器、同一份素材和输出规格，分别测第一次构建、改一处字幕到看到新帧、完整导出这三个时间。最后对照细字、透明边缘和音画同步。一条模板导出一千次，最后一项可能决定成本；一天来回改五十次的片子，第二项更值得优化。
