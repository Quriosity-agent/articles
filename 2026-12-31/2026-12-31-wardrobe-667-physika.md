---
source: https://x.com/dhruvalgolakiya/status/2138645922770800874
parent: https://x.com/dhruvalgolakiya/status/2138645918861668392
demo: https://wardrobe-physika.floralbox256.chatgpt.site/
date: 2026-12-31
tested: 2027-01-01
---

# Wardrobe 的 667 件单品：删掉贴图，为什么百褶裙上的月亮还在？

[English](2026-12-31-wardrobe-667-physika-en.md) · [Dhruval 的演示](https://x.com/dhruvalgolakiya/status/2138645918861668392) · [下载入口原帖](https://x.com/dhruvalgolakiya/status/2138645922770800874) · [Wardrobe 交互衣橱](https://wardrobe-physika.floralbox256.chatgpt.site/) · 2026 年 12 月 31 日发布，2027 年 1 月 1 日实测

我从 Wardrobe 下载了第 34 件单品 [Two Moons](https://wardrobe-physika.floralbox256.chatgpt.site/#piece/two_moons)，一条百褶裙。左半边是红色弯月和海浪，右半边是浅色满月和山。想知道这幅画怎么贴到这么多道褶子上，最简单的办法就是把贴图拿掉。

我在 Blender 里导入两次同一个文件，左边保留原材质，右边移除所有 24 个图片纹理节点，再放到同一组灯光下看。

![本地 Blender 对照渲染：左边原材质，右边去掉图片纹理节点，两侧的月亮与山水都保留下来](imgs/wardrobe-667-physika/maps.png)

*同一场景、同一朝向。右边仍有材质、顶点色和几何结构。这里拿掉的是图片输入，并没有把裙子换成白模。*

两个月亮都没消失。打开 GLB 文件看，名为 `Moon cream` 的材质分给了 **7,565 个三角面**，`Moon shadow` 又占了 **1,973 个**。紫色山丘和浪花也各有自己的材质分区。想把满月改成蓝色，可以先改这两组材质，不必沿着每道褶皱重画一遍。

## 667 是衣橱里的条目数

[Dhruval 在主帖里](https://x.com/dhruvalgolakiya/status/2138645918861668392)说，这批服装没用照片转 3D，也没做扫描，连针脚都是用代码做的。[下一条回复](https://x.com/dhruvalgolakiya/status/2138645922770800874)给出了能旋转、拉扯和下载的网页。

![作者演示视频封面：风衣的袖片、扣件和缝线分开展示](imgs/wardrobe-667-physika/video-cover.jpg)

*来源：[作者的演示视频](https://x.com/dhruvalgolakiya/status/2138645918861668392)。拆开的风衣展示了零件有多细。下载后能否单独选中每个零件，是另一个问题。*

我解析了网页随附的目录，数到 **667 个不同的 ID**：216 组套装、134 件外套、95 件下装、92 件上衣、83 件配饰和 47 项鞋履。想找角色全套造型，先点页面上的 Sets；想看一件衣服到底怎么做，单品更合适。

![Wardrobe 网页实测截图，首行有 Vesper、Thermocline、Harfang 和 Icehouse 四件外套](imgs/wardrobe-667-physika/wardrobe.png)

“用代码做”容易让人以为，每次打开网页，浏览器都要从一串公式把大衣重新缝一遍。从公开页面能核实的是另一段过程：目录为每个 ID 都列了基础包和一个带 `-air` 后缀的包。以 [Vesper 风衣](https://wardrobe-physika.floralbox256.chatgpt.site/#piece/vesper)为例，基础包已经装着压缩后的顶点、三角面索引、法线和 UV。浏览器拿到这些数据，解压后交给 Three.js 绘制。

这和作者用代码在发布前生成成衣完全相容。**制作时用什么方法，交付时给你什么文件，是两个问题。** 我能检查到网页的解码、交互和导出逻辑，没拿到从零生成这 667 件单品的完整制衣工程，无法独立核实每一针的来源。

## 风在吹，鼠标也在拉，背后是两套做法

Vesper 的运动包给出了具体数字：**20,806 个控制点、19 个面片组、每秒 30 帧、共 330 帧**。相当于约 11 秒运动。打开 Wind，网页按时间取相邻两帧，在保存的位移之间插值，再把变化传给细网格。一个显示顶点最多混合四个控制点的变换。风衣有近 20 万条顶点记录，整件衣服仍能跟着这套较小的网格动起来。

Pull 要处理作者事先不知道的事：你抓住了哪里，往哪边拖。页面找到抓取点附近连通的布片，把局部网格、约束和拖动目标发给后台线程。页面的组件声明写明，这里用的是 [Physika](https://github.com/voyager-so/physika) 的 CPU 布料实现，通过 WebAssembly 运行。求出的局部偏移叠加到原有姿态上，松手时逐渐淡出。**风吹用预存的运动，手拉才按你的操作局部求解。**

我关掉风，抓住画面左侧的衣摆，按住鼠标时用键盘触发下载，松手约 1.9 秒后再下载一次。对照静止版，三个文件的三角面索引相同。按住时有 **1,247 条顶点记录移动超过 1 毫米，最大约 8.26 毫米**。松手版的顶点坐标与静止版完全一致。这是一次特定位置的拖拽结果，换个抓点就会不同。

![把静止和吹风时下载的 Vesper 导入 Blender，左侧衣摆垂下，右侧已卷起](imgs/wardrobe-667-physika/poses.png)

*另一组实验：左边静止，右边开风后导出。两件风衣以相同尺度和朝向在 Blender 中渲染。看下摆的尖角和口袋旁的长带。*

## 导进 Blender，什么跟着过来了？

下载键的全名是 **Download current pose as GLB**。上图右边的下摆留住了风吹过的形状。在 Blender 里按播放，它不会继续飘。

我抽了三件单品，在 Blender 5.1.2 的空场景中分别导入，再用 Cycles 做了一张合照。

| 单品 | 三角面 | 材质 | 内嵌 PNG | 使用法线贴图的材质 |
|---|---:|---:|---:|---:|
| [Vesper 风衣](https://wardrobe-physika.floralbox256.chatgpt.site/#piece/vesper) | 333,652 | 15 | 8 | 11 |
| [Two Moons 百褶裙](https://wardrobe-physika.floralbox256.chatgpt.site/#piece/two_moons) | 237,511 | 15 | 6 | 12 |
| [Acetate 高跟鞋](https://wardrobe-physika.floralbox256.chatgpt.site/#piece/acetate) | 270,584 | 12 | 4 | 6 |

![本地 Cycles 渲染：Vesper 风衣、Two Moons 百褶裙和 Acetate 高跟鞋](imgs/wardrobe-667-physika/samples.png)

*为便于看细节，单品分别缩放，不代表三者实际比例。[本地渲染脚本](sources/wardrobe-667-physika/show.py)里列了所需文件和三组对照的运行方法。*

三个文件都有 UV 和顶点色，都没有底色贴图。内嵌 PNG 用在法线和金属度、粗糙度通道上，多组材质可以共用一张图。这就解释了为什么删图以后还有月亮：**图案的边界可以由哪些面分到哪种颜色决定，细小织纹如何反光则可以另交给贴图。** 裙子上的 24 个图片节点只引用了 6 张不同的 PNG。

每件单品在 Blender 里都是一个网格对象，没有骨架、顶点组、形态键、动画或布料修改器。能按材质挑出一组面，不代表每颗扣子都是独立物体。[glTF 格式](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html)本身支持蒙皮和动画，只是这三个导出文件没有携带它们。我核过整个目录，实际导入的是这三件。

## 给写实角色穿，先试一次抬手

做定妆图，我会直接选好角度和风吹姿态，导出后重新打光。做走路镜头，我会先让角色抬一次手。肩部得跟着上臂走，袖口得跟着手腕走，垂下来的带子还要能自己摆。如果一抬手整件外套就被提起来，增加织物贴图的分辨率帮不上忙。

我会保留高精度成衣负责画面，另做一层简单的网格，按角色体型调整肩、腋和腰的位置。先用骨骼权重带动贴身部位，再让[布料求解器](../2026-12-30/2026-12-30-physika-blender-cloth-benchmarks.md)处理宽松下摆和碰撞，最后把运动传回高精度网格。前一篇的 [NatuPy](../2026-12-29/2026-12-29-natupy-breast-motion.md)可以给身体表面增加局部位移，衣服能不能跟住它，还要看碰撞和绑定。这条角色流程是下一步建议，本次跑通的是下载、导入和静帧渲染。

我最想借用的是 Wardrobe 把显示网格和运动控制分开这招。**给裙边做金线，值得花三角面；决定裙摆往哪边飘，用不着把每条金线都送进求解器。** 至于把成衣打包进商业项目，页面的组件许可没有回答单品能否再分发，交付前还需向作者确认。
