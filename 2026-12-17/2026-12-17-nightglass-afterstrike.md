# Nightglass Afterstrike 实测：第 42 帧里的两个事件，为什么差了 21 毫秒？

[English](2026-12-17-nightglass-afterstrike-en.md) · 2026 年 12 月 17 日 · 源码实测

我在一张游戏技能时间表里看到了两个“第 42 帧”。一个标记湖面上的第一根水柱，另一个标记铜钟的第二次共振。看旁边的秒数才发现，水柱的标记早了半帧。

这个细节比演示里那口悬在湖上的铜钟更吸引我。假如游戏在这儿卡了一下，下一次更新时，它还知道水先动、钟后响吗？

![Afterbell 暂停在 2.917 秒，铜钟在右上方，七根水柱横穿湖面](imgs/nightglass-afterstrike/bell-front.jpg)

*本地构建的离线查看器，暂停在 2.917 秒。界面显示到小数点后两位。*

[Nightglass Afterstrike 仓库](https://github.com/donghaozhang/nightglass-afterstrike)是 [Kevin Ngo 原项目](https://github.com/kevintngo/nightglass-afterstrike)的分支副本。核对时，两边的 `main` 都指向 [`f79f987`](https://github.com/donghaozhang/nightglass-afterstrike/commit/f79f9874764a84ff2ccf8a0191d762327a26aa7e)。这套用 Three.js 和 WebGL 2 制作的特效包里有 11 个不绑定角色的招式。你有自己的地图、角色和战斗系统，就能单独拿走一招。

## 时间停住了，摄影机还能走

我在查看器里选了第五招 Afterbell，暂停，再用鼠标拖动视角。上一张图里，铜钟在右上角，水柱从左下方一路延伸过去。换个方向，钟到了左上方，靠近镜头的那几根水柱移到了右边。看一下钟在水里的倒影。

![时间不变，拖动视角后铜钟移到左上方，倒影与水柱的透视一起变化](imgs/nightglass-afterstrike/bell-side.jpg)

然后我点了 **Isolate**。远处的岩石和大片水面消失了，钟、水柱和向外扩散的光圈还在。时间轴一直停在同一个位置。

![同一机位隐藏环境后，铜钟、水柱和波纹仍然可见](imgs/nightglass-afterstrike/bell-isolated.jpg)

这三张图也回答了一个很实际的问题：要做这样的特效，得准备多少张图片？

我数了这个版本的 `source/`：**5 张 JPEG、101 个 GLSL 文件、54 个 JavaScript 模块**。[构建脚本](https://github.com/donghaozhang/nightglass-afterstrike/blob/f79f9874764a84ff2ccf8a0191d762327a26aa7e/tools/build.mjs#L22-L28)把那 5 张静帧用在下方的选招按钮上。仓库另有 11 个演示动图，放在文档目录里。运行时，钟和水柱有自己的几何形状，水面、粒子和光效由代码驱动。这 101 个着色器文件分布在两套招式和场景里，不能据此推算一帧要渲染多少遍。

想先看动作，可以打开原作者的静音动图：[Afterbell](imgs/nightglass-afterstrike/afterbell.webp) · [Split Second](imgs/nightglass-afterstrike/split-second.webp)。含闪光和镜头运动。

## 第 42 帧，到底先发生了什么？

Afterbell 长 6.75 秒，有两次共振、七次喷水、一次坠击和一次横切。构建后，`dist/contacts-iii.json` 里有 11 条对应记录。我摘了其中四条：

| 事件 | 秒数（保留六位小数） | 按 24 帧/秒换算 | 导出帧号 |
| --- | ---: | ---: | ---: |
| 第一次共振 | 0.541667 | 13 | 13 |
| 第一根水柱 | 1.729167 | 41.5 | 42 |
| 第二次共振 | 1.750000 | 42 | 42 |
| 铜钟坠击 | 4.083333 | 98 | 98 |

[导出器](https://github.com/donghaozhang/nightglass-afterstrike/blob/f79f9874764a84ff2ccf8a0191d762327a26aa7e/tools/export-markers.mjs)保留了秒数，又把帧号四舍五入。两条记录相差 1/48 秒，约 20.8 毫秒。剪辑师按帧找位置很方便；游戏程序如果拿帧号当唯一键，其中一条就可能覆盖另一条。

注意，这是两条事件标记的间隔。[水柱动画](https://github.com/donghaozhang/nightglass-afterstrike/blob/f79f9874764a84ff2ccf8a0191d762327a26aa7e/source/iii/fx/afterbell.mjs#L142-L159)在标记前 0.82 帧就开始抬升。光凭这张表，没法断定观众第一次看见水花和听见钟声也正好相差 20.8 毫秒。

我用构建出的模块做了个小实验。正常推进到 1.70 秒，清空之前的回调记录，接着模拟一次耗时 60 毫秒的更新。

| 操作 | 实际收到的事件 |
| --- | --- |
| 从 1.70 秒推进到 1.76 秒 | 先收到 `geyser`，再收到 `resonance` |
| 再推进到 1.77 秒 | 没有重复触发 |
| 退回 1.70 秒，用 `seek` 直接跳到 1.76 秒 | 两个都不触发 |

[播放器的两段循环](https://github.com/donghaozhang/nightglass-afterstrike/blob/f79f9874764a84ff2ccf8a0191d762327a26aa7e/source/iii/fx/player.mjs#L104-L132)解释了差别。正常播放时，游标逐条派发刚刚跨过的事件；拖时间轴时，游标直接移到新位置之后。前者让游戏在长帧后补齐通知，后者让人反复检查特效而不反复打伤同一个目标。

这次实测验证的是回调顺序。两个回调都在同一次更新里执行，屏幕不会凭空补出中间那半帧。要是敌人在这段时间内跑出了冲击范围，游戏仍得决定按哪个时刻的位置判断命中。

## 水波和钟声分别怎么算？

[水面着色器](https://github.com/donghaozhang/nightglass-afterstrike/blob/f79f9874764a84ff2ccf8a0191d762327a26aa7e/source/iii/fx/glsl/pond.glsl)里有个很好懂的计算。对湖面上任意一点，先求它离落点有多远，再减去波已经走过的距离：

```text
离波前的有符号距离 = 到落点的距离 - 波速 × 已过时间
```

结果接近零，说明波峰所在的那一圈刚好扫到这里。程序再用余弦做起伏，让振幅随时间衰减。第一次共振的波速是每秒 6.22 个场景单位，第二次是 4.73。两圈波从不同位置出发，湖面上还叠加了水柱升起和回落时各自激起的小波纹。

[钟声合成器](https://github.com/donghaozhang/nightglass-afterstrike/blob/f79f9874764a84ff2ccf8a0191d762327a26aa7e/source/iii/fx/synth.mjs#L356-L450)用了另一种叠加。头两次敲击分别以 171 Hz 和 153 Hz 为基准。每次先按 16 个频率比例铺开一组分音，再给每个分音配上一对略微错开的频率，分到不同声像位置。高频衰减得快，低频拖得长。构建时可以直接导出 48 kHz 的立体声 WAV。

我喜欢这种分工。改波速，不必重画七根水柱；改钟的音色，不必重做水面。但如果把第二次敲钟提前半秒，就得一起核对[动作与接触点](https://github.com/donghaozhang/nightglass-afterstrike/blob/f79f9874764a84ff2ccf8a0191d762327a26aa7e/source/iii/fx/afterbell.mjs)、[声音节拍](https://github.com/donghaozhang/nightglass-afterstrike/blob/f79f9874764a84ff2ccf8a0191d762327a26aa7e/source/iii/fx/catalog.mjs)和着色器里的起波时刻。它们分散在几个文件里，改一个数字不会自动改完另外几处。

## 接进游戏，哪部分还得自己做？

两组招式共有 90 个接触标记。早期六招共用庭院，提供 21 个；后五招换了五处场景，提供 69 个。两个接口的坐标还不一样：[II 的 onStrike](https://github.com/donghaozhang/nightglass-afterstrike/blob/f79f9874764a84ff2ccf8a0191d762327a26aa7e/docs/Integration.md) 给父节点空间坐标，[III 的 onHit](https://github.com/donghaozhang/nightglass-afterstrike/blob/f79f9874764a84ff2ccf8a0191d762327a26aa7e/docs/Afterstrike-III.md) 给世界坐标。直接读导出的 JSON，拿到的又是招式局部坐标。

假设只想让铜钟落水的一刻造成伤害，就只处理 `plunge`。如果还想让第一圈波把人推开，游戏得跟踪不断扩大的圆环，决定谁被扫到、同一目标能不能吃第二次。**90 个标记是 90 次可以作决定的机会。伤害、碰撞与结算规则都留给了游戏。**

还有一个容易高估的地方。[接入说明](https://github.com/donghaozhang/nightglass-afterstrike/blob/f79f9874764a84ff2ccf8a0191d762327a26aa7e/docs/Afterstrike-III.md#one-effect)明确区分了查看器和可移植模块。演示里桥面能随刀光翻起，导入招式不会自动切开你地图里的桥。倒影、镜头运动和泛光也需要宿主场景配合。想评估接入后的效果，我建议先看上面第三张图，再看第一张。

我在 Node.js 22.22.3 下跑完了 `npm test`，两套招式的构建、事件、几何与音频检查都通过了。另用浏览器打开离线版，完成了上面的暂停、绕拍和隐藏环境测试。没有测多人同步或移动端帧率。

复现时在仓库根目录运行 `npm ci` 和 `npm run build`，打开 `dist/index.html`。选 III，按 `5` 播放，空格暂停，拖动鼠标换机位，按 `I` 隐藏环境。

最后再回到那半帧。画面可以停在第 42 帧，游戏却需要知道这段时间里先后发生了什么。下次挑一套可复用的游戏特效，我会先找它有没有把这张时间表一起交出来。

*截图来自本地构建，动图来自项目文档。项目作者 Kevin Ngo，附[原始 MIT 许可](imgs/nightglass-afterstrike/LICENSE)。*
