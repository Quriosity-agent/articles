# 一座太空地牢，一辆菲亚特：拆开 Fable 5.2 目录里的两款单文件游戏

[English](2026-11-29-fable-single-file-games-en.md) · [案例目录](https://github.com/fengyiqicoder/awesome-fable-5.2/blob/296bb55d28551a64952415c08779cdfd7cc5e899/README.md) · 2026 年 11 月 29 日

一款太空地牢，交付的是一份 164,805 字节的 HTML；一款车顶绑着梯子的菲亚特赛车游戏，交付的也是一份 HTML，617,548 字节。容易想错的是这个“一份”：它描述的是玩家收到的文件，不是作者写代码的方式。翻开两个项目，一个最值得看的地方是门后面的房间从哪来，另一个则是车轮碾上路肩时，你听见的声音从哪来。

![左：俯视角下的地牢房间；右：从菲亚特引擎盖望向弯道](imgs/fable-single-file-games/previews.jpg)

*两幅画面分别截自目录收录的[地牢预览](https://github.com/fengyiqicoder/awesome-fable-5.2/blob/296bb55d28551a64952415c08779cdfd7cc5e899/assets/gifs/413.gif)和[赛车预览](https://github.com/fengyiqicoder/awesome-fable-5.2/blob/296bb55d28551a64952415c08779cdfd7cc5e899/assets/gifs/329.gif)，不是本次试玩截图。*

## 地牢里没存着每一层的地图

Kevin T. Ngo 的 [Voidlight Depths（试玩）](https://kevintngo.github.io/voidlight/) 把地牢分成一层层甲板。[布局生成器](https://github.com/kevintngo/voidlight/blob/f35432f8ae556da5a03ce948033d969b670d76e5/src/06_deckgen.js)接收三个输入：随机种子、层数、是否为首领层。它先在格子上安排房间、走廊和门。布局没生成成功，就换一个种子重试；常规方法试满 60 次，还能用简化规则再试 20 次。也就是说，交付文件里装的是造楼层的规则，不必为每种走法各存一张地图。

因此，真要改游戏，应该先问改的是哪一层。想让走廊更曲折，从布局生成器下手；想换墙面纹理，先看[纹理模块](https://github.com/kevintngo/voidlight/blob/f35432f8ae556da5a03ce948033d969b670d76e5/src/02_tex.js)。作者的[构建脚本](https://github.com/kevintngo/voidlight/blob/f35432f8ae556da5a03ce948033d969b670d76e5/build.sh)最后才将这些模块按顺序合并：开发版保留可读代码，发布版再压缩、打包成 [index.html](https://github.com/kevintngo/voidlight/blob/f35432f8ae556da5a03ce948033d969b670d76e5/index.html)。两个版本的差异，是为了让开发者容易改、玩家容易拿。

## 赛车的声音跟着轮胎走

ViktorKav 的 [Uno com Escada（试玩）](https://viktorkav.com.br/apoio/uno-com-escada/fable/) 可以从声音入手。车轮擦过赛道边缘的红白路肩，开发者没必要录一段“过这个弯”的音频。[声音模块](https://github.com/viktorkav/uno-com-escada/blob/48043ff29f7ba038083f327dc41d2c94cf64b0ef/fable/source/js/50_som.js)直接读取模拟状态：发动机转速、油门、挡位、左右轮胎啸叫程度，以及轮子压到草地、碎石或路肩的程度。发动机声、胎噪和路面声各有一层。即便在同一处弯道，松油和加油传给合成器的也不是同一组数。

画面也有类似分工。车身、植被和赛道各有 JavaScript 模块，车漆、玻璃、阴影另有给 GPU 执行的着色程序。[打包脚本](https://github.com/viktorkav/uno-com-escada/blob/48043ff29f7ba038083f327dc41d2c94cf64b0ef/fable/source/build.mjs)把这些程序的文本嵌入网页，再拼进游戏逻辑，才得到那份 [617,548 字节的 HTML](https://github.com/viktorkav/uno-com-escada/blob/48043ff29f7ba038083f327dc41d2c94cf64b0ef/fable/index.html)。仓库还放着其他版本，这里核查的是 **fable** 目录；下载体积也不等于显卡每帧的工作量。

## 这个目录能用来判断什么？

[11 月 16 日的核查](../2026-11-16/2026-11-16-awesome-fable-52-works-audit.md)统计了 298 条案例；到 [11 月 28 日的数据快照](https://github.com/fengyiqicoder/awesome-fable-5.2/blob/296bb55d28551a64952415c08779cdfd7cc5e899/data/works.json)，共有 **415 条**：123 款游戏、56 个 3D 场景、60 个网页与工具、19 个标注附源码的动画或短片，另有 157 条仅视频。前四类共 258 条，有作品或源码入口，并非 258 款都可以启动的游戏。

挑案例时，我更愿意先找一个能沿源码追到底的问题：这一扇门怎么生成？这一下胎噪由什么触发？这两份源码都给出了答案，也给出了修改入口。至于模型独立完成了多少、作者调过几轮、换一条提示词能否复现，成品 HTML 的字节数回答不了。
