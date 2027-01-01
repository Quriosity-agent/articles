---
source: https://x.com/CY160909/status/2138864739199361139
project: https://github.com/RyensX/UnrealFabAssistant
revision: bb433695fb9762a9ac9d61c62796dd63ca1a6d5b
date: 2027-01-01
---

# Fab 一键领完免费素材？UnrealFabAssistant 为什么漏了第四页

[English](2027-01-01-unreal-fab-assistant-en.md) · 2027 年 1 月 1 日 · [@CY160909 原帖](https://x.com/CY160909/status/2138864739199361139) · [RyensX / UnrealFabAssistant](https://github.com/RyensX/UnrealFabAssistant) · [本次检查的代码版本](https://github.com/RyensX/UnrealFabAssistant/tree/bb433695fb9762a9ac9d61c62796dd63ca1a6d5b)

我给 UnrealFabAssistant 准备了四页商品。前三页的东西账号都有了，第四页有一套还没领的免费屋顶。点下 `Start work`，程序很快显示：**All done! 0 items added.**

屋顶还在第四页。程序根本没翻过去。

换成面板上的另一个按钮，给它相同的四页测试数据，结果变成了新增一件。两个结果都符合代码的设计。问题在于，看到“完成”两个字的人，很容易以为自己已经扫完了整个商店。

![在离线 Chromium 中加载仓库原版面板，可见常规模式和 Quixel Megascans 专用模式](imgs/unreal-fab-assistant/panel.png)

*这三张截图出自本地离线测试。真实的是仓库里的面板和执行逻辑，虚构的是商品、账号状态和服务器回复。没有登录 Fab，没有领取或下载任何资产，也没有测线上成功率。*

## 先弄清楚，它替你省了哪一次点击

[上一篇](../2026-12-31/2026-12-31-quixel-megascans-free.md)聊过一块原始压缩包达 294.23 MB 的 Quixel 水泥瓦。今天把它加入账号，下个月做屋顶近景才下载，完全可以。根据 [Fab 官方文档](https://dev.epicgames.com/documentation/fab/purchasing-and-downloading-assets-in-fab)，免费商品有两个不同的操作：

| 操作 | 你实际得到什么 |
|---|---|
| Add to My Library | 登录后按适用条款把商品加入账号库，之后可在库里查找 |
| Download | 选择具体文件格式，下载到本机。部分 UE 格式要通过启动器或编辑器集成获取 |

UnrealFabAssistant 做的是第一件事。它用已登录页面的账号状态，查看哪些商品尚未入库，再为其中有零价报价的商品提交请求。**它不会把模型、贴图和引擎工程批量搬到硬盘上。** 脚本要读取目录和商品信息，仍会有网络流量；账号里能看到某件资产，也不等于手里有一份能离线打开的备份。

对准备开工的美术团队，两类免费商品的优先级不同。[Quixel 的公告](https://quixel.com/news/update-megascans-are-going-free-again)说 Megascans 全库已在 Fab 恢复免费。[Fab 的限时免费活动](https://www.unrealengine.com/fabfreecontent)则每两周轮换一批平常收费的商品。赶时间时，我会先看当期活动的截止日。普通目录中按创建日期排列的最新商品，不一定就是今天刚降到零元的商品。

## 第四页为什么消失了？

看[搜索范围](https://github.com/RyensX/UnrealFabAssistant/blob/bb433695fb9762a9ac9d61c62796dd63ca1a6d5b/run.js#L151-L164)，常规按钮分别查询 Unreal Engine、Unity、UEFN 和 Quixel。前三组免费结果按商品创建时间倒排，Quixel 使用另一种排序。专用按钮则只查名为 Quixel Megascans 的卖家，范围更窄。

关键在[翻页条件](https://github.com/RyensX/UnrealFabAssistant/blob/bb433695fb9762a9ac9d61c62796dd63ca1a6d5b/run.js#L166-L221)。每读一页，脚本比较处理前后的成功计数。没有增加，连续未新增页数就加一；有任何一件成功，计数归零。常规快速模式下，**同一分类连续三页没有成功入库，就结束这个分类，转去下一个**。它不要求这三页真的没有商品。

| 离线用例 | 目标列表实际访问页 | 第四页屋顶 | 面板新增 |
|---|---|---|---:|
| 常规按钮，默认快速模式 | 1、2、3 | 没有看见 | 0 |
| Megascans 专用按钮 | 1、2、3、4 | 找到零价报价，模拟提交成功 | 1 |

![常规模式的结束画面，最后一组 Quixel 查询结束，汇总为零](imgs/unreal-fab-assistant/regular.png)

*常规模式把四页测试数据放在 UE 分类，其余三个入口返回空列表。画面底部是所有分类的汇总，完整翻页记录见文末 JSON。*

![专用模式读到第四页的 Fixture roof 后计为新增一件](imgs/unreal-fab-assistant/seller.png)

*专用模式收到相同的四页数据。第四页的 Fixture: roof 是虚构商品，面板上的每分钟速度来自本地模拟，不能当作商城吞吐量。*

专用模式忽略“三页”条件，正常情况下沿着下一页标记继续查，直到卖家列表结束。请求失败或翻页标记重复仍可能中断。不该从这张图推断，专用按钮能补齐其他卖家的限时免费商品。

这里有个反直觉的地方：老用户的账号越齐，最近几页越可能全都领过。早停机制原本是为了省掉重复检查，偏偏也容易错过一件上架很久、今天才参加活动的资产。这个实验验证了**漏领如何发生**，并没有测出线上漏领比例。

## 一次“成功”究竟算什么？

第三项测试把五件商品放到一页，检查[报价筛选](https://github.com/RyensX/UnrealFabAssistant/blob/bb433695fb9762a9ac9d61c62796dd63ca1a6d5b/run.js#L92-L127)和[成功计数](https://github.com/RyensX/UnrealFabAssistant/blob/bb433695fb9762a9ac9d61c62796dd63ca1a6d5b/run.js#L180-L210)。我让模拟商店对两次提交给出不同的回复。

| 模拟商品 | 程序的选择 |
|---|---|
| 已入库 | 跳过，保留原有许可 |
| 只有收费报价 | 查看详情后跳过 |
| Personal 与 Professional 都免费 | 优先选 Professional，模拟返回 HTTP 204，计一件 |
| 查不到账号是否已拥有 | 记录错误，不提交 |
| 有零价报价，模拟返回 HTTP 200 | 已提交，但脚本认为回复不符合预期，不计入成功 |

后两行解释了为什么不能只盯着新增数。**没有提交、提交后未收到预期回复、确实已经拥有**，都可能给计数器贡献一个零。HTTP 200 是为了检验代码分支特意构造的回复，不能据此声称线上 Fab 会这样返回。重要素材应回到 My Library 逐件查。

Professional 这个名字也容易让人误会。[Fab 标准许可摘要](https://www.fab.com/eula)说明，Personal 与 Professional 两档授予的使用权范围相同。普通标准许可允许按条款将资产用于作品，不允许把单独的资产原样转售或免费再分发。具体还要看商品实际采用的许可。[GPL-3.0](https://github.com/RyensX/UnrealFabAssistant/blob/bb433695fb9762a9ac9d61c62796dd63ca1a6d5b/LICENSE)约束的是这个脚本，不是它帮你加入库的素材。

## 右上角的叉，关掉的是面板

第四项测试里，我让脚本发出第一次目录查询，趁模拟服务器还没返回商品列表，点击右上角的叉。面板消失后，测试才把屋顶交给脚本。随后仍然记录到一次模拟入库请求，结果文件里这一笔的 `afterClose` 是 `true`。

原因在[关闭按钮的处理函数](https://github.com/RyensX/UnrealFabAssistant/blob/bb433695fb9762a9ac9d61c62796dd63ca1a6d5b/tampermonkey.js#L120-L124)：它清理刷新计时器、移除界面，没有把“停止”传给扫描任务。**界面消失不等于任务取消，更不能撤回已经提交的操作。**

另一个值得检查的地方是[启动按钮](https://github.com/RyensX/UnrealFabAssistant/blob/bb433695fb9762a9ac9d61c62796dd63ca1a6d5b/tampermonkey.js#L182-L206)。用户点击后，面板会从 GitHub 的 `main` 分支取回当时的 `run.js`，放到页面里运行。今天读过的代码，不保证就是下次点击时执行的版本。本次测试把两份文件都固定到同一次提交，并校验了文件摘要。

[Fab 服务条款第 1.8 节](https://www.fab.com/terms-of-service)对访问接口和特定用途的自动化抓取作出限制。我没有找到 Epic 对该第三方批量工具的明确授权，也没有依据断言运行一次就会封号。对绑定了团队资产的正式账号，我会用官方页面核对当期商品，不把这个脚本设成无人值守的定时任务。

## 我会给项目留下一张什么表？

如果明天要做一条雨夜老街，我会先准备三行：屋檐近景的瓦片、远景屋顶的平铺材质、墙角渗水的贴花。每行记商品链接、领取账号、许可、可用格式和预定镜头。真正进场景前，选一份代表性文件下载，检查比例、贴图通道和导入版本。

这样，即使一个月后换了剪辑师，他也知道哪块瓦能用、从谁的账号取、在哪个镜头试过。相比面板上的几千条新增记录，这三行更能回答开工当天的问题。

**复核资料：** [离线测试脚本](sources/unreal-fab-assistant/check.cjs) · [四项原始记录](sources/unreal-fab-assistant/results.json)。使用 Node.js 22、Playwright 1.60.0 和 Chromium。将本地固定版本的仓库目录传给 `node check.cjs /path/to/UnrealFabAssistant`。测试创建独立离线上下文，商品与回复全部由内存数据提供，不需要浏览器账号。
