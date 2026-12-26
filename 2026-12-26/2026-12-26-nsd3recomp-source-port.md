---
date: 2026-12-26
type: article
---

# NSD3Recomp 拆解：暗黑 3 的 34,812 个函数都匹配了，为什么还不能下载即玩？

[English](2026-12-26-nsd3recomp-source-port-en.md) · 2026 年 12 月 26 日 · [项目主页](https://github.com/loremipsum1077/NSD3Recomp) · [本文检查的版本：v0.4.80](https://github.com/loremipsum1077/NSD3Recomp/tree/v0.4.80)

假设你在 Mac mini 上打开《暗黑破坏神 III》，法师朝怪物放了一道闪电。怪物掉血，手柄震了一下，屏幕上却没看见电光。算不算游戏已经移植成功？

这是假设的场景，不是我遇到的故障。但它对应一段真实的代码：[Mac 的 Metal 渲染器](https://github.com/loremipsum1077/NSD3Recomp/blob/v0.4.80/src/gfx/metal/nvn_metal.mm#L15-L19)遇到还没翻译好的着色器，会跳过这一次绘制，记一笔，然后继续。决定怪物掉多少血的代码可以完全正确，负责把电光画出来的那段程序却可能还没法工作。

这就是读这个项目时最容易混在一起的三件事：**原游戏的逻辑还原了多少，新的平台实现了多少，以及玩家手里究竟有没有一套能运行的游戏。**

## 一、三个下载选项，三种不同的东西

我把 NSD3Recomp 的默认分支 `dev` 拉下来，核对了提交 `2786a530`，它和当时的发布标签 `v0.4.80` 指向同一份代码。这个快照共 824 个跟踪文件，`src/` 下有 310 个，`tools/` 下有 205 个，`patches/` 下有 154 个。单看这个仓库，你会找到窗口、存档、声音、图形、联机和大量补丁，却找不到一整套原版战斗逻辑。

| 你拿到的东西 | 里面有什么 | 还缺什么 |
|---|---|---|
| [NSD3Recomp 源码](https://github.com/loremipsum1077/NSD3Recomp/tree/v0.4.80) | 主机平台适配、渲染和声音实现、补丁、构建工具 | 另一套反编译源码、构建输入和游戏资源 |
| [NSDiablo3Decomp 源码](https://github.com/loremipsum1077/NSDiablo3Decomp/tree/624c42dd014cb44936dc5c04e66f253b1cbf7524) | 从 Switch 版还原的 C/C++ 游戏代码、函数清单和核对工具 | 桌面适配层、由自有副本提供的数据和素材 |
| [Mac ARM64 发布包](https://github.com/loremipsum1077/NSD3Recomp/releases/tag/v0.4.80) | 按打包脚本，包含两套源码、配套工具和启动脚本 | 玩家自己的受支持游戏副本、本机编译环境；没有预先编好的完整游戏 |

有两处代码可以把这张表坐实。[CMake 配置](https://github.com/loremipsum1077/NSD3Recomp/blob/v0.4.80/CMakeLists.txt#L123-L139)先到另一个工程里找 2.7.7 版函数清单，找不到就报错。再看 [Mac 打包脚本](https://github.com/loremipsum1077/NSD3Recomp/blob/v0.4.80/tools/release/make_release_macos.py#L298-L307)，它把两个仓库按各自的提交分别归档进 `src/recomp` 和 `src/decomp`，还写下两个版本号。这解释了为什么开发者克隆一个仓库不够，普通玩家拿发布包却不必自己拼两份源码。

还有第三道检查。在[启动入口](https://github.com/loremipsum1077/NSD3Recomp/blob/v0.4.80/src/host/main.cpp#L344-L395)，程序先看运行时资源目录是否存在、是否为空。没有数据就返回。即使通过了这一关，检查用的构建也可以只打印数据路径就正常退出。真正含有游戏代码的分支才调用 `nninitStartup()` 和 `nnMain()`。所以一张“程序退出码为 0”的终端截图，连进过主菜单都证明不了。

## 二、34,812 个函数，究竟比对了什么？

这个数字出自配套的 [NSDiablo3Decomp 进度表和判定规则](https://github.com/loremipsum1077/NSDiablo3Decomp/tree/624c42dd014cb44936dc5c04e66f253b1cbf7524#project-status)。作者手里有一条重要线索：Switch 早期卡带版 2.6.2 随附的调试信息保留了类型、符号和代码归属。后来更新到 2.7.7 时，这份调试文件已经不在了。早期版本提供了理解新版代码结构的线索。

项目报告 2.7.7 纳入统计的 **34,812 个函数全部符合其匹配规则**，对应原程序的 11,994,984 字节。另有 2,193 个 FMOD 和 SDK 运行时函数不在这个分母里。项目也接受一种边界情况：指令都匹配，剩余问题只有引用尚未解析。

这是一份很有价值的逐函数核对结果。它不能证明整个可执行文件逐字节相同，更不能把原始开发者的注释、工程历史、关卡素材和平台服务一起找回来。本文核对了上游的统计口径，没有从原始程序独立重做这三万多次比对。

## 三、为什么 Mac 能原生跑，显卡却还需要翻译？

[架构文档](https://github.com/loremipsum1077/NSD3Recomp/blob/v0.4.80/docs/ARCHITECTURE.md)把分界线画在游戏逻辑和主机接口之间。通用模拟器的目标是让许多原平台程序在另一台机器上工作。这个项目只服务一款游戏，可以拿还原出的 C/C++ 交给目标平台编译器，再逐项接管游戏实际调用的服务。

以刚才的闪电为例，有三条路要走：

- **规则**：技能是否命中、伤害怎么结算，由重新编译的游戏逻辑处理。Mac 的 CPU 执行面向本机编译的代码。
- **画面**：Switch 版附带的着色器是 GPU 机器码。负责画材质、特效的程序不能原样交给苹果 GPU。项目要把它们翻译、缓存，再由 Metal 创建渲染管线、绑定贴图、[提交绘制](https://github.com/loremipsum1077/NSD3Recomp/blob/v0.4.80/src/gfx/metal/nvn_metal.mm#L3198-L3241)。[启动阶段调查](https://github.com/loremipsum1077/NSD3Recomp/blob/v0.4.80/docs/SHADERS.md)就记录了 1,312 个不同程序，而且换地图还会遇到新的。
- **声音**：[声音适配层](https://github.com/loremipsum1077/NSD3Recomp/blob/v0.4.80/src/audio/fmod_host.cpp#L1-L21)针对游戏用到的 74 个 FMOD 底层接口编写软件混音器。爆炸声离角色多远、从哪边来、进屋以后混响怎么变，都要在新平台上重新处理。

这也是我最看重的工程成果。开发者把庞大的游戏规则留在原来的接口之上，把必须重做的东西压到接口之下。但换一款游戏，遇到的图形指令、文件格式和系统调用都会变化。它离“把任意主机游戏扔进去，自动生成 Mac 版”还很远。

## 四、为什么 PS4 版的素材可以给 Switch 版逻辑用？

一个很好的例子就在 [v0.4.80 的发布说明](https://github.com/loremipsum1077/NSD3Recomp/releases/tag/v0.4.80)。拥有两个版本的玩家，可以保留从 Switch 版建立的游戏，额外选用自己 PS4 版里的大贴图、1080p 过场、5.1 声音和字体。原先的游戏不用重新编译，资源包也可以撤掉。

这和只持有 PS4 版时的路径不同。后者要把 PS4 文件整理成这套游戏代码能读取的布局。两条路径都没有把 PS4 的 CPU 程序交给 Mac 直接执行。**装备怎么算属性、装备表面画得多精细，是可以分开处理的。** 画质包能单独增减，比一句“支持两种主机”更能说明这套移植的结构。

## 五、到底能玩到哪里？

我会把证据分成三档：

| 证据 | 能得出的结论 |
|---|---|
| [这次发布的测试记录](https://github.com/loremipsum1077/NSD3Recomp/releases/tag/v0.4.80) | 作者用该版源码在 Windows 构建，分别使用 PS4 和 Switch 数据，加载英雄并在第五幕战斗。没有覆盖本次发布包的全新安装、Mac 或各类合作模式。 |
| [项目长期状态](https://github.com/loremipsum1077/NSD3Recomp/blob/v0.4.80/README.md#status) | 作者报告冒险模式、秘境、存档和声音能工作，也明确说各幕结尾、首领、大秘境和 DLC 没有逐项验完。 |
| [Mac 渲染实现](https://github.com/loremipsum1077/NSD3Recomp/blob/v0.4.80/CMakeLists.txt#L152-L178)和发布资产 | 有 Apple Silicon 原生目标，默认走 Metal，另设用于测试的 MoltenVK 选项。能下载 Mac 包，不等于这一版在你的机器上已经通过验收。 |

连本版修的一个崩溃也很有代表性。某个特效的位置无效，程序在查询地面时可能崩溃。作者加了处理，丢弃这个特效并写日志，同时在说明里坦承还不知道错误坐标从何而来。玩家可以继续战斗，工程师仍然欠一个根因。

对 Mac mini 用户，先看[安装要求](https://github.com/loremipsum1077/NSD3Recomp/blob/v0.4.80/docs/INSTALL.md)：Apple Silicon、macOS 14 或以上、Apple 命令行工具，以及自己持有的受支持 Switch 或 PS4 版本。已有 PC 版账号不等于具备这里需要的输入。这次只检查公开代码与发布记录，没有加载游戏副本、编译成品或实测帧率。

我的结论是：**如果只下载你发的这个仓库，东西不全；如果问这个移植有没有越过技术演示阶段，已有相当具体的证据。** 接下来我最想看的，是同一个角色在 Mac 上跨地图、打完首领、存档退出，升级版本后还能继续玩。那条测试记录，比进度条上再多一位小数有用得多。
