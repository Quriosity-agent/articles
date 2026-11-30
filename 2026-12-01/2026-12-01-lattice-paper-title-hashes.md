# 两个哈希都对上了：一篇格密码论文的标题能证明什么？

[English](2026-12-01-lattice-paper-title-hashes-en.md) · [Harshit 的原帖](https://x.com/harshit_io777/status/2127416228922933289) · 2026 年 12 月 1 日核查

11 月 30 日，一条关于 Anthropic 密码学研究的消息，有一部分可以当场验算：把同一个英文标题分别送进两种哈希函数，结果是否与两个人事先贴出的数字一致？我们算了一遍，答案是**两组都一致**。但送进去的是标题，不是论文。哪怕把论文的证明整段换掉，只要不改标题，这次验算仍然会通过。

## 对上的究竟是哪句话

[Michael Debono 贴出的候选标题](https://x.com/_mixy1/status/2127374724791697629)如下。计算时不含引号、句号或末尾换行，使用普通半角连字符；整行是 126 个 ASCII 字节。

> Quasi-polynomial quantum algorithms for integral lattices and module lattices of small rank over power-of-two cyclotomic rings

| 算法 | 公开摘要的来源 | 本地复算结果 |
|---|---|---|
| SHA3-256 | [Nadim Kobeissi](https://x.com/kaepora/status/2127365359837544675) | `560296b35da4dc4add8104d573b5c479eb3c97c66b677a3513b5aaa6432aa387` |
| SHA-256 | [Charles Hoskinson](https://x.com/IOHK_Charles/status/2127217335815778703) | `cfbaf75b3a174da179befb0af94421f60a2cdfcf94b24ab1aa565978d6f335a4` |

这不是从哈希里“解密”出标题。先有一行候选文字，再正向计算，才知道它对不对。[The Block 的原报道](https://www.theblock.co/news/ecosystems/2026-11-30-cryptographer-says-forthcoming-anthropic-result-does-not-appear-to-affect-bitcoin-or-ethereum-448079)明确说编辑部独立复算了 **Kobeissi 那组 SHA3-256**，并没有说它替两位发布者验证了论文。上表第二行是我们用另一种算法对照 Hoskinson 原帖所得。

![同一标题与末尾加一个换行的 SHA3-256 位图，以及两者不同的位](imgs/lattice-title-hashes/newline.svg)

*每格代表一个比特。只在标题末尾加一个换行符，256 位中有 126 位改变。这张图是本地计算结果，不是原帖配图。*

```python
from hashlib import sha256, sha3_256

title = b"Quasi-polynomial quantum algorithms for integral lattices and module lattices of small rank over power-of-two cyclotomic rings"
assert len(title) == 126
print(sha3_256(title).hexdigest())
print(sha256(title).hexdigest())
```

## 为什么格密码研究者会关心这个题目

标题点到了一个具体方向：整数格，以及定义在特定分圆环上的低秩模格。这里的“低秩”不等于只有两三个普通数字：模的一个坐标本身可以是一个多项式。标题和现行标准的用词确有交集。[NIST 的 ML-KEM（FIPS 203）](https://csrc.nist.gov/pubs/fips/203/final)用来建立共享秘密；[ML-DSA（FIPS 204）](https://csrc.nist.gov/pubs/fips/204/final)用来生成和验证数字签名。两者都用到模格，但任务不同。对前者有实际影响，可能意味着共享秘密不再保密；对后者，则要问能不能伪造本不该有效的签名。一句“格被破了”把两个不同的判断揉成了一个。

标题也留下了决定性的空白。算法究竟求什么，处理的是哪类输入，能否覆盖标准参数下实际产生的实例？即使数学上的联系成立，“准多项式”描述的也是输入规模增长时成本怎么变，不是某把密钥需要多少小时。“量子算法”更不意味着现有机器已经能执行它。要从题目走到部署结论，需要定理的具体条件，以及相应规模下的资源估算。

## Claude 和 RSA 分别在哪条证据上

[Kobeissi 的原话](https://x.com/kaepora/status/2127356379153211694)是，他拿到了结果，据他所见，这项发现似乎完全来自对 Claude 的提示；他还说，研究与 RSA 无关。前者是知情者对发现过程的描述，后者是他对研究范围的澄清。两组摘要都不包含作者名单、提示记录或证明，不能为这些说法增加一份独立证据。

截至本次核查，我没有在 [Anthropic 研究目录](https://www.anthropic.com/research)或检索到的公开预印本中找到这篇题目的全文。因此，值得保留的判断是：**候选标题有很强的、可复算的证据；ML-KEM、ML-DSA 或 RSA 已遭实用破解，则不是这份证据支持的结论。** 后续最值得读的是论文中定义问题和列出适用条件的那一页，而不是第三个相同的哈希。
