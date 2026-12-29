# Meta Stem Fission 拆一首歌：为什么轻量版快，为什么 other 不是伴奏？

[English](2026-12-29-meta-stem-fission-en.md) · [知序的原帖](https://x.com/ziyouzhixu/status/2137815769723678750) · [Meta 参考实现](https://github.com/facebookresearch/stem-fission/blob/68b464ecb92f6d6b60747e52a46279b77e401db5/README.md) · [论文](https://arxiv.org/abs/2612.27694) · [官方试听](https://stemfission.com/)

把一首歌拆成四轨，全部拖进剪辑软件，静音人声。你听到的是伴奏。可要是图省事，只拖入名叫 `other.wav` 的文件，鼓点和贝斯也跟着没了。

这就是看懂 Stem Fission 的好起点。它分的是**人声、鼓、贝斯和其他乐器**。要做伴奏，把后三轨按原时间对齐，以原增益相加，别先分别做响度归一化。至于“接近原轨”和“快 40 倍”，这两句分别来自听感实验和不同模型的速度比较，不能拼成一句对轻量版的承诺。

## 同样四个文件，背后有两种做法

[模型配置](https://github.com/facebookresearch/stem-fission/blob/68b464ecb92f6d6b60747e52a46279b77e401db5/stem_fission/models.py#L50-L108)显示，Large 用一个共用编码器和三个独立分离器，分别估计人声、鼓和贝斯。第四轨在[输出时做减法](https://github.com/facebookresearch/stem-fission/blob/68b464ecb92f6d6b60747e52a46279b77e401db5/stem_fission/pipeline.py#L121-L128)：

```text
other = 原混音 − 人声 − 鼓 − 贝斯
伴奏  = other + 鼓 + 贝斯 = 原混音 − 人声
```

这两行适用于 Large 在导出前的计算，忽略浮点误差。假如模型把一小段吉他错认成歌声，拿走人声也会拿走那一小段吉他。反过来，漏掉的气声会留在伴奏里。**四轨相加能还原混音，也不能证明每个声音都分对了。**

Small 用一个分离器同时预测四轨，不能直接套用上面的残差等式。两个版本还有一个操作上的区别：只要人声时，Large 可以跳过鼓和贝斯的分离器；Small 仍会计算四轨，只交回你指定的那一轨。Large 若只点名要 `other`，反而得跑齐三个分离器。

## 为什么只听过混音，也能帮忙拆轨？

![论文图 1：冻结的音乐编码器向频谱分离器提供特征](imgs/meta-stem-fission/model.png)

*来源：[Dunn 等，图 1](https://arxiv.org/html/2612.27694v1#S1.F1)。*

歌手拖长一个元音时，失真吉他也可能在同一片频率里持续发声。只按频率切一刀，很难保住一个又去掉另一个。论文里的大模型让两条路径同时看这段声音：

- **频谱路径**保留 44.1 kHz 立体声的细节，沿时间和频带两个方向比较声音的变化，再估计目标声部在频谱里占的部分。
- **音乐编码器** PupuM2D-Huge 此前在约 10 万小时无标注音乐上学习。训练分离器时，团队固定它的参数，把它提取的八个频带的特征送进分离器的九个位置。这样，没有独立分轨的录音也能为拆轨提供线索。

分离器本身仍然用了约 1.7 万首有分轨的歌曲训练。究竟是预训练有用，还是多挂一个大网络就行？[论文表 4](https://arxiv.org/html/2612.27694v1#A1.T4)用较小的 46.7M 人声分离基线做了对照：同一个随机种子、同样大小的冻结编码器，在 MUSDB 上，人声 uSDR 从随机初始化的 9.00 dB 提到预训练后的 9.96 dB。这个差值衡量分离误差，不能读成听感提高了某个百分比。

## 三分钟音频，837 次对 46 次

![知序原帖中的官方模型规格截图](imgs/meta-stem-fission/post.jpg)

[官方 README](https://github.com/facebookresearch/stem-fission/blob/68b464ecb92f6d6b60747e52a46279b77e401db5/README.md)列出 Small 权重约 1.8 GB，BF16 显存约 4 GB；Large 分别是 4.1 GB 和 7 GB。参数量只差约 2.3 倍，为什么作者说 Small 快约 40 倍？

我们按[切块循环](https://github.com/facebookresearch/stem-fission/blob/68b464ecb92f6d6b60747e52a46279b77e401db5/stem_fission/pipeline.py#L144-L185)和[分离器的迭代逻辑](https://github.com/facebookresearch/stem-fission/blob/68b464ecb92f6d6b60747e52a46279b77e401db5/stem_fission/separator.py#L277-L296)，对一段恰好 180 秒的立体声音频重算了默认四轨任务。两版每块都读 8 秒，但步长、边缘补齐和每块的工作量不同。

| 默认设置 | Large | Small |
|---|---:|---:|
| 质量档 | highest | medium |
| 窗口前进步长 | 2 秒 | 4 秒 |
| 计入边缘补齐后的块数 | 93 | 46 |
| 每块的分离器数 × 每个分离器的估计次数 | 3 × 3 | 1 × 1 |
| 总计调用 `_estimate` | 837 | 46 |

Large 每块要分别处理三个目标，每个目标再迭代三次。Small 一次交出四轨，还会在网络中间降低时间分辨率。上表统计的是函数调用，**不是秒表读数**：两次调用的计算成本不一样，也没把共享编码器和文件读写算进去。若只提取人声，Large 的计数会降到 279 次。

[论文第 7 节](https://arxiv.org/pdf/2612.27694#page=8)给出的三分钟四轨耗时是 B300 上 26.4 秒、RTX PRO 6000 上 71.8 秒。它没有给出同一张卡上 Small 的配对计时。想知道自己的机器能省多久，先缓存权重，再分别测“只取人声”和“全部四轨”，不要拿上述时间直接除以 40。

## 和 Logic Pro、Photon、Demucs 比，差多少？

最有说服力的是三款工具在同一套评分代码下的结果。[论文表 1](https://arxiv.org/html/2612.27694v1#S5.T1)用 MUSDB18-HQ 的 50 首测试歌曲，对照已知原轨计算分段信号失真比（cSDR，单位 dB，越高越好）。逐轨剔除静音片段时，Stem Fission 四轨平均比 Logic Pro 高 **2.83 dB**，比 Photon 高 **3.15 dB**。这衡量的是信号与参考轨的接近程度，不能换算成听感好多少个百分点。

| 系统 | 人声 | 鼓 | 贝斯 | 其他 | 四轨平均 |
|---|---:|---:|---:|---:|---:|
| **Stem Fission** | 15.30 | 16.84 | 15.68 | 12.05 | 14.97 |
| Apple Logic Pro 13.0.1 | 12.25 | 13.49 | 12.27 | 10.56 | 12.14 |
| iZotope Photon (4 Stem Ultra) | 12.06 | 13.03 | 12.02 | 10.19 | 11.82 |
| BS-RoFormer L=12 | 12.72 | 12.91 | 13.32 | 9.01 | 11.99 |
| AudioShake | 13.50 | 12.10 | 11.90 | 9.20 | 11.68 |
| ACE Studio | 11.67 | 10.93 | 11.83 | 9.26 | 10.92 |
| Sparse HT Demucs (FT) | 9.37 | 10.83 | 10.47 | 6.41 | 9.27 |

前三行由论文团队用相同的 museval 0.4.1 代码评分。改成四轨共同筛选有效片段后，三者均分依次为 **14.48、11.72、11.40 dB**，排名没变。对想抽人声的剪辑师，第一列比均分更有用：同一套逐轨评分下，Stem Fission 的人声比 Logic Pro 高 3.05 dB。

后四行只作参考。BS-RoFormer 未披露静音处理方式，AudioShake 是厂商自报且未披露指标口径，ACE Studio 的成绩来自有损 Opus 导出，Demucs 用的是四轨共同筛选。不能把整张表当作七款软件在相同设置下的复测。

## MVSEP 第三方榜单：Large 还是 Small？

2026 年 12 月 29 日查阅 [MVSEP Multisong 人声榜](https://mvsep.com/quality_checker/multisong_leaderboard?sort=vocals)和[非集成榜](https://mvsep.com/quality_checker/multisong_leaderboard?ensemble=0)时，按人声排序的前四行是原始分轨及其压缩版本。排在这些参照项之后的第一个分离模型是 **Large · Highest**。下表按提交编号选列，省略重复配置。这里是另一套数据上的 SDR，不能和上表的 cSDR 相减。

| 模型与质量档 | 提交 ID | 人声 SDR (dB) | 伴奏 SDR (dB) |
|---|---:|---:|---:|
| **Stem Fission V1 Large · Highest** | 11617 | 13.1840 | 19.4911 |
| Stem Fission V1 Large · High | 11618 | 13.1065 | 19.4138 |
| Stem Fission V1 Large · Medium | 11619 | 12.7120 | 19.0193 |
| MVSEP Ensemble (2026-11-20) | 11330 | 12.4823 | 18.7900 |
| BS RoFormer 124 bands | 10197 | 12.3339 | 18.6414 |
| MVSEP SubRoFormer | 11329 | 12.2332 | 18.5409 |
| Stem Fission V1 Small · Highest | 11609 | 11.5818 | 17.8892 |
| Stem Fission V1 Small · Medium | 11611 | 11.5482 | 17.8557 |

这张表能帮你做两个决定：

- **先选模型。** Large 即使用 Medium，人声和伴奏也都超过表中的 MVSEP 集成方案。Small 即使用 Highest，两项仍低于 BS RoFormer 124 bands。“快 40 倍”和“榜首音质”说的是不同版本。
- **再选质量档。** Large 从 High 调到 Highest，人声和伴奏各涨约 0.08 dB；同样是 Highest，从 Small 换到 Large 则各涨约 1.60 dB。批量剪辑可以先用 Large · High，拿最难的一句对比 Highest，听听镲片有没有混进齿音、尾音有没有断，再决定要不要整批重跑。

## 盲听接近原轨，能直接替换吗？

![论文图 4：三组人声的评分分布与均值](imgs/meta-stem-fission/scores.png)

[论文第 5.1 节与图 4](https://arxiv.org/html/2612.27694v1#S5.F4)让 11 位听众各听 10 首歌的三个匿名版本，每段 10 秒，随机播放。听众根据串音、失真和自然度打分，每组 110 次，共 330 次。这里听的只有人声，不包括伴奏。

| 人声来源 | 平均分（满分 5 星） | 获得 4 或 5 星的比例 |
|---|---:|---:|
| Stem Fission | 3.89 | 65% |
| 真实独立人声 | 3.86 | 62% |
| Demucs v4 (`htdemucs_ft`) | 2.85 | 32% |

同一位听众给同一首歌的两个版本打分，结果更容易理解：对上 Demucs，Stem Fission 有 **70 次得分更高、31 次打平、9 次更低**。换成真实人声，结果是 **30 次更高、47 次打平、33 次更低**。与原轨的平均差为 0.03 星，95% 置信区间为 −0.15 到 +0.21，差异不显著（p = 0.85）。

也就是说，在这批短片段上，Stem Fission 比 Demucs 更受好评，和原始人声的平均听感接近。听众没有做真假辨认，实验也没有单独证明 Small、去混响模型或电影对白能达到同样水平。

## 剪辑台上的三步

拿一份自己有权处理的单声道或立体声 `mix.wav`，先试拆，再决定是否值得精修。以下命令按[仓库命令行接口](https://github.com/facebookresearch/stem-fission/blob/68b464ecb92f6d6b60747e52a46279b77e401db5/stem_fission/cli.py)编写，三个输出目录相互独立。

```sh
uv tool install --python 3.12 git+https://github.com/facebookresearch/stem-fission@68b464ecb92f6d6b60747e52a46279b77e401db5
stem-fission mix.wav --model v1-Small --output-dir preview
stem-fission mix.wav --model v1-Large --stems vocals --output-dir final
stem-fission final/mix/vocals.wav --model dereverb-v1-Large --output-dir dry
```

1. 在 `preview/mix/` 里合听鼓、贝斯和其他乐器。挑一句尾音和镲片重叠的地方，听伴奏里还剩多少歌词。
2. 单听 `final/mix/vocals.wav`。再把人声放回新混音里，检查齿音、换气和尾音有没有被切碎。
3. 只有需要换空间感时，才比较 `dry/vocals/vocals.wav` 和上一步的人声。去混响模型以已分离的人声为输入，另输出 `reverb.wav`。它没有承诺把影视成片拆成对白、配乐、音效三条交付轨。

[代码和权重采用 MIT 许可](https://github.com/facebookresearch/stem-fission/blob/68b464ecb92f6d6b60747e52a46279b77e401db5/LICENSE)，编码器还附带 [PupuM2D 的 MIT 声明](https://github.com/facebookresearch/stem-fission/blob/68b464ecb92f6d6b60747e52a46279b77e401db5/LICENSE_PupuM2D)。工具许可不授予输入歌曲或录音的发行权。另据[设备选择代码](https://github.com/facebookresearch/stem-fission/blob/68b464ecb92f6d6b60747e52a46279b77e401db5/stem_fission/pipeline.py#L74-L96)，默认优先使用 CUDA，否则使用 CPU。不能把 4 GB 的 BF16 指标直接当成 Mac 上的速度保证。

*本文核对了论文、MVSEP 榜单、[权重清单](https://huggingface.co/facebook/stem-fission/tree/main)和代码版本 68b464e，复算了调用次数，未在本机运行权重、计时或组织盲听。*
