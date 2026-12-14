# 想找《Dota 2》或《英雄联盟》那样的开源 MOBA？我让十个机器人打了两局

[English](2026-12-15-open-source-moba-en.md) · 2026 年 12 月 15 日 · [浏览器试玩](https://claudeoflegends.com/) · [主项目源码](https://github.com/killian01/claude-of-legends)

第 22,763 个逻辑步，0 队的主堡从场上消失，1 队的主堡还剩 3,000 点生命。把随机种子还原成 42，再让十个机器人打一次，胜方、结束时刻和主堡余血都一样。两局都没开浏览器，也没画一帧画面。

这就是我会把 **Claude of Legends** 放在第一位的理由。想找一款有《Dota 2》或《英雄联盟》那种三路推塔节奏的开源游戏，最有用的检验是：拿掉画面以后，兵线会不会自己往前走，队伍能不能打出胜负？

![Star Orchard 中路广场的团战，画面下方是技能和装备，右下角是小地图](imgs/open-source-moba/match.webp)

*画面来自[上游项目的实机截图](https://github.com/killian01/claude-of-legends/blob/3a67f0e349db78409646501f4ef48319ab0acb00/docs/screenshots/match.webp)，不是本次无画面对局的录像。*

## 四个仓库，四种用途

| 你想做什么 | 从哪个仓库开始 | 先了解的限制 |
| --- | --- | --- |
| 玩一局三路 5v5，或者自己写机器人 | [Claude of Legends](https://github.com/killian01/claude-of-legends)，TypeScript + Three.js | 代码用 MIT，模型和美术另见 [CREDITS](https://github.com/killian01/claude-of-legends/blob/3a67f0e349db78409646501f4ef48319ab0acb00/CREDITS.md) |
| 研究 Unity 联机、回滚和技能编辑器 | [NKGMobaBasedOnET](https://github.com/wqaetly/NKGMobaBasedOnET)，Unity + C# + ET | [MIT 代码](https://github.com/wqaetly/NKGMobaBasedOnET/blob/HEAD/LICENSE)，文档指定 Unity 2020.3.12 LTS、服务端 .NET Core 3.1 |
| 做第三人称 3D 对战原型 | [Tartarus Arena](https://github.com/BartekZawadzki/TartarusArena)，Unreal Engine 5.8 + C++ | 自有代码为 MIT；展示用的 Paragon 角色、场景和动画不随仓库分发 |
| 读一款上线过的商业 MOBA 的战斗代码 | [Prime World](https://github.com/nival/Prime-World)，Nival 自研引擎，主要是 C++ | 只公开了战斗部分，采用[限制商用的专门许可](https://github.com/nival/Prime-World/blob/main/LICENSE.md)，不算通用开源底座 |

这里没有《Dota 2》或《英雄联盟》本身的源码。前三个项目提供可研究的开源代码，第四个是对照：能在 GitHub 上看到代码，不等于可以把整款游戏拿去发行。

## 想先玩，直接进浏览器

[Claude of Legends](https://github.com/killian01/claude-of-legends#quick-start) 提供 11 名英雄、上中下三路、野区、视野迷雾、装备商店和中立目标。小兵推到塔下，队伍才有机会拔塔、继续深入，最终拆掉敌方的 Sanctum（主堡）。想自己试手感，进[官网](https://claudeoflegends.com/)选人机练习就行。项目还提供在线队列和好友房，这次没有实测公网匹配。

想在本机开画面，按项目说明准备 Node.js 22 或更新版本和 pnpm。在仓库根目录运行 `pnpm install`、`pnpm dev`，打开 `http://localhost:5173`。本地人机局不用另开对战服务器；联机再开一个终端运行 `pnpm server`，默认端口是 8787。

## 一座塔被拆掉，谁说了算？

这个项目里，Three.js 负责把战场画出来。[TypeScript 对局核心](https://github.com/killian01/claude-of-legends/blob/3a67f0e349db78409646501f4ef48319ab0acb00/src/sim/sim.ts)每秒推进 20 个固定逻辑步，处理移动、攻击和建筑死亡。在线对战由服务器裁定结果。换句话说，客户端播到哪一帧爆炸动画，并不决定哪一队赢。

连机器人能看见什么也有明确边界。[策略接口](https://github.com/killian01/claude-of-legends/blob/3a67f0e349db78409646501f4ef48319ab0acb00/src/sim/policy.ts)把己方视野内的观察和随机数源交给机器人，让它返回动作。写一个“兵线进塔再进攻”的策略，不需要改动渲染器，也不应该偷看草丛里尚未暴露的敌方英雄。

![项目的 Academy 机器人编辑页，可设置出装并安排练习赛](imgs/open-source-moba/academy-wave.png)

*上游的 [Academy 界面](https://github.com/killian01/claude-of-legends/blob/3a67f0e349db78409646501f4ef48319ab0acb00/docs/screenshots/academy-wave.png)。可以先改机器人的出装，对照比赛结果，再决定是否需要改决策逻辑。*

## 复现这两局

我在[版本 3a67f0e](https://github.com/killian01/claude-of-legends/tree/3a67f0e349db78409646501f4ef48319ab0acb00) 用 Bun 1.4.4 直接调用模拟核心。每队用项目自带的 [houseSeats](https://github.com/killian01/claude-of-legends/blob/3a67f0e349db78409646501f4ef48319ab0acb00/src/sim/content/bots/house.ts) 分配五名英雄、分路和打法，再把机器人接到对应席位。下面是实际测试脚本，在仓库根目录作为 TypeScript 运行两次即可。72,000 步是我加的超时上限，不是游戏规则。

```ts
import {Sim} from "./src/sim/sim";
import {houseSeats} from "./src/sim/content/bots/house";
import {attachBot} from "./src/sim/content/bots";
const s = new Sim(42);
for (const team of [0,1]) {
  for (const p of houseSeats([],s.rng)) {
    const u = s.addChampion(team,undefined,p.championId);
    s.seatLanes(u.id,[p.lane]);
    attachBot(s,u.id,p.bot);
  }
}
while (s.winner === null && s.tickCount < 72000) s.tick();
console.log(s.winner,s.tickCount,s.time);
console.log([...s.units.values()].filter(u=>u.kind==="sanctum").map(u=>[u.team,u.hp]));
```

两次都是 1 队获胜，第 22,763 步结束，折合**游戏内 18 分 58.15 秒**。这不是电脑花了近 19 分钟，也不是两组独立样本。它验证了这套配置能跑到胜负结算，并且相同种子下这几个关键结果可重复。它没有验证英雄平衡、十人联网或断线重连。

下一步更有意思的实验是只改一个决策：打野什么时候放弃刷野，去救中塔？固定双方阵容和种子，记录中塔倒下的时间、打野损失的经济与最终胜负，再换一批种子、交换阵营。项目还提供[无画面训练接口](https://github.com/killian01/claude-of-legends/blob/3a67f0e349db78409646501f4ef48319ab0acb00/headless/README.md)，外部程序可以接管一个席位，不必每次启动 3D 客户端。

## 什么情况下该选另外三个？

**想知道技能为什么会“打中了又退回去”，看 NKGMobaBasedOnET。** 客户端为了手感先预测，服务器确认的状态如果不同，就需要回滚并重算。[这个项目](https://github.com/wqaetly/NKGMobaBasedOnET)把预测回滚、客户端和服务端共用的技能行为树、Unity 可视化编辑器放在了一起。研究一个技能从按键到最终结算，比直接搬整套旧工具链更合适。

**想把镜头架到英雄身后，看 Tartarus Arena。** 它的 Conquest 模式有三路、塔、兵营类建筑、野区和主堡，支持机器人和局域网。先读[素材接入说明](https://github.com/BartekZawadzki/TartarusArena/blob/HEAD/docs/USING-PARAGON-ASSETS.md)：预告片里的角色不是克隆仓库后自动到手的资源。预算里要单算素材获取、导入和替换的工作。

**想看商业项目怎么分层，看 Prime World。** 它把城堡经营和战斗分开。公开仓库里的 `pw` 是战斗代码，`pw_publish` 包含编译好的战斗客户端和编辑工具。拿它对照小型项目，最值得看的是开发者怎样让策划调整战斗数据，不必每改一个数值就重写规则。

如果只留一个周末，我会先从浏览器版改一条机器人决策。能拿同一批对局比较改动前后，比先做十个新英雄更快看出这款 MOBA 到底哪里好玩。
