---
source: https://x.com/sleepyfishi/status/2138538514967077234
announcement: https://quixel.com/news/update-megascans-are-going-free-again
catalog: https://www.fab.com/sellers/Quixel%20Megascans
date: 2026-12-31
---

# 一块瓦片 294 MB：Quixel Megascans 再次免费，做游戏和 AI 短片省了哪一步？

[English](2026-12-31-quixel-megascans-free-en.md) · 2026 年 12 月 31 日 · [困困小鱼的原帖](https://x.com/sleepyfishi/status/2138538514967077234) · [Quixel 公告](https://quixel.com/news/update-megascans-are-going-free-again) · [Fab 素材库](https://www.fab.com/sellers/Quixel%20Megascans)

如果让 AI 给一条老街铺屋顶，它从素材库里找出一片缺了角的旧瓦，复制一千次，往屋顶上一排。你没花一分钱，却可能刚给一个远景安排了近十亿个三角面，外加一千个一模一样的缺口。

这片瓦确实存在。它在 Fab 上免费，原始压缩包 **294.23 MB**。至于要不要把它搬进场景，我想先问摄影师一句：镜头离屋顶多远？

## 23K 里面有什么

[Quixel 在 11 月 5 日的公告](https://quixel.com/news/update-megascans-are-going-free-again)确认了两件事：Megascans 全库在 Fab 恢复免费，更新后的条款允许用 Megascans 和 Megaplants 训练 AI 模型。12 月 31 日的[原帖](https://x.com/sleepyfishi/status/2138538514967077234)把这件事又带到了做游戏和短片的人面前。

![原帖视频封面。Fab 左栏显示 Megascans 商品分类，右下角是废弃走廊样例](imgs/quixel-megascans-free/poster.jpg)

我打开 [Quixel Megascans 店铺](https://www.fab.com/sellers/Quixel%20Megascans)，看到的数字与视频左栏一致：全部商品 **23K**，其中 3D 约 **9.4K**，材质与纹理约 **11K**，贴花约 **2.2K**，笔刷 **519**。带 K 的数字是界面的近似值。不能把它读成 23,000 个独立模型，更不能当下载文件总数。想找植物，还可以单独看 [Megaplants](https://www.fab.com/sellers/Quixel%20Megaplants)。

拿右下角那条走廊来说，破损的木板需要立体轮廓，墙面可以铺一套材质，墙角水渍则只占局部。它们在画面里挨着，在库里却可能分属三个类别。

## 一块瓦为什么要 294 MB

![Quixel 的风化水泥瓦。注意左侧断口、下沿的小缺角，以及弧面上的细小凹坑](imgs/quixel-megascans-free/tile.jpg)

[这块风化水泥瓦](https://www.fab.com/listings/6eb52376-8437-4c0b-991b-6bb2962e67dc?lang=en)的标注尺寸是 17 × 25 × 7 厘米。Quixel [用摄影测量采集实物](https://quixel.com/)，再处理成可供创作使用的资产。看上面的图，有三种细节值得分开做。

- 左边的断口会改变瓦片的外轮廓。镜头贴着屋檐滑过时，后面的天空会从缺口露出来，这里值得给几何细节。
- 弧面上细小的凹坑可以用法线贴图改变局部明暗。单靠法线做不出能看穿的缺口。
- 瓦面哪些地方反光集中、哪些地方反光散开，主要看粗糙度。换一个日照方向，反光应该跟着走。把高光画死在底色里，转动镜头就容易穿帮。[Three.js 材质文档](https://threejs.org/docs/pages/MeshStandardMaterial.html)

![Fab 的 FBX 文件信息：原始 ZIP 为 294.23 MB，三角面 1,926 至 999,996，纹理分辨率 1,024 至 8,192，贴图 9 张](imgs/quixel-megascans-free/formats.png)

展开商品页的 FBX 文件信息，三角面从 **1,926 到 999,996**，相差约 519 倍。页面还列了 9 张贴图，分辨率范围是 1,024 到 8,192。294.23 MB 指页面列出的原始 ZIP，不代表每种格式都这么大，也不是运行时显存占用。

按两个端点各排 1,000 片瓦，几何总量分别为 **1,926,000 和 999,996,000 个三角面**。这是剔除不可见部分、切换细节等级之前的算术量，不是实测帧率。用 [Three.js 实例化](https://threejs.org/docs/pages/InstancedMesh.html)可以让重复物体共用几何和材质，减少绘制调用，但它不会把每片瓦自动简化，更不会替你把缺口换个位置。

## 镜头拉远，瓦片只剩 17 像素

我用 [Three.js 透视相机](https://threejs.org/docs/pages/PerspectiveCamera.html)做了个小实验。画幅 1920 × 1080，水平视场角 60°，取一条 25 厘米的边，水平放在画面中央，与成像平面平行。把两端投到屏幕上，量它们相隔多少像素。

| 距离 | 这条边占多宽 | 我会怎么做 |
| ---: | ---: | --- |
| 0.5 米 | 831 像素 | 屋檐特写，保留前排瓦片的断口和厚度 |
| 5 米 | 83 像素 | 用较轻的网格，把表面凹坑交给法线，准备几种缺损变体 |
| 25 米 | 17 像素 | 大面用屋顶材质，只在天际线和破洞处保留独立瓦片 |

<details>
<summary>复算这三行数字</summary>

用 Three.js r180 运行以下 ES 模块。构造函数接收的是垂直视场角，所以先将水平 60° 换算过去。这里测的是一条边的投影，没有加载瓦片模型，也没有测 GPU 性能。

```js
import { PerspectiveCamera, Vector3 } from "three";

const width = 1920, height = 1080;
const vfov = 2 * Math.atan(Math.tan(Math.PI / 6) * height / width);
const camera = new PerspectiveCamera(vfov * 180 / Math.PI, width / height, 0.1, 100);
for (const d of [0.5, 5, 25]) {
  const x = offset => new Vector3(offset, 0, -d).project(camera).x;
  const pixels = (x(0.125) - x(-0.125)) * width / 2;
  console.log(d, Math.round(pixels));
}
```

</details>

这个判断对能写代码的 AI 很实用。让它先读分镜，算各个物件在整段镜头里最大会占多少像素，再决定拿哪一档文件。一个开场航拍最后贴到屋檐的长镜头，不能只看第一帧就把瓦片全烘进一张平面贴图。

## 拍一条走廊，最值钱的是能回去补拍

![Quixel 的废弃走廊样例。右边是窗和配电箱，地上有一块翘起的板，远处的门上有一扇小窗](imgs/quixel-megascans-free/corridor.jpg)

原帖里那条走廊叫 [Derelict Corridor](https://www.fab.com/listings/d825ff9c-77da-45a4-9619-c989e6dfdda6?lang=en)。它是一个 Unreal Engine 示例工程。上面的瓦片则有 FBX、glTF 和转换后的 GLB 等格式。**许可允许选择工具，不代表每个工程都能直接拖进 Three.js。**

沿用我们之前讨论的[三维白模拍摄法](../2026-12-18/2026-12-18-ai-video-blockout.md)，假设要拍一个人走到尽头、听到声音后回头的镜头。我会这样安排：

1. **先排走位。** 用方盒定走廊宽度、窗洞、门和柱子，让演员从右侧配电箱旁经过。先拍一条灰色预览，检查转身时门框会不会挡住脸。
2. **把细节放在有原因的地方。** 碎屑积在墙根，通行区留出一条路。管道下方可以放一张类似 [Concrete Leakage](https://www.fab.com/listings/919a15e5-66aa-4d29-aa40-c0bda19b3f0f?lang=en) 的贴花。这张贴花扫描范围只有 0.5 × 1 米，带透明度，水渍之外的墙漆仍能露出来。这是布景建议，不是对样例用料的认定。
3. **把反打当成验收。** 从另一头再拍回来。配电箱应该换到画面另一侧，仍固定在原来那根柱子上。导演要把它抬高 20 厘米，改一次场景，重出两个机位。用视频模型做最后一层处理，还要复查它有没有把箱子画回去。

如果只交一张概念图，直接生成可能更快。要连续拍正打、反打、日景和夜景，能重新打开同一条走廊，就能省下逐镜找回同一处细节的时间。

## 允许训练 AI，具体可以拿来学什么？

我会先做一组很小的配对数据：固定走廊、镜头和物体编号，在 12 个机位分别打 4 种光，渲染出 48 张彩色图，同步输出深度、法线和物体遮罩。再用相同机位渲染没有材质的白模。

这样可以把两个问题拆开考：换灯不动相机，水渍的位置能不能保持？换相机不动灯，模型能不能让箱子被柱子自然挡住？检验时再留一条没参加训练的走廊，才能区分模型学会了空间关系，还是只记住这 48 张图。这是一个拟议的实验设计，不是 Quixel 已经训练出的模型，也不是说 48 张图就够了。

![这块瓦片的详情页：Standard License，允许 AI 使用为 Yes，是否由 AI 生成为 No](imgs/quixel-megascans-free/rights-detail.png)

最后看清[这件商品](https://www.fab.com/listings/6eb52376-8437-4c0b-991b-6bb2962e67dc?lang=en)的两行小字。**Allows usage with AI: Yes** 说的是你能怎么用它，**Generated with AI: No** 说的是它怎么做出来的。两者完全可以同时成立。

按 [Fab 标准许可](https://www.fab.com/eula)，可以将素材用于商业影片和游戏，也可以同项目协作者私下共享。不能把原始素材当独立商品转卖或免费分发。开源一个网页项目时，我会公开摆放代码、占位模型和商品链接，把原始资产留在受控的项目目录中。训练许可也不能替公开发布原始数据集提供授权，其他卖家的商品还得按获取时的条款和 NoAI 标记单独核对。

**买过的人也值得查一次余额。** [官方退款说明](https://quixel.com/news/update-megascans-are-going-free-again)写明，2025 年 1 月 1 日及以后购买 Megascans 或 Quixel 合集的用户，需登录 Epic 账户并接受最新条款。符合条件的款项按公告应于 2026 年底前计入 Epic 账户余额，原许可保留，并获得新的 AI 使用权。不是原路退回银行卡。工作室合约仍按合同执行；有疑问可联系 [Fab 支持](https://support.fab.com/)。

*图片来源：[困困小鱼的原帖视频封面](https://x.com/sleepyfishi/status/2138538514967077234)、Quixel 发布的[瓦片](https://www.fab.com/listings/6eb52376-8437-4c0b-991b-6bb2962e67dc?lang=en)和[走廊](https://www.fab.com/listings/d825ff9c-77da-45a4-9619-c989e6dfdda6?lang=en)预览，以及本文截取的 Fab 商品详情。*
