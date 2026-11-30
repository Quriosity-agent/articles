# 半杯水要几个着色器？GLSL Studies 仓库使用指南

[English](2026-12-01-glsl-studies-repo-guide-en.md) · [项目目录（固定版本）](https://github.com/gokayfem/glsl-studies/blob/eedc89ba80088e3037cd4b8c739bc658a9e850db/README.md) · 2026 年 12 月 1 日

看下面这半杯水：桌上的直线到了杯壁处就错开了，水面以下的偏移又跟上面不一样。可是杯子旁边没有一块特别亮的聚光。这不是渲染中途少算了一帧。画「透过杯子看桌面」和算「灯光穿过杯子后落在桌面哪里」，在这个项目里本来就是两道不同的工序。我们只打开了第一道。

![本地渲染的半杯水：横穿杯壁的桌面线条发生偏折，右后方可见阴影](imgs/glsl-studies-guide/tumbler.png)

*本机 Chrome / WebGL 2，512 × 320。使用上游杯子场景和相机程序，关闭桌面焦散贴图；不是作者画廊的预览图。*

Gökay Aydoğan 的 [GLSL Studies](https://github.com/gokayfem/glsl-studies/blob/eedc89ba80088e3037cd4b8c739bc658a9e850db/README.md) 在提交 `eedc89b` 列出 454 项程序化图形研究。逛它可以按题材找水、地形、织物；要把它接进自己的项目，更有效的问题是：**我拿到的文件最后交给我什么，是像素颜色、可复用的数据，还是必须由几道程序一起算出来的场景？**

## 三个入口，三种接法

| 想得到什么 | 从哪里读 | 宿主程序要做什么 |
|---|---|---|
| 一段能播放的特效 | [蓄力与释放](https://github.com/gokayfem/glsl-studies/blob/eedc89ba80088e3037cd4b8c739bc658a9e850db/vfx_animated/lib/01_charge_and_release_energy_nova.glsl) | 用覆盖屏幕的三角形运行片元程序，传入实际像素尺寸；持续更新秒数才能看到动作。 |
| 自己地形上的梯田 | [梯田函数](https://github.com/gokayfem/glsl-studies/blob/eedc89ba80088e3037cd4b8c739bc658a9e850db/sculpt/lib/01_terrace.glsl) | 按目录说明拼入公共函数，自己提供入口，决定怎样使用地面高度、水面高度和田埂遮罩。 |
| 桌面上的折射与聚光 | [玻璃与液体界面](https://github.com/gokayfem/glsl-studies/blob/eedc89ba80088e3037cd4b8c739bc658a9e850db/interfaces/README.md) | 先组装相机程序；需要桌面亮纹时，再计算接收光照的贴图，交给相机采样。 |

第一种最适合做会动的镜头草图。蓄力特效不是靠三张图切换：它把三秒折成一个周期，前段向内收紧，约在 1.2 秒处释放，随后冲击波向外扩散。只看默认时间的一帧，很容易错过作者想表现的动作。第二种恰恰相反：梯田模块不替你决定地貌该是什么颜色。拿地面高度做灰度图能检查台阶；要让低处积水，则应该比较地面和水面的高度，而不是把所有水平面统一涂蓝。

## 半杯水：先画折射，再算焦散

[杯子文件](https://github.com/gokayfem/glsl-studies/blob/eedc89ba80088e3037cd4b8c739bc658a9e850db/interfaces/lib/01_half_filled_tumbler.glsl)描述的是场景，不是完整入口。照着[接入说明](https://github.com/gokayfem/glsl-studies/blob/eedc89ba80088e3037cd4b8c739bc658a9e850db/interfaces/README.md#camera-pass)，依次组合公共几何、杯子、边界上的光线传播和相机片元入口。先设 `uHasReceiver=false`，就能得到上图。桌面的网格在这里是一把尺：直线到了水线两侧偏移多少，比盯着一块无纹理的灰桌面更容易判断。

如果镜头的主角是杯旁的亮纹，就要额外付出一次计算。项目从灯的方向发出 384 × 384 个光包，把穿过杯子后抵达桌面的能量累加到一张 256 × 256 的浮点贴图上。落点越集中，那里越亮，这片集中的光就是焦散。转动灯光后要重算这张图；否则杯壁上的明暗已经变了，桌上的亮纹却还停在旧位置。本文没有运行这道光照计算，也没有据此推断实时帧率。

## 不凭「看起来像」验收

这个仓库值得借鉴的一点，是[杯子自带一份数值检查](https://github.com/gokayfem/glsl-studies/blob/eedc89ba80088e3037cd4b8c739bc658a9e850db/interfaces/checks/tumbler.glsl)。把相机入口换成检查入口，输出就不再是杯子，而是 64 × 32 个测试像素。RGBA 四个通道各回答一个问题：正入射反射率对不对；是否在临界角发生全反射；光线穿过空气、玻璃和水的顺序对不对；交点是否落在预期高度。

我在本机 Chrome 读回这块像素缓冲，**2,048 个采样点的四个通道全部通过**。这比一张漂亮预览更能帮助排查移植错误，但不等于所有角度的光照都精确，更不是对 454 项逐一验收。拿这个库做项目，最好先确定要复用的是哪一层，再找能单独验证那一层的图或测试。关于如何通过只改一个条件来验证材质，可接着看[针织物脱针实验](2026-12-01-glsl-studies.md)。

*着色器与场景：Gökay Aydoğan。复用请保留[项目许可](https://github.com/gokayfem/glsl-studies/blob/eedc89ba80088e3037cd4b8c739bc658a9e850db/LICENSE)，并查看[第三方署名](https://github.com/gokayfem/glsl-studies/blob/eedc89ba80088e3037cd4b8c739bc658a9e850db/THIRD_PARTY_NOTICES.md)。*
