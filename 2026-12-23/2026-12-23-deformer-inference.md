---
source: https://github.com/facebookresearch/DeFormer
revision: 479901744958475bca09d0c1e52ae088752fb056
date: 2026-12-23
---

# DeFormer 源码实测：只导出人声，为什么还要算 12 轨？

[English](2026-12-23-deformer-inference-en.md) · 2026 年 12 月 23 日 · [facebookresearch/DeFormer](https://github.com/facebookresearch/DeFormer) · [4799017](https://github.com/facebookresearch/DeFormer/tree/479901744958475bca09d0c1e52ae088752fb056)

假设一条 60 分钟的音乐节目要抽出人声。命令里加上 `--stems vocals`，输出目录从 12 个文件变成了 1 个。能不能因此用一台内存小得多的电脑来跑？

**在这个版本里，不能指望它解决内存问题。** DeFormer 先把整段音频的 12 轨都算完、拼好，才挑出你要的人声。少写 11 个文件确实能省硬盘，但那时最大的几笔内存开销已经发生了。

[上一篇](../2026-12-21/2026-12-21-deformer-music-stems.md)比较了木吉他、钢琴和人声的分离质量。这次我们从命令行一路跟到写文件，再用一个可以复跑的实验，看看模型究竟做了多少工作。

## 先看 9 秒钟里发生了什么

我们合成了一段 48 kHz 的立体声音频，左声道 220 Hz，右声道 330 Hz，用同一份权重在 CPU 上跑两次官方命令行入口。第一次导出全部，第二次只要人声。在网络返回结果时，脚本记录每次输出的维度，最后重新读回两份 WAV 逐样本比较。

| 观察项 | 默认导出 | 加上 `--stems vocals` |
|---|---:|---:|
| 模型前向调用 | 4 次 | 4 次 |
| 每次返回的分轨数 | 12 | 12 |
| 每轨每声道每次返回的采样点 | 176,400 | 176,400 |
| 磁盘上的 WAV | 12 个 | 1 个 |
| 人声文件每声道采样点 | 432,000 | 432,000 |

两份 `vocals.wav` 都是 48 kHz、双声道，最大逐样本绝对差为 **0**。

这里有个重要限制：我们用的是**随机初始化的缩小版 DeFormer**，保留了官方的四秒窗口、12 个输出和完整的读写流程。用它可以查明「选轨发生在哪一步」，但听不到有意义的人声。本文没有下载正式权重，也没有据此推算 S 或 M 的速度、音质和峰值内存。

## 为什么第 5 秒要算三遍

[模型配置](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/configs/model/deformer_m.yaml)规定每次输入是 44.1 kHz 立体声，每声道 176,400 个采样点，正好四秒。程序先把输入从 48 kHz 转成 44.1 kHz。默认相邻窗口重叠一半，于是前三个窗口从第 0、2、4 秒开始。

第四个窗口如果照常从第 6 秒开始，就会读到第 10 秒。可音频只有 9 秒。[分窗代码](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/deformer/inference.py#L90-L121)把最后一个窗口往前挪到第 5 秒，让它正好在结尾停下。结果是第 5 到第 6 秒之间，B、C、D 三个窗口都在给同一段声音做估计。

![九秒音频分为四窗，第五至第六秒有三窗重叠；下图为各窗归一化后的贡献](imgs/deformer-inference/window-weights.png)

*上图是脚本从官方分窗函数取得的起点。下图按源码的加权公式绘制，颜色表示每个窗口的贡献比例，不代表音量。*

想象一下，吉他的尾音落在 B 窗的末端，又出现在 C 窗靠近中间的位置。程序不会硬切，也不会让三个结果直接相加。它用 Hann 窗让中间的估计占更大比重，边缘权重最低保留 0.01。每个采样点的加权和，还要除以**这个位置实际收到的权重总和**。

这样，开头和结尾只有一个窗口覆盖，也不会因为窗函数本身被淡掉。它能避免拼接算法额外改变增益，不保证模型对同一段尾音的几次判断完全一致。

## 选轨到底晚在哪一步？

沿着三个函数读，顺序很清楚：

1. [模型的 forward](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/deformer/model/deformer.py#L161-L185) 只编码一次混音，分成 12 路内部特征，再把各路并进批次，交给共享解码器。**一次前向得到 12 轨，不是把模型跑 12 遍。**
2. [separate_tensor](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/deformer/inference.py#L100-L121) 在 CPU 上为全部 12 轨准备与整首歌等长的数组，每算完一批就把结果搬回去，按时间位置累加，最后做归一化。
3. [separate](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/deformer/inference.py#L123-L149) 拿到完整结果后才读取所选的轨名。只要人声，就只把人声转回 48 kHz、裁到原始长度，再交给[命令行入口](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/deformer/cli.py#L22-L46)写文件。

因此，选择一轨能省下其余轨的回采样和写盘。输入本来就是 44.1 kHz 时，连回采样这项也没有。要省模型计算，就得改变更早的执行步骤。

## 一小时音频，光一个数组就有多大？

在这份实现的默认 float32 环境中，累加数组的大小可以直接算出来：

`12 轨 × 2 声道 × 44,100 点/秒 × 3,600 秒 × 4 字节 = 15,240,960,000 字节`

也就是 **14.19 GiB**。换成三分钟的歌，同一数组约为 0.71 GiB。这是根据源码计算的单个 CPU 数组大小，不是显存读数，也不是进程峰值。归一化表达式还会产生同尺寸的结果，此外还有输入、权重和临时张量。

这解释了为什么把 `--batch-size` 降到 1，长文件仍可能吃紧。这个参数管的是一次送进网络几个窗口，默认就已经是 1。它管不到那张按整首歌长度分配的表。

如果只改一处代码，我会把**选轨移到每批模型返回之后、整曲累加之前**。网络仍然预测全部 12 轨，但只给人声分配整曲缓冲区。上面那一个数组理论上就能从 14.19 GiB 降到约 1.18 GiB。再进一步，可以把后续窗口已经覆盖不到的部分提前写盘。末窗会往前贴齐，所以必须看下一个窗口的实际起点，不能每次机械地写出两秒。两项都是改造建议，当前版本没有实现。

## 自己复跑

下载[实验脚本 probe.py](sources/deformer-inference/probe.py)，把它放到克隆的 DeFormer 仓库根目录，在独立的 Python 3.12 环境中执行：

```bash
git checkout 479901744958475bca09d0c1e52ae088752fb056
python -m pip install -e . pytest matplotlib
python -m pytest -q tests/test_inference.py
python probe.py --plot window-weights.png
```

本次在本机跑过的[官方推理测试](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/tests/test_inference.py)共 6 项，全部通过。五组用复制输入的替身模型检查窗口拼接，另一组检查权重导出再加载。本文的脚本额外覆盖了实际网络前向、命令行选轨、采样率往返和文件回读。

真正分歌时，需要按[模型卡](https://huggingface.co/facebook/DeFormer)的要求取得训练好的权重。假设已经把 `deformer_m.pt` 放在当前目录：

```bash
deformer-separate --ckpt deformer_m.pt cue.wav --stems vocals -o separated
```

人声会写到 `separated/cue/vocals.wav`。批量跑不同目录的同名文件时，记得换输出目录，工具按文件主名建子目录。代码和权重均标为 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)，商业用途需另行确认授权。

如果只是要一首歌的人声，用这个选项很方便。如果要处理整场演出，先看整曲缓冲区能不能放得下。两种需求在命令行上只差几个字，真正要解决的问题却不一样。
