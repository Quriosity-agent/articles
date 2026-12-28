---
date: 2026-12-28
type: article
---

# Nobody 的脸藏在哪？四行数据占了 18.4% 的源码

[English](2026-12-28-nobody-webgpu-face-en.md) · [新智元原文](https://mp.weixin.qq.com/s/YQsvzseRUVMtMhpi7oqSIA) · [在线试玩](https://lab.edizegemercan.com/posts/nobody/) · [项目源码](https://github.com/EddizEge/nobody) · [字节复核脚本](sources/nobody-webgpu-face/measure.mjs)

我把 Chrome 切到离线，打开一个 3.35 MB 的 HTML 文件。先把年龄拉到 13 岁，再点到 34 岁、84 岁。最后这张脸的眼皮垂下来，头发稀了，脸颊也瘪了。整个过程中，页面发出的 HTTP 和 HTTPS 请求数是零。

| 13 岁 | 34 岁 | 84 岁 |
| --- | --- | --- |
| ![本地离线渲染，13 岁](imgs/nobody-webgpu-face/07-local-13.png) | ![34 岁](imgs/nobody-webgpu-face/08-local-34.png) | ![84 岁](imgs/nobody-webgpu-face/09-local-84.png) |

*本机 Chrome 离线截图，数字来自页面滑块。首次出现人脸后，后台还会继续准备别的年龄。*

这反倒让[微信报道](https://mp.weixin.qq.com/s/YQsvzseRUVMtMhpi7oqSIA)里的一个说法更值得追问：如果没有图片、没有建模，浏览器怎么知道这人老了以后，哪一道皱纹该往哪里长？

**Nobody 没有随网页交付参考肖像，却交付了从肖像里量出来的数据。** 它也确实有三维模型。模型的一部分在加载时才建出来，所以你在下载目录里找不到现成的人头文件。

## 四行代码有多重

据作者 Ediz Ege Mercan 的[开发说明](https://github.com/EddizEge/nobody/blob/92cc8d2ab8a786dc62e78721d5c5da79521201b8/README.md#what-was-measured)，他用 Gemini 生成同一个虚构人物在 8、24、58 和 90 岁时的肖像。从中量出头型偏移、皱纹的位置和走向、色斑、肤色分布以及做表情时眼皮和嘴唇的位移。作者说他负责指导和反复检查，Claude Opus 5.6 在 Claude Code 中编写了代码，包括测量脚本。

作者公开了量出来的数，没公开原始肖像和测量脚本。我们能复现播放器里的这张脸，却不能把另一组照片扔进仓库，按一下按钮就换成另一个人。

我在提交 [`92cc8d2`](https://github.com/EddizEge/nobody/blob/92cc8d2ab8a786dc62e78721d5c5da79521201b8/README.md) 上跑了项目的行数统计，又打开四个年龄文件，分别只读第二行：

| 文件 | 年龄 | 单行字节数，不计换行 |
| --- | ---: | ---: |
| [ogrenci08.ts](https://github.com/EddizEge/nobody/blob/92cc8d2ab8a786dc62e78721d5c5da79521201b8/src/doku/ogrenci08.ts#L2) | 8 | 290,277 |
| [ogrenci24.ts](https://github.com/EddizEge/nobody/blob/92cc8d2ab8a786dc62e78721d5c5da79521201b8/src/doku/ogrenci24.ts#L2) | 24 | 328,017 |
| [ogrenci.ts](https://github.com/EddizEge/nobody/blob/92cc8d2ab8a786dc62e78721d5c5da79521201b8/src/doku/ogrenci.ts#L2) | 58 | 313,006 |
| [ogrenci90.ts](https://github.com/EddizEge/nobody/blob/92cc8d2ab8a786dc62e78721d5c5da79521201b8/src/doku/ogrenci90.ts#L2) | 90 | 303,882 |

合计 **1,235,182 字节**。项目计数工具追踪到 392 个文件，按磁盘上的原文计算共 6,712,107 字节，四行占 18.40%。这是源码的占比，不能直接套到压缩后的网页上。也还有其他文件存放脸型和表情数据。

报道里的 17,393 行对应[首个提交](https://github.com/EddizEge/nobody/blob/6d7ed038166e333833c3849921e12c53178f13fa/README.md#how-it-was-made)。我测的版本有 17,477 行，其中 5,626 行是 GPU 着色器。上面那三十多万字节的一行和一句普通的变量声明，在计数器眼里都只算一行。

![作者展示控制网格、几何表面、皮肤信息与最终光照](imgs/nobody-webgpu-face/04-layers.jpg)

*图来自项目文档。能看见线框和裸露的几何表面，也能看见光照最后补回了哪些细节。*

## 鼠标一拉，为什么会白一下？

我在 Mac mini 上用 Chrome 的 WebGPU 打开本地构建，把鼠标按在画面左侧脸颊，向左上方拖，随后松手。

| 按下前 | 按住向外拉 | 松开后 |
| --- | --- | --- |
| ![初始脸型](imgs/nobody-webgpu-face/01-before.png) | ![被拉起的脸颊](imgs/nobody-webgpu-face/02-pull.png) | ![松手后脸颊回弹](imgs/nobody-webgpu-face/03-release.png) |

看鼻翼到嘴角这一小片。鼠标只抓住一个地方，旁边的皮肤也被牵动。下面三层计算分担了这件事：

1. **脸上的东西得跟得上。** [头部网格](https://github.com/EddizEge/nobody/blob/92cc8d2ab8a786dc62e78721d5c5da79521201b8/src/kafes/kafa.ts)细分三次后有约 16.5 万个点。表情和年龄改变点的位置，保留编号。附着在脸上的细节就有了稳定的落脚处。
2. **受力要往周围传。** 按项目文档，皮肤下有 51,855 个四面体，模拟不同软硬程度的组织。拖动时它们约束彼此，松手后回弹。[标准物理步长](https://github.com/EddizEge/nobody/blob/92cc8d2ab8a786dc62e78721d5c5da79521201b8/src/fizik/kur.ts#L136)是 1/480 秒。它指模拟时间如何切分，跟显示器每秒画 480 帧是两回事；低性能路径还会合并求解步。
3. **颜色有自己的恢复速度。** [皮肤着色器](https://github.com/EddizEge/nobody/blob/92cc8d2ab8a786dc62e78721d5c5da79521201b8/src/fizik/harita.wgsl#L14)读取压力、局部面积变化和上一刻的状态，更新代表含血量的数值。变白和恢复使用不同时间常数。程序没有追踪某条毛细血管里的一颗红细胞，却保留了观众对“压一下再松开”的时间感觉。

这也是我最喜欢的设计。只给网格加弹性，像扯橡胶；只把鼠标附近涂白，像拿画笔擦脸。两种变化都受同一次形变影响，观众才容易把它看成皮肤。

## 更难骗过眼睛的，是眼睛

![眼睑、虹膜与湿润高光的局部动态](imgs/nobody-webgpu-face/05-eye.gif)

*眼部动图来自[新智元报道](https://mp.weixin.qq.com/s/YQsvzseRUVMtMhpi7oqSIA)。注意看眼球转动时，亮斑与虹膜之间的相对位置。*

假如把高光直接画在虹膜贴图里，眼球往左转，窗户的白色倒影也会跟着瞳孔一起跑。真实的倒影取决于光源、角膜朝向和观察位置。Nobody 的[眼睛着色器](https://github.com/EddizEge/nobody/blob/92cc8d2ab8a786dc62e78721d5c5da79521201b8/src/goz/goz.wgsl)把角膜和虹膜分开，视线经过角膜折射后才到虹膜。眼皮在眼球上投下的阴影、睑缘那条亮亮的液体也有各自的计算。

我又用本地页面的水杯朝眉间泼水。下面这帧里，水花还在往外飞，眼睛已经闭上了。

![本地 Chrome 实测，水花撞脸时眼睛闭合](imgs/nobody-webgpu-face/10-splash.png)

[水的计算](https://github.com/EddizEge/nobody/blob/92cc8d2ab8a786dc62e78721d5c5da79521201b8/src/su/deri.wgsl)也分了阶段。作者给满杯水分配了 34,800 个粒子，到了皮肤上改用水膜和水滴来表现。对近景镜头来说，水花离开画面之后，脸上还留着什么，和刚泼出去的那一下同样重要。

## 把年龄拉到 90，底下那套物理还是 58 岁

![项目文档中 8、24、58 和 90 岁四个基准头部](imgs/nobody-webgpu-face/06-ages.jpg)

[年龄模块](https://github.com/EddizEge/nobody/blob/92cc8d2ab8a786dc62e78721d5c5da79521201b8/src/yas/yas.ts)只有四个基准年龄。滑到 34 岁时，程序在 24 岁和 58 岁两个版本之间分配权重。滑块刻度还经过校正，例如用户选 42 岁，内部参与混合的是 40.5 岁。开发者的注释说，原来这一段看上去比标出的年龄更老。

更巧的是，软组织求解一直以 58 岁的头为基准，再把位移带到当前脸型上。握力、回弹阻尼、皮肤松弛和眼睑下垂等参数会跟年龄走。四个年龄共用一套求解框架，所以年龄滑块能连续动。它展示的是一位虚构人物的四套美术设定如何衔接，不能据此预言一个孩子 80 年后的长相。

## 能拿来给自己的角色用吗？

[之前看 GNM 时](../2026-12-21/2026-12-21-google-gnm-head.md)，我们关心的是如何从一张照片建立角色。Nobody 从另一头切进来：已经有了一个人，接下来怎样让他经得起鼠标、强光和水花的近距离检查？

如果做互动角色，我会先借用它处理**接触后果**的思路。让同一个受力点同时驱动脸型和肤色，让同一股风吹到头发、衣服和水滴上。用户会随时换方向、换工具，比起预先录好的表情数量，这些反应能不能对得上更容易露馅。

如果目标是批量制作不同演员，我会先核算另一笔成本：每张新脸如何获得拓扑一致的几何、跨年龄的肤色数据、嘴唇和眼睑的运动？这恰好是仓库没有交付的测量流程。**这里最容易复制的是那个 3.35 MB 的网页，最难复制的是下一张脸。**

---

**复核记录**：2026 年 12 月 28 日，Mac mini M4 Pro，Chrome 无头模式，WebGPU 适配器报告 Apple / Metal 3。Node 22.22.3、Vite 8.4.5；类型检查与构建通过，单文件 3,354,737 字节，gzip 约 2.49 MB。离线测试用本地文件，另在 localhost 验证拖拽、泼水与年龄切换。没有测持续帧率。构建后，在项目根目录用 Node 运行[复核脚本](sources/nobody-webgpu-face/measure.mjs)可核对体积。网格分层与四龄对照图来自 [Ediz Ege Mercan 的项目文档](https://github.com/EddizEge/nobody/blob/92cc8d2ab8a786dc62e78721d5c5da79521201b8/README.md)，附[原许可](imgs/nobody-webgpu-face/LICENSE.txt)。
