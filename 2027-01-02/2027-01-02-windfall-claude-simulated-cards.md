---
source: https://github.com/donghaozhang/windfall
canonical: https://github.com/geerlingguy/windfall
blog: https://www.jeffgeerling.com/blog/2026/windfall-gpu-driver-for-macos/
revision: 8607fbd713211e6e2e3b6c0801b269196ab97c3d
date: 2027-01-02
---

# 模拟显卡全部通过，真卡一插就停：Claude 写的驱动漏掉了什么？

[English](2027-01-02-windfall-claude-simulated-cards-en.md) · [Windfall](https://github.com/geerlingguy/windfall) · [我的 fork](https://github.com/donghaozhang/windfall) · [测试脚本和结果表](sources/windfall-claude-simulated-cards) · [上一篇：外接显卡的跑分和价钱](2027-01-02-windfall-mac-mini-egpu.md)

Windfall 是一套开源显卡驱动，能让 Mac 和装了 macOS 的树莓派 5 用上 AMD、英伟达显卡。1 月 2 日的一条[提交记录](https://github.com/geerlingguy/windfall/commit/56cc668bf28abf8f553cedac6544fb3ee1f9519f)里写着这么一幕：一张 RX 7600 第一次在树莓派上启动，固件加载成功，显卡里的电源管理芯片也答了话，程序却报出 `NOT RUNNING`，停在半路。

同一份代码，在模拟显卡上是全部通过的。我把修好之前的版本拉下来又跑了一遍，还是全部通过。

问题出在一个地址。芯片醒来后会点亮一个标志，驱动去 `0x3b10024` 看，这张卡把它放在 `0x3b10028`。模拟显卡为什么没拦住？它也把标志放在了 `0x3b10024`。

![驱动去 0x3b10024 读标志，模拟显卡的标志也在那里，真的 RX 7600 却在 0x3b10028](imgs/windfall-claude-simulated-cards/address-zh.svg)

*图：按上面那条提交绘制。正确的地址一直写在 [Linux 6.18 的源码](https://github.com/torvalds/linux/blob/v6.18/drivers/gpu/drm/amd/pm/swsmu/smu13/smu_v13_0_7_ppt.c#L71)里，驱动和模拟显卡用的都是隔壁型号的那个。*

驱动是 Claude 写的，模拟显卡也是 Claude 写的。**代码和测试抄了同一个错答案，全部通过只能说明它俩意见一致。** 让 AI 既写代码又写测试的人，迟早会碰上这种错。我把 Windfall 搬到自己的 M4 Pro Mac mini 上，故意改坏几百次，想量一量这个盲区有多大。

## 这套驱动是谁写的？

跑分和价钱[上一篇](2027-01-02-windfall-mac-mini-egpu.md)讲过，这篇只看代码是怎么来的。去掉合并，仓库里有 1,670 次提交，1,583 次的作者写着 Claude，占 **94.8%**。剩下 87 次里，73 次也署了 Claude 协作。完全没有它名字的只有 14 次。

![Windfall 每天的提交数，13 天共 1,670 次，其中 1,583 次的作者是 Claude](imgs/windfall-claude-simulated-cards/commits-zh.svg)

*图：按 `8607fbd7` 的提交记录统计，[数据在这里](sources/windfall-claude-simulated-cards/commits-per-day.csv)。提交里留有 146 个 Claude 会话的编号，最忙时有 11 个在同一时段干活。*

这 13 天不是从白纸开始的。建库才 6 分钟，它就并入了 Pectin 和 macos-on-ampere 两个项目里的显卡代码，已有约 3.7 万行。到我看的版本，连文档和测试一共约 20.6 万行。

人也没有缺席。Jeff Geerling 在[博文](https://www.jeffgeerling.com/blog/2026/windfall-gpu-driver-for-macos/)里说，自己拿三台 Mac 测了一打显卡，驱动来回改了约 40 轮。478 个合并请求都由 Geerling 的账号合入，一半在提出后 68 分钟内就进了主分支，GitHub 上没有一条正式的审查记录。没有记录不等于没人看过，但逐行人工审查，多半不是这里的主要防线。

仓库给编程代理的[守则](https://github.com/geerlingguy/windfall/blob/8607fbd713211e6e2e3b6c0801b269196ab97c3d/AGENTS.md)很短，也很具体：寄存器的名字和数值只能从 Linux、Mesa 或英伟达公开的头文件里取，不许凭记忆写，找不到就直说；提合并请求时，要写明哪些在真卡上跑过，哪些只过了模拟器。

## 没有卡，就用代码写一张

在驱动眼里，显卡像一面编了号的柜子，每一格叫一个寄存器。往某格写数是下命令，从某格读数是看状态。照正确的次序写完一长串格子，显卡就醒了。

[模拟显卡](https://github.com/geerlingguy/windfall/blob/8607fbd713211e6e2e3b6c0801b269196ab97c3d/amdgpu/gfx11_sim.cpp)用程序演这面柜子。驱动还是那份真代码，只是写出去的数都落进了假柜子。里面有近 40 条“这样不行”：固件次序错了，内存还没就绪就开命令队列，把显存以外的地址交给显卡，都会当场报错。它还会装病。13 个场景里只有一张好卡，其余 12 张各有一处不对劲，有的永远等不到固件就绪，有的着色器算错一个数，看驱动能不能发现。

这样做很快。四代 AMD 卡，每代的整套检查在我这台机器上连编译带运行只要 12 到 24 秒。Claude 改完一处，不用等人插卡，先知道次序有没有搞乱。

RX 7600 的支持就是这么来的。1 月 1 日，有人在 [issue](https://github.com/geerlingguy/windfall/issues/510) 里问能不能支持 GPD G1，这个外接显卡盒用的是同一款芯片。1 小时 43 分钟后，Claude 用 Geerling 的账号贴出一个可以试装的版本，话也说得坦白：还没有真卡跑过，只在模拟显卡上通过，你可能是第一个。第二天它又来留言：**昨天那个版本别用了，启动到一半就会停。**

模拟显卡也没有白写。真卡第一次启动，[只有那一个标志](https://github.com/geerlingguy/windfall/blob/8607fbd713211e6e2e3b6c0801b269196ab97c3d/docs/porting.md#example-navi-33-rx-7600-rx-7600m-xt-gpd-g1)找错了地方。

## 我故意把它改坏了 452 次

模拟显卡到底能拦住多少错？我用[一个脚本](sources/windfall-claude-simulated-cards/mutate.py)拿 RX 7700 XT 那代芯片的启动代码开刀，每次只改坏一处，再跑项目自己的模拟器，看它报不报错。

| 怎么改坏 | 改了几次 | 查出几次 |
|---|---:|---:|
| 漏掉一次寄存器写入 | 140 | 32 |
| 只有驱动的地址错一格 | 156 | 35 |
| 驱动和模拟显卡错在同一格 | 156 | 13 |

先替它说句公道话。漏写的 140 次里，45 次对模拟结果本来就没有影响：7 次没跑到，38 次写进去的数和格子里原来的一样。余下 95 次查出 32 次，约三分之一。没查出的多是缓存策略、默认地址、时钟一类的设置，模拟显卡照单收下，不作评价。[文件开头](https://github.com/geerlingguy/windfall/blob/8607fbd713211e6e2e3b6c0801b269196ab97c3d/amdgpu/gfx11_sim.cpp#L2-L4)也写明了，它判断不了真硬件同不同意。漏掉这些设置，真卡会不会出事？我没有卡，答不了。

要紧的是后两行。同样的 156 个寄存器，驱动单独写错时查出 35 个。如果错在两边共用的头文件，驱动和模拟显卡就会一起错，只剩 **13 个**查得出来。少掉的 22 个，就是 RX 7600 那种错。

## 换一本账来对，能多抓多少？

同一个仓库里，英伟达那套[模拟显卡](https://github.com/geerlingguy/windfall/blob/8607fbd713211e6e2e3b6c0801b269196ab97c3d/nvidia/gsp_sim.cpp#L2-L5)换了写法。固件数据结构的偏移量，它自己另抄一份，不从驱动的头文件里拿，为的就是让头文件的错露出来。

我照样[改坏那个头文件](sources/windfall-claude-simulated-cards/mutate_nvidia.py)，每次把相邻的两个字段对调。137 种对调里，40 种对驱动没有影响。剩下 97 种，模拟器抓到 84 种，编译器又靠头文件里写死的大小和位置拦下 10 种，**只漏了 3 种**。

![AMD 的三种改法分别查出 23%、22% 和 8%，英伟达头文件字段对调查出 97%](imgs/windfall-claude-simulated-cards/caught-zh.svg)

*图：逐条结果见 [AMD](sources/windfall-claude-simulated-cards/amd-start-up-mutations.csv) 和[英伟达](sources/windfall-claude-simulated-cards/nvidia-header-mutations.csv)两张表。两边改坏的东西不同，不能拿来比较两套驱动的质量。*

两套模拟器大多出自 Claude 之手，差别主要在标准答案从哪儿来。当然，两份得真的各抄各的。拿同一个误会写两遍，还是会一起错。

RX 7600 的另一处差异也是靠外来的答案发现的。它的安全处理器固件比隔壁型号多一张安全表，模拟显卡用的是编出来的假固件，看不出来。[换上 linux-firmware 里的真文件](https://github.com/geerlingguy/windfall/pull/518)一查，当场露馅。

## 每秒 49.8 个 token，写的全是逗号

答案错了，分数照样好看，项目自己也撞上过。12 月 30 日，它发现 RTX A2000 和 RTX A4000 跑 Qwen4 35B 时，写出来的只有逗号。原因是着色器里的偏移量被[截成了 32 位](https://github.com/geerlingguy/windfall/pull/379)，权重超过 4 GiB 就读错了地方。

| 显卡和主机 | 只写逗号时 | 修好以后 |
|---|---:|---:|
| RTX A2000，M4 Mac mini | 23.2 | 32.7 |
| RTX A4000，Ampere Altra | 49.8 | 45.5 |

*单位是 token/s，UD-IQ2_XXS 量化，来自[项目的重测清单](https://github.com/geerlingguy/windfall/issues/382)。部分重测还换了更快的设置。*

跑分程序只计时，不看写了什么。49.8 一点也不可疑，它比修好以后还快。项目后来把存疑的成绩全部标出来重测，每次先让模型写一段话，读过再记分。到我看的版本，还剩 11 组没补完。上一篇引用的 Qwen3-Next 成绩是修好之后测的，不受影响。

## 没有显卡，也能先把 Blender 编一遍

有一件事不插卡就能确认：常用的软件，过不过得了编译这一关。Windfall 的编译器借用了 Mesa 的后端，在 Mac 上就能把 Metal 程序翻成显卡的机器码。

先试最小的一行，`y[i] += a * x[i]`。给 RX 9070 XT 编出来，核心是五条指令：

```text
global_load_b32  v1, v0, s[2:3]     读 x[i]
global_load_b32  v2, v0, s[0:1]     读 y[i]
s_wait_loadcnt   0x0                等两个数读回来
v_fmac_f32_e32   v2, s4, v1         y += a * x
global_store_b32 v0, v2, s[0:1]     写回 y[i]
```

这几行是用 LLVM 的反汇编器从机器码里读回来的，和 Windfall 自己打印的对得上。

再来真的。项目测的是 Blender 4.2.0，我这台装的是 5.1.2。Blender 把 Cycles 渲染器的 Metal 源码放在 App 里，我直接拿来编：

| 目标显卡 | 编译通过 | 最大的一个程序 |
|---|---:|---:|
| RX 7700 XT | 75 / 75 | 7.9 MB |
| RX 9070 XT | 75 / 75 | 8.4 MB |
| RTX 30 系 | 75 / 75 | 21.5 MB |
| RTX 50 系 | 75 / 75 | 23.1 MB |

这里编的是不开硬件光追的通用版本。编得过，不等于算得对，更不等于跑得快。但要是正打算为新版 Blender 买一张卡，花几分钟[编一遍](sources/windfall-claude-simulated-cards/compile_all.py)，至少能先排除最早的那道坎。

## 换成我让 AI 写一段读不完的代码

我会加三条规矩。

1. **测试里的标准答案，得有另一个出处。** 让它把每个关键数字来自哪个文件、哪一行列成表，代码一列，测试一列。两列出处相同的，我先查。
2. **看到全部通过，先弄坏一处再跑。** 这次改坏 452 处，机器跑了 10 分钟。哪一块怎么改都不报错，就说明那一块没人看着。
3. **读一读它交的东西，别只看分数。** 只会写逗号的模型，也能跑出 49.8。

至于那张 RX 7600，改对一个地址之后，它在树莓派 5 上画出了 macOS 桌面，项目记录的 203 项 Metal 检查全部通过。**模拟显卡能替人走完前面一长段路，最后一步还得插上真卡。**

---

**测试说明：** 2027 年 1 月 3 日在 M4 Pro Mac mini（48 GB，macOS 27.2.1）上测试，版本 `8607fbd7`。没有接显卡，没有安装驱动，也没有关闭 SIP，文中的真卡结果都来自项目记录。项目自己在 Linux 上跑模拟器，我在这台 Mac 上重做要先补三处：编译脚本用了系统自带 bash 3.2 不认识的 `wait -n`，英伟达模拟器有两个名字和系统头文件相撞，Windfall 的编译器对 LLVM 22 的判断早了一版。[补丁](sources/windfall-claude-simulated-cards/run-on-a-mac.patch)只用在测试副本里，没有动启动显卡的代码。英伟达模拟器的 `--ga106` 一组有项检查受执行次序影响，时过时不过，所以改坏头文件时只跑了 `--ad103` 和 `--gb202` 两组。测试脚本和初稿由 Claude 完成，它评的又是 Claude 写的代码，请把这层关系算进去。
