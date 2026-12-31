---
source: https://ns749.com/games/138818/
date: 2026-12-16
updated: 2026-12-31
official: https://www.nintendo.com/tw/topics/article/6AhAv55ZhTHRx80FlQALhoRo
profile: https://github.com/arthur-moebios/Ounce2NX/blob/71f2d1fd779492eb58210ec8b41b7468bac84a16/games/oot-test/profile.ini#L1-L7
test_log: https://github.com/arthur-moebios/Ounce2NX/blob/f334a89105d87243f64358b34c04962f90ca21b9/games/oot-test/PROGRESS.md?plain=1#L2363-L2392
follow_up: https://github.com/sthifen/Oot-GonDog/releases/tag/prueba130
---

# 为了让初代 Switch 跑《时之笛》重制版，他们删掉树叶，结果天空漏了进来

[English](2026-12-16-ocarina-of-time-switch-backport-en.md) · [NS749 原条目](https://ns749.com/games/138818/)更新于 2026 年 12 月 16 日 · 12 月 31 日补查后续版本

林克站在森林深处的石台前。为了让初代 Switch 跑得快一点，开发者关掉了一批植物。帧时间降下来了，草地却开始发白，树林里还多了几道比林克高好几倍的亮斑。

他们花了四个测试版本才弄明白：**地上的白光和树间的白光，根本不是同一个问题。**

| EVT184：地面和树间都在发亮 | EVT187：树叶回来了，大块白斑消失 |
|---|---|
| ![石台旁有成片白点，树干之间有巨大的白色轮廓](imgs/ocarina-of-time-switch-backport/evt184.jpg) | ![林克面对石阶，林地重新变暗，树间散落细小光点](imgs/ocarina-of-time-switch-backport/evt187.jpg) |

*图源：[Ounce2NX 的实机测试日志](https://github.com/arthur-moebios/Ounce2NX/blob/f334a89105d87243f64358b34c04962f90ca21b9/games/oot-test/PROGRESS.md?plain=1#L2280-L2362)。同一片森林，不同机位。*

这组图比一张成功进入游戏的截图更能回答一个问题：任天堂给 Switch 2 做的《塞尔达传说：时之笛》，交给初代 Switch，究竟要拿什么去换流畅度？

## 菜单上多了一个词

[任天堂在 2026 年 11 月 5 日发售的重制版](https://www.nintendo.com/tw/topics/article/6AhAv55ZhTHRx80FlQALhoRo)面向 Switch 2。初代 Switch 上通过会员服务能玩的[另一版《时之笛》](https://www.nintendo.com/jp/games/feature/nintendo-classics/n-3038_j/index.html)是 1998 年的 Nintendo 64 原作。NS749 这条记录说的是第三件事：有人尝试把新版搬回旧主机。

页面标着 `0.1.139`、`22.81G`，运行状态后面还跟着“有待优化”。我顺着主菜单截图去找，最有用的线索是标题末尾那个括号。

![NS749 的主菜单截图，选中的游戏名为 Zelda Ocarina of Time (Teste)](imgs/ocarina-of-time-switch-backport/home.webp)

在 arthur-moebios 的 Ounce2NX 分支里，[12 月 15 日的一次提交](https://github.com/arthur-moebios/Ounce2NX/commit/71f2d1fd779492eb58210ec8b41b7468bac84a16)留下了两行[游戏配置](https://github.com/arthur-moebios/Ounce2NX/blob/71f2d1fd779492eb58210ec8b41b7468bac84a16/games/oot-test/profile.ini#L1-L7)：

```ini
name = Zelda Ocarina of Time (Teste)
display_version = 0.1.139-evt189
```

标题连括号都对得上，版本号也对上了前半截。这让 **EVT189** 成为追查这批画面的好起点。网页没有提供可供比对的构建哈希，不能据此认定它分发的文件与这次提交完全一致。下文帧时间来自项目作者的实机日志，我没有在自己的主机上复测。

| NS749 展示的林间移动 | 同一页面的中文对白 |
|---|---|
| ![林克在林间小路上跑动，下方有移动和视角提示](imgs/ocarina-of-time-switch-backport/forest.webp) | ![林克走近路边角色，头顶出现中文对白](imgs/ocarina-of-time-switch-backport/dialogue.webp) |

*这两张图能看清界面和场景。它们没记录你推住摇杆时，下一帧要等多久。*

## 游戏代码能跑，树叶却得换个画法

按[上游 Ounce2NX 的说明](https://github.com/traumzip/Ounce2NX)，游戏的 CPU 代码直接在初代主机上运行。兼容层补齐缺失的功能，还得把着色器转换成旧 GPU 能执行的程序。这里说的“原生”指代码在哪儿执行，跟能否原样画出整个世界是两回事。

举个例子。画一丛草，GPU 先要知道有多少片叶子、顶点在哪儿、哪些三角形值得画，之后才轮到给屏幕上的像素着色。新版大量使用网格着色器（Mesh Shader）处理几何。初代 Switch 的 Maxwell GPU 没有对应的硬件管线，项目用[通用计算来模拟这一步](https://github.com/arthur-moebios/Ounce2NX/blob/f334a89105d87243f64358b34c04962f90ca21b9/README.md?plain=1#L39-L50)。

所以，把画面从高清降到几百行，给像素上色的工作会少很多，**一阵风吹过来，要处理的草叶却未必少一片。** 开发者接下来试了最直接的办法：把草和灌木从绘制列表里拿掉。

## 同样是白斑，一处该删，一处得补

很多游戏画一帧要经过好几遍。先记下每个位置离镜头最近的表面有多远，这叫深度；之后再填颜色、计算光照。假如一个位置在深度记录里有植物，到了上色时植物却没了，后面的光照计算就会拿到一份互相矛盾的场景。

这正是 **EVT184** 遇到的第一类白斑。开发者继续关掉对应的植物深度和阴影绘制，到了 **EVT185**，地面上大半发光的草消失了。远处那些大块白色轮廓却一直在。

| EVT185：地面清了，树间仍亮 | EVT186：再关一项深度绘制，白斑还在 |
|---|---|
| ![石台周围地面变暗，林冠仍有大片白色空隙](imgs/ocarina-of-time-switch-backport/evt185.jpg) | ![从通道看过去，白色区域仍沿着树干延伸](imgs/ocarina-of-time-switch-backport/evt186.jpg) |

开发者把每一遍渲染的中间画面排在一起看，终于认出了白斑里的颜色渐变：**那是天空。** 原本挡住天空的大叶片让他们一起删了。在幽暗的林地里，露出来的一小片天看上去就像发光的破洞。

到 **EVT187**，他们恢复外围叶片，继续省掉草和灌木。大块白斑消失，墙上缺藤蔓的位置还留着细小的点线。[同一片林地的两次记录](https://github.com/arthur-moebios/Ounce2NX/blob/f334a89105d87243f64358b34c04962f90ca21b9/games/oot-test/PROGRESS.md?plain=1#L2280-L2362)里，EVT185 每帧约 **36 毫秒**，EVT187 约 **47 毫秒**。两次测试相差 11 毫秒，不能全部精确归给某一棵树，但足以说明把画面修回来有多贵。

我最喜欢这个细节。做美术预算时，草和树叶都可以归到“植被”。可到了这个镜头里，草只负责让地面丰富一点，树叶却是整片森林的屋顶。

## 省下 7 毫秒，又碰上一场雨

回到网页版本号指向的 EVT189。掌机用电池供电，GPU 频率为 614 MHz。开发者把每个像素参与计算的灯光限制到最多四盏，把环境贴图从每四帧更新一个面改成每十二帧，还把体积雾的计算网格削到原本的四分之一。代价是镜头转过去，反射和环境光可能要约 3.5 秒才跟上。

[相邻两版的测试记录](https://github.com/arthur-moebios/Ounce2NX/blob/f334a89105d87243f64358b34c04962f90ca21b9/games/oot-test/PROGRESS.md?plain=1#L2363-L2392)只统计帧间隔超过 25 毫秒的慢速区间。以下是两版在这些区间内的数据，单位为毫秒：

| 测量项 | EVT188 | EVT189 |
|---|---:|---:|
| 相邻两帧送往显示的间隔 | 45.6 | 38.6 |
| 顶点着色 | 14.0 | 11.7 |
| 模拟网格着色 | 10.4 | 9.4 |
| 颜色绘制 | 17.0 | 16.0 |

第一行缩短了 **7 毫秒，约 15.4%**。后三行是分项观察，不能再加到第一行上。稳定 30 帧要求每帧约 **33.3 毫秒**，而 EVT189 最慢的一段仍要 **84 毫秒**。拿 38.6 的倒数当整部游戏的平均帧率，会漏掉最影响手感的停顿。

[下一次测试 EVT190](https://github.com/arthur-moebios/Ounce2NX/blob/f334a89105d87243f64358b34c04962f90ca21b9/games/oot-test/PROGRESS.md?plain=1#L2393-L2434)跑到了下雨的卡卡利科村。日志里有一次绘制雨滴的任务，涉及约 **16.6 万个顶点**，单这一项就花了 **18 至 20 毫秒**，占掉 30 帧预算的一半以上。当地整个画面要 100 至 105 毫秒。测试地点和纹理设置都变了，不能拿它证明新版本倒退；它告诉我们，上一轮省下来的灯光开销，碰不到这场雨最贵的部分。

## 同一座桥，从哪里来很重要

海利亚湖的桥上还发生过另一件怪事。测试者从时之神殿经过城镇，一路走到桥边，帧率只剩个位数。直接读档站在同一座桥上，却有约 **19 帧/秒**。

[项目的内存记录](https://github.com/arthur-moebios/Ounce2NX/blob/f334a89105d87243f64358b34c04962f90ca21b9/README.md?plain=1#L88-L92)显示，一路走来，用来放纹理的内存池从 **370 MiB 涨到 750 MiB**，到桥边已没有空余。直接读档则还剩约 **130 MiB**。开发者试过把池子卡在 640 MiB，结果游戏只好不停地赶走旧纹理，再把它们读回来。

这也解释了为什么我不会用一段桥边原地转镜头的视频判断移植质量。画面看起来一样，机器里还留着多少上一座城的数据，玩家可看不见。

## 后来真的跑到 30 帧了吗？

12 月 28 日，另一个沿着这条路线开发的项目 Oot-GonDog 发布了 [Prueba 130](https://github.com/sthifen/Oot-GonDog/releases/tag/prueba130)。它的编号和 EVT189 属于不同系列。[作者报告的表现](https://github.com/sthifen/Oot-GonDog/blob/b7d66d780f1d50daf467c310b86f8cd9948467f6/README.md?plain=1#L20-L56)如下：

| 模式 | 内部渲染尺寸 | 作者报告的帧率 |
|---|---:|---:|
| 掌机，性能档 | 546 × 307 起 | 27 至 28 |
| 底座，电视档 | 640 × 360 起 | 普通区域 27 至 30 |
| 底座，极限档 | 1024 × 576 | 16 至 19 |

这里有三个前提：程序会自动调高运行频率；测试使用了压缩纹理；作者手里的测试着色器比公开工具生成的版本更新。换区仍会掉帧。[技术记录](https://github.com/sthifen/Oot-GonDog/blob/b7d66d780f1d50daf467c310b86f8cd9948467f6/README.md?plain=1#L106-L125)还说明，从第 100 版起他们就关闭了插帧，把 GPU 时间留给游戏本身。这张表既不能给 NS749 那份旧条目标上“稳定 30 帧”，也不保证今天自己构建就能复现。

我会用三段连续画面来判断下一版：**进森林看树叶能不能遮住天，在雨里打一场，再从城镇一路骑到湖边，中间不读档。** 第一段考验画面有没有画对，第二段看最忙的一帧要多久，第三段看跑过半张地图以后，主机还记得多少早该放下的东西。
