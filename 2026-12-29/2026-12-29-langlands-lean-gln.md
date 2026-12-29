# 匿名朗兰兹证明的「4/8」：MIT 的数学家到底验证了什么？

[English](2026-12-29-langlands-lean-gln-en.md) · [Sahibzada Allahyar 的原帖](https://x.com/singularity_bly/status/2137879075347673222) · [匿名仓库](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/README.md) · [Andrew Sutherland 的核验记录](https://math.mit.edu/~drew/gln/)

一份署名 anonymous 的 GitHub 仓库，把数域上的朗兰兹互反律、拉马努金猜想和一大批 L 函数的零点问题写进了同一份文件。12 月 29 日，一条热帖说，MIT 数学家 Andrew Sutherland 已经验证了八项成果中的四项。

点开核验表，有个细节会改变整条新闻的意思：**表里只有一行题目，横着排了八项检查。** 其中一项是把题目导出成功。它当然重要，但不能算作证明了一道数学难题。

**结论先说：不能宣布整个朗兰兹纲领已经证明，也不能把 4/8 换算成它已完成一半。** 这份仓库最值得关注的主张，是数域上不同维数的 GLₙ 互反律及一系列相关结果。它们若按经典表述成立，意义在于同一种方法能反复用在许多不同的方程上。

![原帖配图：constantterm/gln 的匿名 README 与两端日期](imgs/langlands-lean-gln/post.jpg)

## 为什么这些名字放在一起，会让数学家兴奋？

先试一个纸笔就能核对的例子。看方程 **y² + y = x³ − x²**。只关心除以 5 的余数，x 和 y 各有 0 到 4 五种取值。把 25 种搭配试一遍，会得到四组解：(0, 0)、(0, 4)、(1, 0)、(1, 4)。按这条椭圆曲线的计数规则，再加上一个无穷远点，一共 5 个点。

现在换一本书，去看一种有高度对称性的函数，叫模形式。把它写成幂级数，开头是：

```text
q − 2q² − q³ + 2q⁴ + q⁵ + 2q⁶ − 2q⁷ + …
```

第 5 项的系数恰好是 1。刚才数的点也能给出这个数：**5 + 1 − 5 = 1**。换成素数 7，曲线上有 10 个点，**7 + 1 − 10 = −2**，正是 q⁷ 的系数。可以在数学数据库 LMFDB 里从[曲线 11.a3](https://www.lmfdb.org/EllipticCurve/Q/11/a/3)直接点到[模形式 11.2.a.a](https://www.lmfdb.org/ModularForm/GL2/Q/holomorphic/11/2/a/a/)。

两个例子只能展示规律。模性定理的力量在于，对这条曲线，除了坏素数 11，每个素数位置都这样对得上。一边在数方程的解，另一边在读函数的系数。掌握这层对应，就能把一边难以回答的问题交给另一边的工具。

这也是[怀尔斯证明费马大定理](https://abelprize.no/abel-prize-laureates/2016)的关键：假想的费马反例会导出一条不可能是模的半稳定椭圆曲线，怀尔斯却证明这类曲线一定是模的。这个例子早已成立，不依赖新仓库。

## 一条对应能省掉多少工作？

假如接下来想知道这条曲线在所有素数上的表现，总不能一直数下去。数学家把各个素数处的数据打包成一个叫 **L 函数**的对象。麻烦在于，最初定义它的无穷级数只在复平面的一部分区域收敛。想在区域外研究它，原来的求和公式就不够用了。

模性定理让人从另一边入手。曲线的 L 函数与对应模形式的 L 函数相同，而后者已有一套分析工具。于是我们知道怎样把曲线的 L 函数延伸到原级数不收敛的地方，还能得到联系不同位置函数值的对称关系。这就是[解析延拓和函数方程](https://math.mit.edu/classes/18.783/2025/LectureNotes24.pdf#page=14)。**找到一次对应，就能把另一边已经证明的一批性质带回来。** 但知道函数能延伸到哪里，和知道它在哪些点等于零，是两个问题。

[朗兰兹纲领](https://www.ias.edu/ideas/modern-mathematics-and-langlands-program)想让这种方法适用于远比一条曲线广泛的对象。算术一侧，伽罗瓦表示用矩阵记录方程的根怎样在保持代数关系的变换下互换；分析一侧，自守表示组织了模形式这类高度对称的函数。**互反律**问两侧哪些对象能配对、配对后哪些数据一致。**函子性**还要问，如果两个群之间存在合适的联系，能否把一个群上的自守表示转移到另一个群上，并预言转移后的数据？

这解释了为什么题目里的 GLₙ 值得关注。GLₙ 是所有可逆的 n 阶矩阵组成的群。上面的模性例子属于 GL₂ 的世界。若能对数域上任意维数的相应对象建立系统的对应，研究者就能用同一套原则处理整族问题，不必为每个维数重新猜一遍双方怎样配对。

## 把 4/8 还原成一张表

![Sutherland 在 MIT 个人主页公布的八项核验状态](imgs/langlands-lean-gln/checks.png)

*来源：[Sutherland 的核验表](https://math.mit.edu/~drew/gln/#checks)，页面标注更新时间为 2026 年 12 月 29 日 06:34 UTC。下文描述这份快照，后续进度以原页为准。*

| 状态 | 检查项 | 读法 |
|---|---|---|
| 4 项通过 | 题面导出、`con-leche --compare`、`nanoda`、`con-leche` | 题面成功导出；有工具比对了题面与答案，也有内核复查了证明声明 |
| 2 项运行中 | `comparator`、Lean paranoid | 当时还没给出结果 |
| 2 项无结论 | `con-ron` 的比对与单独复查 | 99.7 GB 的导出文件超出该检查器的表达式容量；工具停下了，没有判定证明错误 |

这里真正有分量的进展是，检查者把构建和复核放在两台隔离的机器上。第二台机器独立构建题面，接收第一台导出的证明数据，不接收原证明库的源代码。这样，复核者可以检查提交的推导，而不用原样运行作者的整套工程。四个通过项也不是四次独立的数学评审。

## 打开第 37,736 行

我们从提交 `9924a35` 下载了 [Challenge.lean](https://raw.githubusercontent.com/constantterm/gln/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean) 和 [comparator.json](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/comparator.json)。两个文件的 SHA-256 均与 Sutherland 公布的值一致。清单里有 **3,858 个不同的定理名**：29 个在 `Results` 名下，另外 3,829 个是辅助项，其中 3,337 个名称以 `_proof_数字` 结尾。把它们全算成新解出的猜想，会把 Lean 为定义生成的辅助证明也算进去。

再看最吸引眼球的名字 [`grandRiemann`，第 37,736 行](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L37736)。这一行用逻辑「且」连接前面的[标准与成对 L 函数相关陈述](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L37634-L37638)和[自守形式与 Sato–Tate 相关陈述](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L37664-L37670)。名称看起来像一道题，展开却是一组带有各自定义和前提的命题。

行末还有一个 `sorry`，即 Lean 的证明占位符。这里是作者给出的**题面**，答案在另一个模块 `Results.All`。只看题面上的空格，就宣布作者交了白卷，会错过这次检查的目的：核对答案是否逐项证明了题面所写的命题，是否只依赖允许的公理。

还有一个问题，Sutherland 在核验页上明确留给了读者：**题面写的，真是数学家心里的那道题吗？** 回到开头，若有人只证明了 5 和 7 两个位置的对应，推导可以完全正确，却不能把标题写成“对所有好素数成立”。这只是解释为什么要审读定义，并非指出仓库有这个错误。

## 这次究竟覆盖哪一部分？

**公开记录能确认的是部分机器检查已经通过，不能据此给任何一道经典猜想盖上“已解决”的章。** 想看这份工作瞄准的范围，要看题面里的具体陈述。下面选四组，列的是作者要求证明的内容，不是四项已获确认的成果。

| 方向 | 题面里的具体目标 | 还要核对什么 |
|---|---|---|
| 数域上的 GLₙ 互反律 | [从伽罗瓦到自守](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L37661-L37662)和[从自守到伽罗瓦](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L37672-L37676)分别列出，并涉及局部与整体数据的相容性 | 两个方向各自允许哪些表示？它们能否在同一范围内互相还原？ |
| 函子性与转移 | [基变换、诱导与强 Artin 相关条款](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L37639-L37642)，另有[函子提升条款](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L37658-L37659) | 明确了哪些群、哪些映射？名字里的 `all_representations` 本身不能回答这个问题。 |
| 拉马努金与塞尔伯格 | [同一条目](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L37630-L37632)组合了表示的性质、拉普拉斯算子与经典形式的谱界等要求 | 适用的形式和群是什么？给出的界是否达到经典猜想要求的强度？ |
| 黎曼型零点问题 | [`grandRiemann`](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L37736)汇合两组陈述，另有[与动机有关的条目](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L37732) | 涉及哪些 L 函数、怎样归一化、哪些零点算在内？需要单独对照，不能从互反律直接推出。 |

拿第一行的正向对应来说。[第 37,661 行](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L37661)写的是：给定满足 `IsLocalLanglandsData` 的数据，推出相应结论。那这样的数据真的存在吗？回到[第 8,289 行](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L8289-L8292)，`LLC` 的定义中明确包含一个存在性命题；再到[第 37,621 行](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L37621)，名为 `Results.words` 的定理又把 `LLC` 列为必须证明的一项。**题面把“有这样的数据”和“用这样的数据能做什么”分在两处。** 这解释了前提从哪里来，至于它们是否精确还原了经典定义，还要继续审读。

### 哪些问题不能在这里画上句号？

- **一般群的朗兰兹纲领。** 让 n 取遍正整数，得到的仍是一般线性群这一族。辛群、特殊正交群等还要保留额外结构。[一般约化群的函子性](https://abelprize.no/sites/default/files/2021-04/citation_English_Abel_2018%20Robert%20Langlands.pdf)要求更广的转移关系。即使上述 GLₙ 主张全部成立，也还需要说明怎样覆盖那些群和映射。
- **经典黎曼猜想的结论。** 要由这份仓库确认[黎曼 ζ 函数的非平凡零点都在临界线上](https://www.claymath.org/millennium/riemann-hypothesis/)，需要把这个具体命题从仓库的定义和结论中逐步推出。核验表没有提供这一步，因而不能把它当作该猜想的单独认证。
- **几何朗兰兹是另一条研究线。** 不能因为这份仓库没覆盖整个几何方向，就说它仍一无所解。Gaitsgory、Raskin 等人的系列论文已给出特征零情形的几何朗兰兹证明，见[第一篇的设定](https://arxiv.org/abs/2405.03599)和[第五篇的收尾](https://arxiv.org/abs/2409.09856)。它与这里的数域问题相关，但不能彼此代替。

## 六十年的落款

README 写了两个圣诞节：1966 年和 2026 年。普林斯顿高等研究院保存的[朗兰兹致韦伊的信](https://publications.ias.edu/sites/default/files/letter-to-weil-rpl.pdf)标的是 1967 年 1 月。把落款读成致意很自然；据此推断匿名者身份、用了哪种 AI，或已经证明了哪些经典猜想，都缺少证据。

下一份最值得读的材料，是能把一条著名猜想的标准表述、Lean 定义和适用条件逐项对照的审读报告。它回答的是那八个检查格子里没有的一题。

*核对范围：本文核对了题面和清单的文件摘要、名称计数、指定行及公开核验记录。没有重新构建完整证明库，也没有独立审定全部数学定义。*
