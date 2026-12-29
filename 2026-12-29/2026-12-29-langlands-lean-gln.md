# 匿名朗兰兹证明的「4/8」：MIT 的数学家到底验证了什么？

[English](2026-12-29-langlands-lean-gln-en.md) · [Sahibzada Allahyar 的原帖](https://x.com/singularity_bly/status/2137879075347673222) · [匿名仓库](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/README.md) · [Andrew Sutherland 的核验记录](https://math.mit.edu/~drew/gln/)

一份署名 anonymous 的 GitHub 仓库，把数域上的朗兰兹互反律、拉马努金猜想和一大批 L 函数的零点问题写进了同一份文件。12 月 29 日，一条热帖说，MIT 数学家 Andrew Sutherland 已经验证了八项成果中的四项。

点开核验表，有个细节会改变整条新闻的意思：**表里只有一行题目，横着排了八项检查。** 其中一项是把题目导出成功。它当然重要，但不能算作证明了一道数学难题。

![原帖配图：constantterm/gln 的匿名 README 与两端日期](imgs/langlands-lean-gln/post.jpg)

## 为什么这些名字放在一起，会让数学家兴奋？

先试一个纸笔就能核对的例子。看方程 **y² + y = x³ − x²**。只关心除以 5 的余数，x 和 y 各有 0 到 4 五种取值。把 25 种搭配试一遍，会得到四组解：(0, 0)、(0, 4)、(1, 0)、(1, 4)。按这条椭圆曲线的计数规则，再加上一个无穷远点，一共 5 个点。

现在换一本书，去看一种有高度对称性的函数，叫模形式。把它写成幂级数，开头是：

```text
q − 2q² − q³ + 2q⁴ + q⁵ + 2q⁶ − 2q⁷ + …
```

第 5 项的系数恰好是 1。刚才数的点也能给出这个数：**5 + 1 − 5 = 1**。换成素数 7，曲线上有 10 个点，**7 + 1 − 10 = −2**，正是 q⁷ 的系数。可以在数学数据库 LMFDB 里从[曲线 11.a3](https://www.lmfdb.org/EllipticCurve/Q/11/a/3)直接点到[模形式 11.2.a.a](https://www.lmfdb.org/ModularForm/GL2/Q/holomorphic/11/2/a/a/)。

两个例子只能展示规律。模性定理的力量在于，对这条曲线，除了坏素数 11，每个素数位置都这样对得上。一边在数方程的解，另一边在读函数的系数。掌握这层对应，就能把一边难以回答的问题交给另一边的工具。

这也是[怀尔斯证明费马大定理](https://abelprize.no/abel-prize-laureates/2016)的关键：假想的费马反例会导出一条不可能是模的半稳定椭圆曲线，怀尔斯却证明这类曲线一定是模的。这个例子早已成立，不依赖新仓库。[朗兰兹纲领](https://www.ias.edu/ideas/modern-mathematics-and-langlands-program)追求更广泛的对应。匿名作者声称处理的是其中一大片，涉及数域上不同维数的可逆矩阵群 GLₙ，不能从中推出“所有数学已经统一”。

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

## 六十年的落款

README 写了两个圣诞节：1966 年和 2026 年。普林斯顿高等研究院保存的[朗兰兹致韦伊的信](https://publications.ias.edu/sites/default/files/letter-to-weil-rpl.pdf)标的是 1967 年 1 月。把落款读成致意很自然；据此推断匿名者身份、用了哪种 AI，或已经证明了哪些经典猜想，都缺少证据。

下一份最值得读的材料，是能把一条著名猜想的标准表述、Lean 定义和适用条件逐项对照的审读报告。它回答的是那八个检查格子里没有的一题。

*核对范围：本文核对了题面和清单的文件摘要、名称计数、指定行及公开核验记录。没有重新构建完整证明库，也没有独立审定全部数学定义。*
