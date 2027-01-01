---
source: https://x.com/777iiikk/status/2138550260549194184
project: https://github.com/facebookresearch/DeFormer
revision: 479901744958475bca09d0c1e52ae088752fb056
checkpoint: https://huggingface.co/facebook/DeFormer/blob/5e8783ca563f997dc697bc10c0241a1e42d63ee7/deformer_s.pt
paper: https://arxiv.org/abs/2612.27220
date: 2026-12-31
---

# DeFormer-S 实测：能拆 12 轨，为什么单独关不掉主唱？

[English](2026-12-31-deformer-s-vocals-en.md) · 2026 年 12 月 31 日 · [@777iiikk 原帖](https://x.com/777iiikk/status/2138550260549194184) · [官方仓库](https://github.com/facebookresearch/DeFormer) · [论文](https://arxiv.org/abs/2612.27220)

副歌最后一句，主唱唱完，后面几个人把尾音托了两拍。现在要做一版给现场歌手用的伴奏：原主唱静音，和声留下。用 Meta 的 DeFormer 把歌拆成 12 轨，应该关掉哪一条？

**没有这样一条。** 关掉 `vocals`，和声也在你打算删掉的那组声音里。换成更大的 M 版，依然没有单独的主唱推子。

这次我下载了官方 DeFormer-S 权重，在 Mac 上跑了模型，还让官方的数据读取程序处理了四个文件。整套实验里最能解释这个问题的数字是 **0**：程序拿去当作正确答案的那条人声，与两份测试信号直接相加，逐采样点的最大差值为零。

## 有 127 首明明分得开，为什么又合起来？

翻开仓库里的 [MoisesDB 标签映射表](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/assets/moisesdb/moisesdb_k12_map.csv#L24-L25)，第 24、25 行属于同一首歌。一条原始标签是 `background_vocals`，另一条是 `lead_male_singer`。它们有不同的录音 ID，最后一列却都写着 `vocals`。

我按曲目 ID 把全表的 2,585 条记录重新数了一次。240 个曲目 ID 中，239 个有人声记录，127 个同时有主唱和和声标签。下图里一根柱子统计的是一类标签有多少行，一首歌可以贡献多行；这里没有下载歌曲，也没有把“同一首歌里出现”当成“两个人同时在唱”。

![179 条男主唱、69 条女主唱和 128 条和声和 2 条其他记录，共同指向 vocals](imgs/deformer-s-vocals/vocals.png)

*按官方 CSV 统计，378 条记录指向同一个人声目标。除主唱和和声的 376 条外，还有两条归在声码器、口技等其他类别。这是公开 MoisesDB 的映射，不能反推全部预训练歌曲的构成。*

假如你只想让对白穿过配乐，把一整组歌声往下推一点很方便。想在现场换掉原唱，又得保留副歌后排的回答声，就需要按演唱角色分组。DeFormer 把更多推子分给了木吉他、电吉他、钢琴、键盘、弦乐等乐器，人声仍然共用一个。常见四轨方案里的第四轨通常是“其他”，也不等于完整伴奏，鼓和贝斯本来就另有两轨。

[官方模型卡](https://huggingface.co/facebook/DeFormer)上，S 和 M 在 MoisesDB 的人声 cSDR 分别是 9.17 和 9.64 dB。这个分数奖励的是还原**整组人声**。如果参考答案里有一段清晰的和声，模型把它完整保留下来，方向正好合乎评分要求。给主唱做消音时，你却需要另一份参考答案。

## 把文件名倒过来，结果更出人意料

为了排除曲风、唱功和听感的干扰，我用四段不同的随机噪声代替录音，都是 4 秒、44.1 kHz、双声道浮点 WAV。把四个文件放在同一目录，交给官方的[文件名解析和音频扫描程序](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/scripts/prepare_stems.py#L35-L60)。

| 文件名 | 导入结果 |
|---|---|
| `vocals_lead.wav` | 进入 `vocals` |
| `vocals_backing.wav` | 也进入 `vocals` |
| `lead_vocals.wav` | 跳过 |
| `backing_vocals.wav` | 跳过 |

它先看文件名是不是已知类别，或者以“类别名加下划线”开头。下划线后面可以标记用途，却不会凭空创建新类别。

接下来，我关闭数据增强，让[训练集读取器](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/deformer/data/datasets.py#L152-L166)取出这个例子。两个通过扫描的文件都被读进来了，但 12 个目标里只有一项标为存在。关键操作是 `targets[k] += wav`：同一编号的波形，加进同一格。拿这一格和两段原始信号之和比较，最大绝对误差为 **0**。

这就是“支持自定义微调”最容易被误解的地方。假设团队花了一周，把一批人声录音仔细分成领唱与伴唱。如果照上面的命名方式导入，分好的两份文件还在硬盘上，训练时那份区别却被消掉了。

## 把第三轨改名，再给它加一轨

我试了两个看起来最省事的改法。第一个很顺利，反而最容易骗人。

**保留 12 轨，只改名。** 我把配置里第三个名字从 `vocals` 换成 `lead_vocals`，重新构建模型，严格加载官方 S 版权重，再给它同一份输入。新“主唱轨”和旧人声轨的最大逐样本差值仍是 **0**。[导出代码](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/deformer/inference.py#L139-L149)按名字找到编号，再拿出那个编号的波形。名字没有作为一条自然语言指令送给模型。这个实验检查的是改名是否改变输出，没有拿噪声评价唱功或分离音质。

**保留其他乐器，另加一条和声。** 第三个位置仍叫主唱，末尾再加一个 `backing_vocals`。网络可以构建，参数从 46,009,488 增至 46,297,244，多了 287,756 个，约 **0.63%**。但我把原权重装进去，遇到了两类问题：

- [De-Mix 模块](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/deformer/model/blocks.py#L97-L115)有 5 个同名张量尺寸变了。例如一个位置原先要吐出 12 份、每份 512 个数，现在变成 13 份。投影矩阵从 `6144 × 512` 变成 `6656 × 512`，原来的矩阵少了 512 行。
- [最后的输出层](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/deformer/model/blocks.py#L128-L146)给新轨增加三个频段的卷积，每个频段各有权重和偏置。老文件里没有这 6 项。

我把加载选项改成 `strict=False`，5 处尺寸错误依然存在。这个选项可以容忍缺少名字，不能替你决定旧矩阵该怎样填进新矩阵。[官方训练入口](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/deformer/train/trainer.py#L99-L108)也直接加载已有参数。要复用旧模型，就得明确安排哪些参数照搬、哪些行要扩展、新输出怎样初始化，随后再用分开的目标训练。本次到加载检查为止，没有训练出第 13 轨。

## 46M 的小模型，在 Mac 上等了多久？

我用 48 GiB 内存的 Apple M4 Pro，Python 3.12.12、PyTorch 2.16.0，限制为 **4 个 CPU 计算线程**，没有用 GPU。权重已加载，计时覆盖内存里的分窗、网络计算和结果加权，不含加载模型、磁盘读写或重采样。输入是上面两路测试信号的和。

| 4 秒输入，单窗口 | 用时 |
|---|---:|
| 预热 | 86.19 秒 |
| 三次正式运行 | 74.61、77.32、74.09 秒 |
| 中位数 | **74.61 秒** |

每次网络调用确实都返回 12 路双声道波形，每轨每声道 176,400 个采样点。这就是帖子里“单次出齐”的准确范围。整首歌按[默认分窗方式](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/deformer/inference.py#L90-L121)每 4 秒一窗、重叠一半，3 分钟仍要算 89 窗。机器当时还有其他负载，测试期间我也调低了进程优先级。这是一次本机可运行性检查，不代表 M4 Pro 的最快速度，更不能用它推断 GPU 表现。

模型里有一笔很大的开销，参数量看不出来。按 [S 版配置](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/configs/model/deformer_s.yaml#L7-L23)和[频谱下采样公式](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/deformer/model/deformer.py#L77-L90)计算，4 秒声音经过编码，剩下 186 个频率位置、175 个时间位置。分成 12 路，每个位置有 512 个数。在本次 CPU 的 float32 路径中，仅一份这样的特征张量就有：

`12 × 186 × 175 × 512 × 4 字节 ≈ 763 MiB`

这还没算注意力、解码和其他临时结果。权重文件只有约 176 MiB。我在同一次实验中途对 Python 进程做了 50 次采样，最高读到 **25.17 GiB** 的驻留内存（RSS）。这是观察到的一个读数，不是精确峰值、显存需求或规定的最低内存。

所以如果你要在剪辑时拖着播放头反复试听，我会先在后台拆好一次，缓存各条波形。调音量时，剪辑软件只做普通混音，不必每次移动推子都再等模型跑一遍。

## 真要留住和声，我会把验收顺序倒过来

先挑一小段有合法使用权、确实拿得到原始分轨的素材。找三处：主唱独唱的一句、主唱和和声同唱的一句、最后只剩和声的两拍。用这三个位置判断有没有必要训练。

| 场景 | 想听见的结果 | 最容易被掩盖的错误 |
|---|---|---|
| 只有主唱 | 伴奏里听不到原唱 | 字头或齿音残留 |
| 两组人同唱 | 和声还在，主唱退出 | 两组一起变小，误以为分得很干净 |
| 主唱先停 | 和声独自收尾 | 尾音被一起切断 |

我会先试两级处理：DeFormer 提出整组人声，第二个专门区分演唱角色的模型再从里面找主唱。最后从原混音减去估计的主唱，比较和声被带走多少。第二级如果漏听了主唱，原唱会残留；如果把和声误判成主唱，减法也会把和声消掉。这是一套待验证的方案，不是本次已经听过的成品。

如果决定自训，就要先拿到**同一时间轴上分开的主唱与和声参考轨**，让导入程序、训练目标和评估脚本都保留这两类。仓库的[自有数据配置](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/configs/data/stems.yaml)和[第二阶段训练示例](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/configs/experiment/deformer_s_adv.yaml)是两个入口，后者默认接的是 MoisesDB 和上一阶段的最佳权重，不会因为换了数据目录就自动长出新输出。验证时还得把没见过的歌手留在测试集，免得模型只学会某几个熟悉的音色。

如果手上本来就有那首歌的原始工程，直接关掉主唱轨就好。值得花钱收集成对素材的理由，是让下一首**没有工程文件**的歌也有机会保住最后那两拍。

## 复核这次实验

[实测脚本](sources/deformer-s-vocals/audit.py) · [完整结果与张量尺寸](sources/deformer-s-vocals/results.json) · [进程内存采样](sources/deformer-s-vocals/rss.json) · [统计图脚本](sources/deformer-s-vocals/plot.py)

在[本次使用的仓库版本](https://github.com/facebookresearch/DeFormer/tree/479901744958475bca09d0c1e52ae088752fb056)根目录放入脚本，准备 Python 3.12、仓库推理依赖及 OmegaConf。按模型卡要求取得 `deformer_s.pt`，脚本会先核对[官方 SHA-256](https://huggingface.co/facebook/DeFormer/blob/5e8783ca563f997dc697bc10c0241a1e42d63ee7/checksums.sha256)。运行会占用较多 CPU 和内存，测试信号由脚本在临时目录自动生成。

```bash
python audit.py /path/to/deformer_s.pt
```

另见：[12 类音轨的质量差异](../2026-12-21/2026-12-21-deformer-music-stems.md) · [为什么只导出一轨还要算 12 轨](../2026-12-23/2026-12-23-deformer-inference.md)。

[代码](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/LICENSE)和权重标明采用 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)。本次是非商业技术评估。商业使用前应另行确认授权，录音和歌曲本身的权利也要分别核实。
