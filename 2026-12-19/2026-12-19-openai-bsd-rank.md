---
source: https://x.com/sama/status/2134459705598894566
canonical: https://www.alphaxiv.org/abs/2612.birch-and-swinnerton-dyer-rank-conjecture
date: 2026-12-19
---

# OpenAI 的 896 页 BSD 预印本：为什么「弱猜想」就是千禧年问题？

[English](2026-12-19-openai-bsd-rank-en.md) · 2026 年 12 月 19 日论文版 · 数学与 AI

假设你在一条曲线上找到了两个彼此独立的有理点。接下来又搜了一个月，没找到第三个。你能停下来，宣布这条曲线的秩就是 2 吗？

不能。也许第三个点的坐标只是分子、分母都大得出奇。OpenAI 这份 [896 页的预印本](https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/preprints/On-the-Birch-and-Swinnerton-Dyer-Conjecture-for-elliptic-curves-over-Q-December-19-2026/paper.pdf)如果成立，最容易体会的一个后果，就是你有了另一种办法判断什么时候可以停。

12 月 20 日（UTC），[Sam Altman 在 X 上](https://x.com/sama/status/2134459705598894566)贴出了前一天的论文，只写了题目。论文声称证明：**对有理数域上的每一条椭圆曲线，代数秩都等于解析秩。** 这个结论在代码里叫 `weakBSD`。名字里有个「弱」字，但对照 [Andrew Wiles 为克雷数学研究所写的正式题面](https://www.claymath.org/wp-content/uploads/2022/05/birchswin.pdf)第 2 页，作者声称证明的，正是这道千禧年难题。

## 同一个整数，两种数法

拿一条没有奇点的曲线 $y^2=x^3+ax+b$，只看横纵坐标都能写成分数的点。这些点可以按一套几何规则做加法。把反复相加最终会回到单位元的有限部分放在一边，剩下的结构就像整数格子。

一条数轴有无穷多个整数位置，一个平面也有无穷多个整数格点。只问「有多少点」，分不出两者；问「至少要几个独立方向，才能靠整数步走遍它们」，答案分别是 1 和 2。这个方向数就是**代数秩**。

第二种数法从素数开始。对每个好素数 $p$，把方程放到模 $p$ 的世界里，数一数解有多少。把各个素数的信息按规则编码成一个函数 $L(E,s)$，再把它延拓到 $s=1$ 附近。写成：

$$
L(E,s)=c_0+c_1(s-1)+c_2(s-1)^2+\cdots
$$

从左往右，首个非零系数的下标就是**解析秩**。如果 $c_0=c_1=0$，而 $c_2$ 不为零，解析秩就是 2。Birch 和 Swinnerton-Dyer 猜想说，这个 2 恰好等于刚才那个格子的维数。一个数来自全体有理点的加法结构，另一个来自各个素数下的计数。为什么它们总会相等？

## 论文怎样把两个方向接起来

论文第 2 页把等式拆成两条独立的论证。第一条从 $m$ 个独立有理点出发，推出前 $m$ 个系数必须消失。第二条反过来，从前 $m$ 个系数消失推出至少有 $m$ 个独立有理点。后一条尤其难想象：一个函数在某处有多平，怎么能保证曲线上存在一批点？

![两条曲线在两个交点上必须分别取相同的值](imgs/openai-bsd-rank/intersections.png)

*图源：[论文第 3 页，图 1](https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/preprints/On-the-Birch-and-Swinnerton-Dyer-Conjecture-for-elliptic-curves-over-Q-December-19-2026/paper.pdf#page=3)。图中两个交点对应两个相容条件。*

论文用这幅图介绍工具。想象你分别给蓝线和红线上的位置赋值。如果两份记录都来自同一张曲面，那么在两线相交的地方，记录必须一致。在图示的条件下，两个交点就少了两个可以自由选择的量。**几何上的交点数，变成了代数上损失的自由度。**

在有限域里，把一条对角线和 Frobenius 映射的图像相交，就能数出固定点。麻烦在于，各个素数对应的曲面不同，没法把这些交点直接画在同一张图里。第 1.3 节的思路是让不同素数给同一个空间里的对象施加同余条件，再比较这些条件一共削掉了多少自由度。反向论证还要把读出的独立方向落实为真正的有理点。图 1 解释了为什么要数条件；从这里走到有理点，才是需要专业审读的部分。

## 什么时候可以停止搜索？

回到开头。假定论文的等式成立，可以让两路计算同时跑：

| 找到了什么 | 可以确定什么 |
|---|---|
| 两个独立有理点 | 代数秩至少是 2 |
| 严格证实 $c_2$ 非零 | 解析秩至多是 2 |

上下界相遇，答案只能是 2。注意第二路根本没要求你先证明 $c_0$ 和 $c_1$ 等于零。数值计算可以用误差区间排除零，却很难靠一长串小数证明某个数**恰好**是零。论文在导论末尾引用 Stein 的思路，解释了这条停止规则。它保证理论上有办法停，不保证每条曲线都能很快算完。

这也解释了「弱」字。知道第一个非零项是二次项，跟知道 $c_2$ 的精确值是两件事。Wiles 把后者列为精细版本。[论文说明](https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/preprints/On-the-Birch-and-Swinnerton-Dyer-Conjecture-for-elliptic-curves-over-Q-December-19-2026/README.md)明确表示，有理数域上的一般首项系数公式仍未由此给出。说「强版本还没全部拿下」是对的；据此说「它只碰到了千禧年问题的一小块」就误读了题面。

## 看到 Lean 里的 sorry，先看文件路径

我在 [BSD.lean](https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/lean/ComparatorChallenges/BSD.lean#L53-L56) 的末尾确实看到了 `sorry`，也就是允许暂时跳过证明的占位符。关键在于这份文件放在 `ComparatorChallenges` 里，负责给出待证命题。

[比较配置](https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/lean/ComparatorChallenges/BSD.json)把题目和解答分开，指向另一份 [WeakBSD.lean](https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/lean/OAI/NumberTheory/BSD/WeakBSD.lean)。后者的末尾调用了项目中的主定理，再把结论转换成题目要求的形式。只截第一份文件，会误以为作者交了白卷；只看第二份文件的最后几行，也无法判定整套依赖都正确。

[正式化范围说明](https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/lean/docs/386.md)把有理数域上的秩等式列为覆盖项。本文核对了题面、配置和解答入口，没有独立重跑整套 Lean 检查，也未逐页验证纸面证明。[项目说明](https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/README.md)将工作归于未命名的内部模型，给的是一批结果的平均计算用量，不能据此推断这道题由某个公开型号在三小时内独立完成。

截至核对时，[克雷研究所仍将 BSD 标为未解决](https://www.claymath.org/millennium/birch-and-swinnerton-dyer-conjecture/)。按[评奖规则](https://www.claymath.org/millennium-problems/rules/)，合格渠道发表、发表后至少两年、全球数学界普遍认可，三项都要满足，研究所才考虑该解答。计时不能直接从一条帖子开始。

我最想看到的下一份材料，是独立团队拿同一个版本，公布它核对的命题、依赖和复跑结果。**这份预印本值得认真对待，因为它对准了正式题面，也交出了可供检查的证明材料。至于这道题能不能从未解名单上划掉，要看这些检查的结果。**
