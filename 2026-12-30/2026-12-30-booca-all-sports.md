---
source: https://x.com/menrva33/status/2138226255048667557
repository: https://github.com/marcohildebrandmh-ops/booca-all-sports
revision: ba802ff80134aa35f25e3bfe1dfa1e1530120cfe
demo: https://booca.org/app/index.html
date: 2026-12-30
---

# Booca 的 1,928 个动作：头球通过了检查，为什么肌肉数据还是黄灯？

[English](2026-12-30-booca-all-sports-en.md) · 2026 年 12 月 30 日 · [Marco 的原帖](https://x.com/menrva33/status/2138226255048667557) · [在线体验](https://booca.org/app/index.html) · [GitHub](https://github.com/marcohildebrandmh-ops/booca-all-sports) · [动作图库](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/gallery/README.md)

让一个角色起跳顶球，再把镜头放慢。最容易穿帮的是球已经飞走，额头才赶到。Booca All Sports 给这个动作填了个很精确的数：**触球时刻 1.233 秒**。我想知道，这个数跟导出的动画对不对得上。

![Booca 动作图库里的头球：助跑、起跳、顶球、落地](imgs/booca-all-sports/kopfball.webp)

查到同一条头球的两份记录，答案有点意外。[足球导出包](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/export/fussball.clips.json)给 `kopfball` 标了 `geprueft: true`，表示动作通过了项目检查。在[应用的数据表](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/app/a/daten.json)里，肌肉数据却亮黄灯。作者在备注里解释：参考研究里是单脚起跳，这段动画用的是双脚，不能直接照搬。

要把它用到游戏或者影视里，我得分开验三件事：球和人有没有对上，肌肉颜色从哪来，换成自己的角色之后还有多少东西能保留。

## 把 1.233 秒放回时间轴

我取了仓库的 [`ba802ff8` 版本](https://github.com/marcohildebrandmh-ops/booca-all-sports/tree/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe)，用 Three.js 读取 [`fussball.glb`](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/export/fussball.glb)。文件里有 22 根骨骼和 231 条动画，名称和清单能逐项对上。没有球员表面网格，球的坐标也不在人物骨架上，要从配套 JSON 里取。

这段头球长 2.4 秒。球每秒采样 60 次，连首尾共 145 个位置。我把人物动画推进到每一个采样时刻，取出 `Head` 骨骼原点的世界坐标，计算它到球心的直线距离。下面是最近的那一瞬间和它前后各一拍。

| 采样序号，从 0 开始 | 时间 | 球心的前后坐标 Z | 球心到头部骨骼原点 |
| ---: | ---: | ---: | ---: |
| 73 | 1.2167 秒 | 0.692 米 | 53.64 厘米 |
| **74** | **1.2333 秒** | **0.509 米** | **24.14 厘米** |
| 75 | 1.2500 秒 | 0.759 米 | 37.89 厘米 |

在序号 74 处，距离最短，球的 Z 坐标也从减小转为增大。**动作、球路和触球标记在时间上对上了。** 24.14 厘米量到的是骨骼原点，不能解释成额头和球皮之间隔了这么远。要检查有没有真的撞上，得给骨架装上目标角色的头，量球面到额头表面的距离。

真正让我想改制作流程的是下一步。把同一段动作放在 **24 帧/秒** 的时间线上，从零开始，第 29 帧在 1.2083 秒，第 30 帧在 1.2500 秒。按相邻球坐标线性插值，两帧量到的距离分别是 **69.07 厘米和 37.89 厘米**。如果只看这两张瞬时画面，刚好错过最近的那一下。

我会先把球和人作为一组，整体往后挪 **1/60 秒**，让最近点落在第 30 帧，再决定要不要修姿势。单独挪球，反而会破坏原来对好的时间关系。

<details>
<summary>复算：用 Three.js 在本地读骨架和球路</summary>

在一个空目录下放入仓库的 [export 目录](https://github.com/marcohildebrandmh-ops/booca-all-sports/tree/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/export)，安装 `three@0.180.0`。以下代码按 Node.js ES 模块运行，不需要启动网页。输出依次是最近点索引、时间、最近距离和两帧的距离，单位为秒和米。

```js
import { readFileSync } from "node:fs";
import { AnimationMixer, LoopOnce, Vector3 } from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";

const meta = JSON.parse(readFileSync("export/fussball.clips.json", "utf8"));
const shot = meta.clips.find(c => c.key === "kopfball");
const bytes = Uint8Array.from(readFileSync("export/fussball.glb"));
const { scene, animations } = await new GLTFLoader().parseAsync(bytes.buffer, "");
const clip = animations.find(c => c.name === shot.name);
const mixer = new AnimationMixer(scene);
const action = mixer.clipAction(clip).setLoop(LoopOnce, 1);
action.clampWhenFinished = true;
action.play();

const head = scene.getObjectByName("Head");
function distance(t) {
  mixer.setTime(t);
  const i = t * shot.ball_fps, j = Math.floor(i);
  const ball = new Vector3(...shot.ball[j]);
  ball.lerp(new Vector3(...(shot.ball[j + 1] ?? shot.ball[j])), i - j);
  return head.getWorldPosition(new Vector3()).distanceTo(ball);
}
const gaps = shot.ball.map((_, i) => distance(i / shot.ball_fps));
const k = gaps.indexOf(Math.min(...gaps));
console.log(k, k / shot.ball_fps, gaps[k], distance(29 / 24), distance(30 / 24));
```

</details>

## 1,678 项运动，为什么仓库只写 414 项？

[Marco](https://x.com/menrva33/status/2138226255048667557) 最初只是想给自己的激流游戏做一个划桨动作。五天后，他发布的清单里已经有 1,678 个运动及变体。这里的计数单位很重要。

我在 `daten.json` 里数到 **1,928 个不同的动作编号、414 个不同的运动分类**。另有 1,264 个名称指向相同或相近的动作。例如[相似动作表](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/app/js/aehnlich.js)把沙滩篮球和步行篮球都指向一组已有的篮球动作。搜得到这个名字，不表示制作组为它单独录了一套动作。

![一名球员挑射，另一名球员迎上来防守。两个人需要共用同一时间轴和坐标系](imgs/booca-all-sports/fx_lupfer.webp)

足球包又用了另一种计数。231 条动画中有 110 条组成 **55 对双人动作**，另有 121 条单人片段。上图的 `fx_lupfer` 和 `fx_lupfer_b` 是同一次挑射里的两个人。按[导出说明](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/export/README.md)，两人要共用时间轴和坐标系。如果导入时把两人的起点都归零，动作各自再流畅，攻守距离也没了。

还有个接数据时容易踩的坑：同名的转身跳跃庆祝动作，应用里叫 `ju_siu`，导出包里叫 `ju_dre`。两边的标题和描述一致，程序按编号硬连却会漏掉这一条。

按数据表的制作方式再数一遍，1,743 条标为重建，167 条混合，18 条标为录制。混合动作也可能用到动捕。**这是一套可以检索、拆开和修改的动作库，不是 1,928 段真人动捕。**

## 深蹲亮了绿灯，哪些肌肉真的量过？

![Booca 深蹲示例。注意下降、低点和起身时大腿颜色的变化](imgs/booca-all-sports/kniebeuge.webp)

盯着上图的大腿看。下蹲时股四头肌逐渐变色，起身时又变了一次。画面是连贯的，背后的证据却一段一段分得很清楚。

[模型制作说明](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/README.md#how-the-figure-was-made)里有两副身体。一副负责给你看：作者用生成的参考图做出初始三维模型，在男性模型的 38,755 个顶点上标出左右各 25 个肌群，骨架扩展到 66 个关节，再把关节和肌肉分区迁到女性模型。另一副身体有 416 块肌肉，是跑在 MuJoCo 里的 MyoFullBody。作者让它模仿动作，用来估算缺少测量的数据，再拿研究结果校准。仓库带的是结果，不是这套模拟器。

浏览器播放时，[着色代码](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/app/js/figur.js#L133-L141)在相邻阶段的 50 个左右侧数值之间平滑过渡。暂停在任意一帧都能看见颜色，不代表这一帧有肌电记录。

按[项目的分级函数](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/studio/motion.py#L68-L78)统计基础版本，1,928 条里有 **90 条 Verified（4.67%）、487 条 Partly backed、1,351 条 Calculated**。[切到女性模型](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/app/js/stand.js#L8-L16)时，缺少女性受试者证据的动作还可能降级。

深蹲 `kniebeuge` 属于那 90 条。把四个阶段和 25 个肌群交叉，得到 100 个格子，每格是一对左右值。只有 6 格列入直接测量：下蹲和起身两个阶段，各有股四头肌、大腿后侧肌群和脊柱伸肌。另有 11 格列入部分支持，剩余 83 格不在这两张清单里。单看股四头肌就能发现差别：

| 阶段 | 文件里的左右值 | 该格的依据 |
| --- | ---: | --- |
| 下降 | 43 / 43 | 直接测量 |
| 最低点 | 68 / 68 | 部分支持 |
| 起身 | 75 / 75 | 直接测量 |
| 站直 | 18 / 18 | 未列入上述两类 |

所以，绿灯也不能替每一格数据背书。这里列出的是这个示例的显示值，不能拿来判断某个人该练到什么强度。项目的[使用说明与限制](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/DISCLAIMER.md)也专门提醒了这一点。

![Booca 的射门角度对照界面，展示的是射门而非头球](imgs/booca-all-sports/angles.jpg)

关节角度又是另一份成绩单。上图是射门，界面显示 10 项里有 10 项落在参考范围内。翻开[角度表](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/app/a/winkel.json)，整个库只有 65 个动作列了这类对照，共 321 项，按文件标记有 260 项在范围内。[作者明确说明](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/README.md#how-accurate-is-it)，其中 19 个动作曾经照着这些研究调过。用来改动作的尺子，不能再当作独立考试的分数。

## 说一句「再蹲低一点」，谁负责验收？

原帖最吸引我的功能，是可以让 AI 改动作。读完 [AllSports MCP 的工具实现](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/studio/server.py#L161-L265)，我会把这句要求写成一个能复查的任务。下面是按源码设计的操作顺序，本次实际运行的是前面的 Three.js 测试。

1. 用 `measure` 找出骨盆最低的时刻，记录双脚位置。先留下正面和侧面两张图。
2. 在低点附近用 `move` 把髋部下移 5 厘米，设置 `keep_feet: true`。逆向运动学负责在脚的位置不变时重新求腿的姿势。
3. 用 [`check`](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/studio/checks.py#L47-L97) 查滑脚和穿地，再用 `picture` 对照下降、低点、起身。只修最低那帧，很可能把突跳挪到前后一帧。

这里我最喜欢的是保存动作时那几行代码。原始版本留着，修改步骤单独写入 `studio/my/<key>/edits.json`。[发布修改时](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/studio/motion.py#L148-L165)，只要还有编辑记录，程序就打上 `ungeprueft` 标记，界面改为 Calculated。下蹲深度变了，旧实验的受试者没有跟着重做一次。软件也不会凭空得到一套新的实测数据。

作者还给了一个[独立复查流程](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/.claude/skills/motion-gauntlet/SKILL.md#L10-L25)：在六个时刻、两个视角下查看男女模型，让另一位只拿到动作编号的检查者指出哪一秒、哪里不对。项目曾遇到前臂扭了约 280 度、当时的数值检查却全过的例子。[工作流说明](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/README.md#refine-motions-with-your-own-ai-allsports-mcp)说 1.1 版的 577 个动作走过这套流程，不能据此推断今天的 1,928 个动作都经过了同样的复查。

## 换成自己的演员，先试三个镜头

之前拆 [Humanoit 的脚部控制](../2026-12-18/2026-12-18-humanoit-feet.md) 时，问题是脚踩下去能不能钉在原地。Booca 往前多走了一步：有些动作还带着球、对手和关键时刻。换个身材，骨骼旋转角度可以照搬，手脚和道具之间的距离就未必了。

[替换网页里的角色](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/README.md#put-your-own-3d-model-in)要保留 66 根骨骼、骨名和绑定姿势，再转移蒙皮权重。本文测的足球 GLB 只有 22 根骨骼，走的是另一条导出路径。做角色迁移时，我会先拍三个镜头：

- **侧面深蹲**，看腿长变了以后，脚跟有没有抬起来，膝盖在最低点有没有跳。
- **近景头球**，用新演员的额头表面和球半径复查接触，再按最终帧率看一次。
- **双人挑射**，锁定同一个世界坐标系，看防守者的脚能不能在球越过之前赶到。

这三个镜头分别考验脚与地面、人与道具、两个人之间的关系。对做动画的人来说，Booca 最有用的地方就是允许你把问题定位到「第 74 个采样点」这么具体。到那一步，才知道该动骨架、改球路，还是只要把整段镜头挪 1/60 秒。

---

动作、肌肉数据和配图来源：[Booca All Sports](https://booca.org/)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。[三张动作动态图](https://github.com/marcohildebrandmh-ops/booca-all-sports/tree/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/gallery/img)和[角度截图](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/media/angles.jpg)均保留原图。按[项目许可](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/README.md#licence-in-one-minute)，代码为 Apache 2.0，分发时保留 LICENSE 和 NOTICE；使用动捕等素材另查[第三方署名](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/THIRD_PARTY.md)。品牌及宣传片、配乐不在上述开放许可内。
