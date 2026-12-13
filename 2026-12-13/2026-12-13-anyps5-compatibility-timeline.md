# AnyPS5 离全平台可玩还有多远？

**从 2026 年 12 月算，我的估计是：未来 6–18 个月，更多选定游戏可能在明确的配置上稳定可玩；一个覆盖较多离线游戏的实用兼容层，我会按 2–5 年看。至于所有 PS5 游戏和应用在 Windows、Linux 上都能正常使用，目前没有可信日期，部分项目可能永远达不到原版体验。** 这是有条件的工程判断，不是维护者路线图，也不是按提交量算出来的预测。

## 十月之后，数字为什么反而变小了？

[上一篇审计](../2026-10-01/2026-10-01-anyps5-native-relinker-progress-metrics-audit.md)记录了 10 月 9 日的 2,573 / 3,034 个系统库函数。12 月 13 日查阅时，[官方进度数据](https://boykopovar.github.io/AnyPS5/progress.json)显示 20,578 / 40,085，约 51.34%；[官方发布页](https://github.com/boykopovar/AnyPS5/releases/tag/v0.1.6)已有 v0.1.6。两次盘点的分母扩大了一个数量级，不能把 84.81% 降到 51.34% 解读为兼容性倒退，也不能把新增条目按日均速度外推成通关日期。

关键在于[统计规则](https://github.com/boykopovar/AnyPS5/blob/main/docs/dev/PROGRESS.md)：它扫描源代码中可识别的函数和占位实现，并不逐一验证游戏依赖的行为。旧口径下 GPU 指令名称 1,166 / 1,166，也只是一个目录覆盖数；后来的统计进一步区分指令形式、解码和存在翻译分支。**识别了指令，不代表渲染正确，更不代表一款游戏能打到结局。**

## 同一款小游戏，也没有一个统一的“能玩”

[Dreaming Sarah 的公开讨论](https://github.com/boykopovar/AnyPS5/discussions/3003)记录了 Windows 上稳定 60 FPS 的复测，以及另一位用户在 Linux / AMD 上报告可玩。但[另一条 Windows / RX 6700 XT 报告](https://github.com/boykopovar/AnyPS5/discussions/3018)只到第一帧便崩溃。这些报告使用的构建和驱动不同，不能归结为哪个操作系统更快。它们说明了一个更实用的结论：兼容性要写成“游戏版本 × AnyPS5 构建 × 系统 × 显卡和驱动”，而不是在游戏名字旁打一个勾。

[Animal Well 的记录](https://github.com/boykopovar/AnyPS5/discussions/966)又说明了“进到游戏”的边界。有人记录了 Windows 下的早期房间，也有人在 Linux 下进入第一间房。几分钟的操作测试比菜单截图强，却还不能证明存档可恢复、后半段场景不坏，或下一版无回归。这里引用的是社区测试报告，不是本文重新上机验证 v0.1.6 的结果。

## 和模拟器到底差在哪？

[AnyPS5 的重链接器](https://github.com/boykopovar/AnyPS5/blob/main/docs/dev/ARCHITECTURE.md)在启动游戏**之前**改写可执行文件和导入关系，输出 Linux 的 ELF 或 Windows 的 PE，再让宿主系统的加载器把游戏和兼容库装进进程。常见模拟器则由自己的加载器装入游戏，在运行时提供主机环境。因为 PS5 和常见 PC 都是 x86-64，一些 PS5 模拟器也能直接执行大部分游戏 CPU 指令；“CPU 原生执行”不是 AnyPS5 独有的。两条路都要补齐 PS5 系统接口，并把 GPU 工作转到 PC 能执行的图形接口。

把一部分转换和链接挪到启动前，可以减少相应的运行时工作。但这没有自动减少贴图上传、着色器编译或 GPU 等待的时间。如果一帧慢在 GPU，光给 CPU 减负也不一定涨帧。没有同机、同游戏、同场景和相同画质设置的对照，就不能说这条路线普遍比模拟器快。

## 3A 游戏卡在两道门槛

**先能进去，再能顺畅地玩下去。** 《Astro Bot》的[早期启动记录](https://github.com/boykopovar/AnyPS5/issues/351)里，首批绘制调用之前就要解决内存映射、线程同步和系统接口等多处兼容问题。进了关卡，瓶颈又可能转到 GPU：新贴图什么时候上传，旧资源什么时候可以释放，下一批绘制什么时候能开始。同步不够可能花屏或崩溃；同步过多则会让一帧不断停下来等。

在一条[《Astro Bot》的 Windows 测试记录](https://github.com/boykopovar/AnyPS5/issues/18020)中，随着设备本地显存堆填满，首关从约 3 FPS 掉到 0.7 FPS；改用另一组上传暂存设置后约为 3.3 FPS。这是特定构建和配置下的社区诊断，不是最新版实测。它说明，认得所有已统计的 GPU 指令，并不能解决资源管理或帧时间问题。对 3A 的验收，应看复杂关卡、切场景时的帧时间和退出后读档，而不只是第一帧。

## Mac mini 能跑吗？先分清两个仓库

| 项目 | 在 Mac 上实际提供什么 |
| --- | --- |
| [boykopovar/AnyPS5](https://github.com/boykopovar/AnyPS5) | Apple Silicon 能运行仅含重链接器的构建；[官方 v0.1.6](https://github.com/boykopovar/AnyPS5/releases/tag/v0.1.6)附带的游戏运行库面向 Windows 和 Linux。能在 Mac 上转换，不等于能在 Mac 上玩。 |
| [AnyTogether/AnyPS5-ARM](https://github.com/AnyTogether/AnyPS5-ARM) | 社区分支，复用上游的重链接器、系统库和图形代码，再补 macOS 的 Mach-O 加载和图形适配。[v0.2.43-arm](https://github.com/AnyTogether/AnyPS5-ARM/releases/tag/v0.2.43-arm)提供 Mac 发布包。公开指南里的运行路径用 Rosetta 2 跑游戏的 x86-64 代码，用 MoltenVK 把 Vulkan 调用转到 Metal；名字里的 ARM 不等于游戏已原生转成 arm64。 |

如果你的 Mac mini 是 Apple Silicon，可以按游戏尝试。社区[指南](https://github.com/AnyTogether/AnyPS5-ARM/blob/main/docs/user/GUIDE.md)报告 M3 Pro MacBook Pro 上《Dreaming Sarah》约 60 FPS，《Stray》进入游戏约 1 FPS；[M4 Mac mini 的公开记录](https://github.com/boykopovar/AnyPS5/issues/1)是图形测试，不是通关成绩。本文没有在你的机器上实测，不能把这些帧率搬过去。上游修好的存档或音频行为有机会随合并进入 Mac 分支；遇到 MoltenVK 或 Apple GPU 特有的问题，仍要在 Mac 上单独修和测。**原仓库是底座，Mac 分支才是目前值得逐游戏验证的运行路径。**

## 两边都能用，到底要等多久？

| 目标 | 我的估计 | 需要看到的证据 |
| --- | --- | --- |
| 更多选定离线游戏，在指定 PC 配置上可用 | 6–18 个月 | 默认发行版即可复测，输入、音频、存读档正常，不靠临时补丁 |
| 较广的实用离线兼容层，包含多种引擎和一些复杂大作 | 2–5 年，且可能更久 | 一批固定样本在 Windows 和 Linux 上均可复测；关键任务可通关，驱动更新后有回归记录 |
| 全部 PS5 游戏和应用，连联机、外设和平台功能都等同原版 | 无可信 ETA | 第三方服务器、账号服务、专有外设和下架内容，不是补齐本地函数就能恢复 |

前两档假设维护持续、图形和系统行为逐渐稳定，以及社区有能力做跨平台回归；没有足够的纵向通关数据给这些区间赋予统计置信度。“较广”也不是“确定覆盖一半目录”。真正改变判断的信号，是同一套固定测试名单不断增加**两边都能通关、下个版本也不退步**的游戏，而不是仪表盘涨了几个百分点。

AnyPS5 的优势是可以让许多 x86-64 CPU 指令直接在宿主机执行，不用先模拟整颗 CPU。但游戏期待的系统库行为、GPU 渲染以及时序仍需兼容；一个共享问题修好可以一次放行多款游戏，一个特殊场景也可能拖住单独一款。要是你只关心某款游戏，直接盯它的[逐游戏讨论](https://github.com/boykopovar/AnyPS5/discussions/categories/game-bring-up)和复测环境，比等一个“全 PS5 支持”的日期有用得多。
