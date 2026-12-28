# Astra Hand：把手做得更逼真，为什么要改那颗球？

[English](2026-12-27-astra-hand-en.md) · [项目源码](https://github.com/petergpt/astra-hand) · [在线旋转模型](https://hand-movement.petergostev.chatgpt.site/#3d/6/4/44/auto)

把下面两只手的手腕遮住，只看指缝。左边像是拿着一颗球，右边却能让人感觉到手指在使劲。最明显的线索是一小截青绿色的泡沫，挤过了两根手指之间的缝隙。

![作者提供的同步动画：第一版和第六版挤压泡沫球](imgs/astra-hand/grip.webp)

[petergpt 的 Astra Hand](https://github.com/petergpt/astra-hand/tree/7be9becab8ea78a50ce5594f9100606ff50e9790) 保留了六套独立编译的 C++20 代码。按作者的记录，GPT-6.3-Astra 先做出一只手，再沿着同一份设计改了五轮。每版都要做八个动作，从打响指、转笔到让硬币滚过指节。每个动作四秒，24 帧/秒。

第一版和第六版连手腕角度、指甲和布光都不同。直接看成片，很难说是哪一笔让人看出了力气。好在这里能改代码重拍。

## 同一只手，只改一行

我们把第六版的握球动作停在帧索引 44，也就是播放器的第 45 帧。保留手势、镜头、材质和光照，只在一份独立副本里改了 [foam.h](https://github.com/petergpt/astra-hand/blob/7be9becab8ea78a50ce5594f9100606ff50e9790/versions/06/foam.h#L43-L63) 的返回值。

```cpp
// 原版
return (surface-strain*push)*factor;
// 对照版：去掉受压时向外鼓出的项
return surface*factor;
```

| 对照版：去掉鼓包 | 原版：保留鼓包 |
|---|---|
| ![对照版，指缝间的球面缩回](imgs/astra-hand/v6-no-push.png) | ![原版，泡沫从指缝里挤出来](imgs/astra-hand/v6-original.png) |

左边的手指仍然能压进球里，但球面大多退在指头后面。右边有两道泡沫翻到手指侧面，连指甲旁边的阴影也变了。**凹进去，说明手指碰到了球；旁边又鼓出来，才让人看出这颗球有多软。**

可以粗略量一下。两张本地渲染图都是 1280 × 720，以左上角为原点，在 `490 ≤ x < 760`、`200 ≤ y < 460` 的区域，把 8 位 RGB 中 `min(G, B) - R > 50` 的像素当成青绿色。对照版有 **3,783** 个，原版有 **7,528** 个。把阈值换成 40 或 70，比例仍接近两倍。这个数只描述这一个视角露出的颜色面积，不能换算成握力或泡沫体积。

## 松手以后，指印留在哪里？

![第一版本地渲染，同样是握球动作的帧索引 44](imgs/astra-hand/v1-original.png)

上图才是真正的第一版。它[已经会给手指让出空间](https://github.com/petergpt/astra-hand/blob/7be9becab8ea78a50ce5594f9100606ff50e9790/versions/01/main.cpp#L174-L190)：先用一个椭球表示泡沫，再根据离手指表面的距离，把接触处平滑地压回去。第六版在此基础上回答了三个更具体的问题。

1. **哪根手指先动？** [动作代码](https://github.com/petergpt/astra-hand/blob/7be9becab8ea78a50ce5594f9100606ff50e9790/versions/06/move.h#L793-L906)给握紧和松开安排了不同的速度。四根手指各有时间偏移，小指还有额外的弯曲和外展。手腕也会在卸力时回摆。
2. **泡沫往哪里走？** [球面函数](https://github.com/petergpt/astra-hand/blob/7be9becab8ea78a50ce5594f9100606ff50e9790/versions/06/foam.h)给六个方向分配不同的鼓出幅度和宽度，其中三处对准指缝。鼓出量随挤压参数的平方增加。参数从 0.5 变成 1，这一项就变成四倍。另有[接触计算](https://github.com/petergpt/astra-hand/blob/7be9becab8ea78a50ce5594f9100606ff50e9790/versions/06/field.h#L258-L296)限制泡沫绕过指尖的程度，免得盖住指甲。
3. **手指离开后，凹痕跟谁走？** [回弹代码](https://github.com/petergpt/astra-hand/blob/7be9becab8ea78a50ce5594f9100606ff50e9790/versions/06/foam.h#L8-L42)把五处指印的位置定在球面上，分别设定深度和消退节奏。手指已经抬起，指印还能在原处多留几帧。要是把凹痕绑在指尖上，松手时就像手指隔空拖着球皮走。

这也说明了这套方法的边界。作者知道这只手要握多大的球，能提前安排指缝和压痕的位置。换成一只纸杯，杯口在哪儿折、折了以后能不能弹回来，都得重新设计。

## 500 美元花在哪儿？

![作者提供的六版响指对照，均为帧索引 10](imgs/astra-hand/six-snaps.jpg)

换到响指，值得盯的是拇指和中指相接的那一点。六张图上的价格很容易让人误以为，右下角这只手每生成一次都要花 500 美元。

按作者的[用量表](https://github.com/petergpt/astra-hand/blob/7be9becab8ea78a50ce5594f9100606ff50e9790/reference/usage.csv)和[计价说明](https://github.com/petergpt/astra-hand/blob/7be9becab8ea78a50ce5594f9100606ff50e9790/REFERENCE.md#development-time-and-tokens)，实验使用 Codex 订阅，标签是把**累计开发用量**折成 API 价格后取整。第一版约 9.95 美元，第六轮新增约 212.05 美元，六轮合计约 499.92 美元，累计用时约 52 小时 48 分钟。这个数字既不是实付账单，也不是渲染费。

开发结束后，交到我们手上的是程序。原生渲染器用 CPU 计算手的形状、皮肤、道具和光照，重拍上面那一帧不需要调用大模型。六档价格来自同一条迭代路线，不能据此推断给任意项目多花 50 倍预算，就能得到相同的提升。

## 在本地复现

在 macOS 或 Linux 上，准备 Python 3.9 以上版本和 C++20 编译器。在[仓库](https://github.com/petergpt/astra-hand)根目录执行：

```sh
python3 hand.py check
python3 hand.py render 1 squeeze 44 --width 1280
python3 hand.py render 6 squeeze 44 --width 1280
```

要复现对照图，在另一份副本里改前面那一行，重跑最后一条命令。输出位于 `renders/v06/04/044.png`。我们在 Mac 上跑通了全部 48 组[快速检查](https://github.com/petergpt/astra-hand/blob/7be9becab8ea78a50ce5594f9100606ff50e9790/hand.py#L140-L155)：每组渲染三张 160 像素宽的图，首尾相同，动作采样帧与首帧不同。没有逐帧核验全部 4,608 张 4K 图。

![本地 Chrome 运行六版同步对照](imgs/astra-hand/local-compare.jpg)

[浏览器版](https://github.com/petergpt/astra-hand/tree/7be9becab8ea78a50ce5594f9100606ff50e9790/viewer)还要下载 [v1.0.0 离线包](https://github.com/petergpt/astra-hand/releases/tag/v1.0.0)。我们校验了 143 个资源文件，在桌面和手机尺寸的 Chrome 视口里测试了拖动、播放和切换版本。

看动作节奏，用 **Compare**，它播放预先渲染好的同步画面。想看指缝背面，切到 **3D model**，拖动时由 WebGL 画网格，停下后可由 WebAssembly 分块细算。把球转到背面再松手，比盯着皮肤纹理更容易判断：那几道指印到底有没有留在球上。
