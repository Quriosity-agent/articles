# Anime Meadow：9 张贴图，怎么长出一整片能走进去的草地？

2026-12-29 · [English](2026-12-29-anime-meadow-en.md) · [Andrew DiZenzo 的原帖](https://x.com/andrew_dizenzo/status/2137779352645636541) · [项目源码](https://github.com/andrewtdiz/anime-meadow)

最值得停下来看的，是草地只长出一半的时候。画面前方还是一堵灰墙，脚下已经有了小路。两者之间，一圈发亮的方格正在散开。你能看到最前排的草叶弯起来，远一点的地砖却还纹丝不动。

![本地浏览器实测：前景已经长出草地，远处仍是灰色场地](imgs/anime-meadow/reveal.png)

这是 Andrew DiZenzo 用 Clay Engine 做的 Anime Meadow。转场中途可以转头，结束后能走到树下，回头看刚才走过的路。**程序记住了这片地上每个位置发生了什么，所以切换视角不用重新生成一张风景图。**

## 同一束光，为什么能指挥整片草地？

开场是游戏开发常用的灰盒：拿简单的墙、坡道和台阶试空间比例。墙上甚至还标着尺寸。

![本地浏览器实测：光点落下前的灰盒](imgs/anime-meadow/start.png)

[转场代码](https://github.com/andrewtdiz/anime-meadow/blob/2b8ebe1bd25abede1ca88bc25ca9e80ad8ca8ce7/src/reveal.ts)让光点在 0.75 秒后落地。落点和计时器交给各个着色器，它们用同一个 [wakeAge 函数](https://github.com/andrewtdiz/anime-meadow/blob/2b8ebe1bd25abede1ca88bc25ca9e80ad8ca8ce7/src/field/wave.ts)回答一个问题：**这股波经过我脚下多久了？**

比如，一处地面的答案是 0.3 秒，另一处是负 0.2 秒。前者已经可以出草，后者还要等。距离决定大致顺序，方向和噪声让波峰有的地方伸出去，有的地方缩回来。这样长出来的边缘有起伏，不像拿圆规画的。

不同物体按自己的节奏读这个时间。灰盒表面以半米为一格，先亮边，再向中心扭转收缩；飞起的小块也按相同的时序接手。草叶伸长后会轻轻回弹，树干逐渐长粗，叶簇还要再等一小会儿。按空格重播，最容易看清这几层的先后关系。

## 九张图到底画了什么？

我清点了[这个版本](https://github.com/andrewtdiz/anime-meadow/tree/2b8ebe1bd25abede1ca88bc25ca9e80ad8ca8ce7/assets)随项目交付的 `assets/`。下面不包括说明文档里的截图，也不包括程序运行时创建的阴影图和中间画面。

| 资源 | 数量 | 用途 |
|---|---:|---|
| 草甸 PNG | 6 | 云、地表覆盖、叶簇、小生物图集、两种岩石纹理 |
| 灰盒 PNG | 3 | 天空、地砖和砖面法线 |
| GLB | 2 | 岩石和碎石，一个文件可以装多种形状 |
| WAV | 3 | 风声、鸟声、光点落下时的音效 |

“用代码生成”说的是制作方法。作者把部分计算结果提前存成文件，打开场景时直接读取。例如作者说生成岩石要约五分钟，所以仓库附了烘焙好的模型。灰盒则由 Clay 按 `clay.json` 里的配置另行生成。九张贴图不能理解成整个项目只有九个美术资源，也不代表只要把九张图片交给引擎就能得到这幅画。

## 为什么近看也不像复制粘贴？

![作者制作图：一丛草是怎样排布的](imgs/anime-meadow/grass.jpg)

**草的密度跟着镜头走。** [grass.ts](https://github.com/andrewtdiz/anime-meadow/blob/2b8ebe1bd25abede1ca88bc25ca9e80ad8ca8ce7/src/field/grass.ts) 在高画质下给近景分配 11,000 丛草，每丛 7 片，相邻草叶转约 137.5 度。名义上有 77,000 片，但小路、距离和生长状态还会筛掉一部分。远一圈用 9,000 丛更简化的草。两片区域的中心放在镜头前方约 11 米，把细节花在接下来能看到的地方。风和脚步改变草尖的偏移，草根仍留在地上。

![作者制作图：用重叠的球体设计树冠](imgs/anime-meadow/leaves.jpg)

**树叶负责轮廓，树冠决定明暗。** [树冠的六套形状](https://github.com/andrewtdiz/anime-meadow/blob/2b8ebe1bd25abede1ca88bc25ca9e80ad8ca8ce7/src/field/trees.ts)由不同大小、位置的球体组合出来，再在表面铺叶簇。叶簇可以随风动，但受光还参考它所在那一团树冠的朝向。于是树边缘有碎叶，眯起眼睛看，整棵树仍有一块连贯的亮面。

![作者制作图：日照和阴影的配色](imgs/anime-meadow/light.jpg)

**暗面有自己的颜色。** [air.ts](https://github.com/andrewtdiz/anime-meadow/blob/2b8ebe1bd25abede1ca88bc25ca9e80ad8ca8ce7/src/field/air.ts) 给受光面的红、绿、蓝三个通道分别乘以 1.06、1.00、0.90，完全背光时则乘以 0.15、0.27、0.38。阴影里蓝色保留得比红色多。岩石也沿用这套冷暖关系，朝上的石面更容易长苔藓。树和石头虽然用不同方法建模，看起来却像同一个人画的。

![作者制作图：岩石表面朝向影响苔藓分布](imgs/anime-meadow/moss.jpg)

## 搬进浏览器，第一眼看见的只有天

原版是 **Clay Engine 0.5.11** 项目，作者给的命令是 `clay run`。源码从 Three.js 导入相机、几何体、材质和后处理，从 Clay 取得场景、渲染器、输入、资源和建模工具。两边的分工在实际移植时特别清楚。

这次在 Mac 上下载原生引擎遇到登录要求，**实际运行的是另做的 Three.js r180 / WebGL 浏览器适配版**。它直接使用原项目的场景逻辑、着色器和资源，按同一份布局重建灰盒，文字和倒角会有差异。调试中有两个特别容易被“运行成功”掩盖的问题：

- **能转头，却看不到地。** 原版把深度 0 当成远处。浏览器默认的深度方向相反，画天空的平面盖住了地形。修正天空深度和雾效读取深度的方式后，草地才露出来。
- **路中央多了一块巨石。** 浏览器里每块岩石的实例变换要单独乘进去。漏了这一步，许多石头和接触阴影就叠在同一处。树木的阴影也得跟着树干和叶簇一起生长。

![本地浏览器实测：拖动视角并向前走，右侧岩石和远处瀑布进入画面](imgs/anime-meadow/walk.png)

最后用 Chrome 在 1200×675 和 390×844 两种视口检查了画面，拖动转向、按 W 前进、切换静音状态，再按空格回到灰盒。竖屏是桌面浏览器模拟，不是真机测速。作者在 Radeon RX 9060 XT 上报告的 1080p 约 9 毫秒一帧，也不能当作这次浏览器版的成绩。

做动画分镜时，我最想借用的是那张无形的时间表。假设导演想把光点挪到树下，改落点就能让地砖、草和树重新排好出场次序。真正省下来的，是改一个镜头时不用再手工对齐几十处细节。

---

[原版运行说明](https://github.com/andrewtdiz/anime-meadow/blob/2b8ebe1bd25abede1ca88bc25ca9e80ad8ca8ce7/README.md) · [Clay 安装文档](https://docs.clayengine.com/basics/getting-started.html) · [本次源码版本](https://github.com/andrewtdiz/anime-meadow/tree/2b8ebe1bd25abede1ca88bc25ca9e80ad8ca8ce7)

制作图来自 Andrew DiZenzo 的 `docs/`，其余三张为本地适配版截图。[项目 MIT 许可](imgs/anime-meadow/LICENSE)。
