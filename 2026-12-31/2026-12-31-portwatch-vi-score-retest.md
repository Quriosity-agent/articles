---
source: https://portwatch-vi.xyz/
date: 2026-12-31
snapshot: 2026-12-31T08:37:28.980Z
---

# 再看 PortWatch VI：同一组《GTA VI》数据，为什么能从 94.8 分变成 98.6 分？

[English](2026-12-31-portwatch-vi-score-retest-en.md) · 2026 年 12 月 31 日 · [PortWatch VI](https://portwatch-vi.xyz/) · [上一次测试](../2026-12-13/2026-12-13-portwatch-vi.md)

不改游戏代码，不换显卡，甚至不让玩家再跑一遍，我就把《GTA VI》社区移植项目 PengVIn 的分数从 **94.8** 变成了 **98.6**。我只换了 PortWatch VI 的计分函数。

这也解释了为什么不能把两次首页截图排在一起，就说 PC 移植又完成了 4.8%。[12 月 13 日的榜首](../2026-12-13/sources/portwatch-vi/lab-snapshot.json)是关掉光追的 vodka，得了 93.8 分。18 天后，榜首换成了开着光追的 PengVIn，连裁判手里的计分表也换了。

![PortWatch VI 首页：PengVIn 以 98.6% 领跑，最高里程碑仍是 Playable，1,640 名测试者，9 个项目上榜](imgs/portwatch-vi-score-retest/overall.png)

*PortWatch VI 是追踪《GTA VI》非官方 PC 移植和模拟项目的社区网站。首页放大的是符合条件的第一名，不是官方 PC 版的开发进度。本文核查了 12 月 31 日 08:37 UTC 的[数据快照](sources/portwatch-vi-score-retest/lab-snapshot.json)，实际切换了网页筛选并运行了新旧计分函数，没有运行游戏。*

## 同一份成绩单，差了 3.8 分

我先拿旧文章保存的 vodka 数据跑了一遍[旧版函数](https://github.com/4lwayz/portwatch-vi/blob/2b6902b9cc61077f0736109d11716fbbd572b22f/assets/js/lab-engine.js#L74-L138)，得到原来的 93.8。然后把今天的 PengVIn 数据分别交给旧版和[网站实际加载的新版](https://portwatch-vi.xyz/assets/js/lab-engine.js?v=4d6343b3)。两次输入相同：已能操作角色，39.3 fps，画面还原度 96%，显存 13.2 GB，系统内存 10 GB。

| 计分项 | 旧公式 | 新公式 |
| --- | ---: | ---: |
| 从启动到能操作角色 | 30 | 30 |
| 帧率 | 28 | 35 |
| 画面还原度 | 28 × 0.96 = 26.88 | 35 × 0.96 = 33.60 |
| 显存和内存 | 14 × 0.706 = 9.884 | 不计分 |
| **显示总分** | **94.8** | **98.6** |

关键是那 13.2 GB 显存。按旧表，12 GB 拿这一项的 60%，16 GB 拿 30%，13.2 GB 落在 51%。系统内存 10 GB 够拿满分。两项按六四开合并，得到 0.6 × 0.51 + 0.4 × 1 = 0.706。12 月 29 日，网站把这 14 分平分给帧率和画面。**一台电脑可能仍然缺显存，排行榜却不再因此扣分。**

这次对照只隔离了公式的影响。94.8 是今天的数据按旧公式算出来的，不能把它当成 PengVIn 过去的真实排名，也不能拿 4.8 减去 3.8，把剩下的 1 分算成技术进步。榜首项目、光追设置和样本都变了。

我还给新版 `labScore` 试了几组假设值。还原度固定在 96%，输入 30、39.3 或 60 fps，返回的都是 **98.6**。帧率基础分在 30 fps 就拿满，超过 60 fps 才有额外奖励。输入 70 fps、90% 还原度，结果是 **107 分**，里程碑却仍然是 `playable`。奖励可以把总分推过 100，不能替画面拿到缺的分数，更不能证明剧情能通关。

## 点了 NVIDIA，为什么还是 286 人？

更容易影响玩家判断的，是排行榜上方那排显卡按钮。我在 [Series X 榜单](https://portwatch-vi.xyz/#race)选了 NVIDIA，PengVIn 卡片显示 286 人、39.3 fps、98.6 分。三个数跟不筛选时完全一样。

![NVIDIA 筛选已选中，PengVIn 卡片仍显示 286 人、39.3 fps、画面还原度 96%](imgs/portwatch-vi-score-retest/NVIDIA.png)

换成 AMD，卡片变成了 265 人、40 fps、99 分。

![AMD 筛选已选中，PengVIn 显示 265 人、40 fps、画面还原度 97%](imgs/portwatch-vi-score-retest/AMD.png)

看起来两家显卡只差 0.7 fps。问题是，这两张图里一张用的是全体样本，另一张才是分组成绩。

[页面代码](https://portwatch-vi.xyz/assets/js/app.js?v=4d6343b3)把这件事分成两步。先用 `labRunsOn` 决定一个项目能不能出现在你选的列表里，再用 `filteredView` 找对应的分组成绩。假如同时选了显卡和系统，它先找组合，再找显卡，再找系统，最后才退回全体。只选 NVIDIA 时，如果没有这一组的完整成绩，它就保留全体数据。

翻开[公开数据](https://portwatch-vi.xyz/data/community.json)，PengVIn 的 `byVendor` 里有 29 份 NVIDIA、274 份 AMD 性能报告。但 `filters` 里只有 AMD、Windows、Linux 和两个 AMD 组合，没有 NVIDIA。按[汇总规则](https://portwatch-vi.xyz/assets/js/lab-engine.js?v=4d6343b3)，足够显示一个硬件标签，不等于能独立评定这个分组的帧率和画面。汇总表没有告诉我们 NVIDIA 具体卡在哪一步。

这里还有三种不同的帧率：

- **39.3 fps** 是参加统计的玩家在各自电脑上报告的帧率中位数，也是新版计分用的数。
- **38.2 fps** 是网站折算到参考电脑后的估值，保存在 `refFps`。旧评分用这类数值。这里两者都超过 30，换回 38.2 跑旧公式，结果仍是 94.8。
- **28.7 fps** 是 `byVendor.NVIDIA.fps`，经过硬件校正和加权，用于判断品牌支持情况。它也不是 NVIDIA 玩家原始帧率的中位数。

所以，**两次点击不能告诉你同价位的两张卡谁更快**。要回答后一个问题，得把版本、场景、处理器和画质都固定下来。

## 99 分为什么上不了榜？

同一份数据里，WingVIn 有 33.3 fps、97% 还原度，得了 99 分。它只有 **18 名测试者、19 份报告**。主榜门槛是 25 名测试者，还要计分项齐全、没有触发异常集中提交的复核条件。首页选的是有资格上榜的最高分。前任榜首 vodka 则已标为 `retired`，别把它和 `vodka-continued` 当成同一行历史记录。

全站报告数也从 9,001 变成了 2,577。当前规则只统计最近 14 天内仍有效的报告，12 月 16 日起关闭光追的旧结果不再计分。两次快照相隔 18 天，第一批报告早已过期。仅凭汇总，拆不出多少是规则变化、多少是参与度变化。

## 我更看好那张没有排名的表

切到 Series S，分数消失了。PengVIn 显示 33 fps，旁边写着两名测试者。不能拿这两个人和 Series X 下的 286 人一比，就说降低分辨率反而更慢。

![Series S 页面不排名，PengVIn 只有两名测试者，显示 33 fps](imgs/portwatch-vi-score-retest/series-s.png)

真正值得跟进的是[站方 12 月 31 日的公告](https://portwatch-vi.xyz/data/pinned.json)。站方说报告提交流程已改用 VIrage，同时提醒部分项目还没适配。这不意味着当前两周窗口里每份旧报告都按新流程跑过。

按 [VIrage 1.1.0 测试规范](https://github.com/VIrage-bench/VIrage/blob/v1.1.0/docs/portwatch.md)，Series X 从 1440p 放大到 4K，两类光追阴影都是 Ultra；Series S 从 720p 放大到 1080p，阴影用 Low。两档都关闭帧生成和动态模糊。测试沿同一条参考路线跑七轮，每轮先预热再测量。报告能记录平均帧率、最慢 1% 帧的表现和第 99 百分位帧时间。

我最喜欢的是规范对失败的处理：假如前六轮合格，最后一轮在 **220 公里/小时** 的高速场景里失败，允许逐个验证并保留前六轮，但第七轮必须写明失败。

想象你在城里步行很顺，一开快车过桥就卡住。对你而言，最有用的消息是下一版能否在同一座桥、同样的速度下跑过去。**那条失败记录，比进度条从 98.6 跳到 99 更值得追。**
