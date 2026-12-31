---
date: 2026-12-30
type: article
source: "https://x.com/FishWoWaterA/status/2138132657879814390"
canonical: "https://help.aliyun.com/zh/model-studio/qwen-audio-live"
---

# Qwen-Audio-4 实时语音：我说“先别发”，后台的邮件会停吗？

[English](2026-12-30-qwen-audio-4-live-en.md) · [我喜欢秋天的原帖](https://x.com/FishWoWaterA/status/2138132657879814390) · [阿里云发布记录](https://help.aliyun.com/zh/model-studio/newly-released-models) · [Live 接口文档](https://help.aliyun.com/zh/model-studio/qwen-audio-live)

剪辑师还在导出预告片，你已经对桌上的语音助手说了三句话：

> “把英文字幕版发给发行。”
>
> “等等，改成只发给内部审片组。”
>
> “先别发了，我想再看一遍片尾。”

助手马上收声。几秒后，它说：“好的，已经取消。”

你会去查发件箱吗？

我会。因为这段对话里有三个不同的时刻：**扬声器停下来的时刻，后台收到取消请求的时刻，邮件服务接受发送的时刻。** 前两个再快，赶不上第三个，助手就不能告诉你“没发”。

12 月 30 日，阿里云上线了 Qwen-Audio-4 系列。原帖关注 Live 能一边聊一边办事。我翻完百炼的接口文档，最感兴趣的是它把“改口”变成了一次有编号、可以回报失败的操作。这个细节让我们能把上面的问题拆开验收。

## 能插话，为什么还要分前台和后台？

一个检测音量的开关，听到你开口就能停止播放。但“嗯，你继续”和“嗯……不对，别发”前半句几乎一样。用户想附和、还在找词，还是打算夺回话头，要结合语气、上下文和后面那几个字判断。

按[发布说明](https://help.aliyun.com/zh/model-studio/newly-released-models)，`qwen-audio-4-live` 是原生全双工语音模型。它在说话时仍能接收语音，判断该继续、等待还是让出话轮。慢任务另有去处：查找最新成片、核对收件人、生成分享链接时，前台仍然能听你改主意。

![百炼官方图：上方保持语音交流，下方可把任务交给应用或后台模型](imgs/qwen-audio-4-live/delegation.png)

*来源：[百炼 Qwen-Audio-Live 接入文档](https://help.aliyun.com/zh/model-studio/qwen-audio-live)。上半部管对话，下半部决定谁来办事。*

这三个模型的分工会影响你买哪项服务：

| 需求 | 该先看哪一个 | 怎么验收 |
|---|---|---|
| 开会时实时出字幕，会后按人整理发言 | ASR，语音识别 | 人名、时间点和说话人标签对不对 |
| 给已经定稿的台词配音 | TTS，语音合成 | 音色、重音、时长、表演是否合适 |
| 边看粗剪边下指令，允许中途改口 | Live，实时交互 | 插话有没有被听懂，最后执行了哪一版指令 |

三款模型同日发布，不表示接 Live 必须再把另外两款串起来。至于后台怎么接，百炼给了三种选择：

- **`none`**：不委派。前台仍可请求应用调用函数，比如暂停播放器。
- **`responses`**：百炼调用你配置的后台模型。适合让它比较几份剪辑意见，再把分歧讲给你听。
- **`client`**：应用收到任务后，自己调用接口、工作流或其他 Agent，核实结果再交给前台。涉及发片，我会用这一种，让真正掌握发件权限的系统决定能不能发。

传输方式是另一个选择。用纯 WebSocket，音频和控制事件共用一条连接；浏览器若通过 WebRTC 直传音频，业务服务端仍保留控制 WebSocket。**麦克风走哪条路，和谁有权点发送，是两件事。**

| 纯 WebSocket | 音频与控制分开 |
|:---:|:---:|
| ![服务端通过同一条连接传送语音和控制事件](imgs/qwen-audio-4-live/websocket.png) | ![服务端保留控制连接，客户端另走 WebRTC 或 AOQ 音频连接](imgs/qwen-audio-4-live/webrtc.png) |

*两图均来自百炼 Live 接口文档。*

## 收件人改了，结果应该回给谁？

之前写 [Telos-Live-1](../2026-11-24/2026-11-24-telos-live-1-duplex-collaboration.md) 时，我们担心过期结果抢先落地。现在可以具体到每条消息。按[百炼 Client 模式的约定](https://help.aliyun.com/zh/model-studio/qwen-audio-live)，同一条连接里，每次委派操作都有自己的 `delegation_id`。下面的 A、B、C 是为了好读起的代号，并非抓取的线上记录。

| 你说的话 | 服务端下发的事件 | 应用要做的事 |
|---|---|---|
| A：“发给发行。” | `session.delegation.created` | 建立任务。我的设计是先准备草稿，不立刻外发 |
| B：“改成内部审片组。” | `session.delegation.update` | 用 `target_delegation_id` 找到 A，修改条件，后续进度与结果回给 **B** |
| C：“先别发。” | `session.delegation.cancel` | 根据事件指定的目标尝试停止，取消结果只回给 **C**。没能全部停止时，同时返回 `error` 和 `content` |

这里很容易写错：**目标编号说明“要改谁”，本次编号说明“该答谁”。** 用户另问一句“现在到哪了”，也有单独的 `session.delegation.get` 操作。一次查询不应该让最新草稿失效。

应用也不用把每条进度都念出来。按同一份文档，`session.thinking.append` 可以静默更新“正在导出”，`session.instruction.append` 可让前台追问“内部组是指哪一组”，核对过的结果再用 `session.commentary.append` 交给前台播报。追加事件的回执只表示平台已受理这条消息。

另一个坑在 Responses 模式。内层 `response.completed` 只说明一轮推理完了。自动委派的任务可能跨多轮，要按外层编号跟踪，等内层 `task.updated` 报告 `task_status=completed`。哪怕后台工作已经结束，前台也可能还没播完。若要声称“邮件已发”，我仍然要求看到邮件服务自己的回执。

## 两份草稿，八种返回顺序

我在本地用 Node.js 做了一个小实验。只模拟应用怎样处理回来的草稿，没有调用 Qwen、录音或发送邮件。假设每次准备草稿都会返回一次结果，哪怕用户已经取消，正在路上的消息也可能到达。

大写 `A B C` 是上面的三条指令，顺序固定。小写 `a b` 是两份草稿返回。每份草稿只能在自己的请求发出之后回来。这样恰好有 8 种顺序。

| 其中三种顺序 | 来一份就播一份，会怎样？ | 按当前有效版本筛选 |
|---|---|---|
| `AaBbC` | 两次返回时，收件人都是当时正确的 | 播 a、b |
| `ABbaC` | 内部版先到，随后又说“已准备好发给发行” | 只播 b |
| `ABCab` | 你都说不发了，它还在报两份草稿 | 两份都不播，另行报告取消结果 |

完整枚举里，**8 种顺序中有 7 种至少出现一次过期返回**。16 次返回里，10 次到达时已经过期。只按请求 ID 去重挡不住这些消息，因为它们都只来过一次。

<details>
<summary>展开查看可复跑的 JavaScript。输出依次是时序、仍有效的结果和已过期的结果。</summary>

```js
function orders(prefix, rest) {
  if (!rest) return [prefix];
  return [...rest].flatMap(c => orders(prefix + c, rest.replace(c, "")));
}
const runs = orders("", "ABCab").filter(s => /A.*B.*C/.test(s)
  && /A.*a/.test(s) && /B.*b/.test(s));
for (const s of runs) {
  let active = "", accepted = "", stale = "";
  for (const c of s) {
    if (c === "A" || c === "B") active = c;
    else if (c === "C") active = "";
    else if (c.toUpperCase() === active) accepted += c;
    else stale += c;
  }
  console.log(s, accepted || "-", stale || "-");
}
```

</details>

这不是说模型有 87.5% 的概率犯错。各种时序在现实中并不等概率。这段代码只说明，即便模型每个字都听对了，应用照单全播也能出错。它只模拟一项任务，真实系统要按业务任务分别维护版本，不能拿全局最后一条消息覆盖所有任务。

**挡住旧播报也挡不住一封已经交给邮件服务的信。** 我会把准备草稿和真正发送分开，确认时把收件人、附件版本和发送许可绑在一起。改任意一项，旧确认就作废。发送前再核一次；如果已经提交但暂时查不到回执，回答应该是“正在核对是否发出”，而不是“已取消”，也不要贸然重发。

## 回头看原帖的三个数字

**全双工六项里五项第一。** [原帖](https://x.com/FishWoWaterA/status/2138132657879814390)称 Live 在 FDB 上领先 GPT-Live-1.2 和 SeedDuplex。我查到的[基准原仓库](https://github.com/DanielLin94144/Full-Duplex-Bench)里，v1 测停顿、附和、接话和打断，v1.5 加入背景人声等重叠场景，v3 则测自然改口下的多步工具调用。没查到能逐项核对这三个模型、版本和配置的原始六项表，这里保留为原帖说法。接话拿高分，也代替不了上面那次发件检查。

**TTS 双榜第一。** 12 月 31 日核对时，Artificial Analysis 的两张榜单确实都把 Qwen-Audio-4-TTS 列在第一行。原帖链接指向 [Preview 模型页](https://artificialanalysis.ai/text-to-speech/models/qwenaudio4-tts-preview)；以下使用当天榜单显示的名称和分数。

![Artificial Analysis 自带音色榜，前两名为 1370 和 1365，排名区间均为 1 至 2](imgs/qwen-audio-4-live/provider.png)

[自带音色榜](https://artificialanalysis.ai/text-to-speech/leaderboard/provider-voice)允许厂商用自己的声音。Qwen-Audio-4-TTS 得到 **1370 ± 18**，上一代 3.1-TTS-Plus 是 **1365 ± 17**。两者的排名区间都是第 1 至 2 名。仅凭这 5 分，我不会把已经配好的对白全部重做。

![Artificial Analysis 统一音色榜，Qwen 为 1274，第二名为 1245，使用八个英语音色](imgs/qwen-audio-4-live/controlled.png)

[统一音色榜](https://artificialanalysis.ai/text-to-speech/leaderboard/controlled-voice)让模型使用相同的八个克隆音色，美式和英式英语各四个。Qwen 得到 **1274 ± 19**，第二名 MOSS-TTS-2.0-Pro-Preview 是 **1245 ± 17**。这是听众对合成结果的偏好，不是声纹相似度。两张榜的参赛条件不同，也不能拿 1370 减去 1274 推断复刻损失。

**ASR 支持 153 种语言。** [识别文档](https://help.aliyun.com/zh/model-studio/asr-model)对文件和流式版本都列了 153 种。另一个容易漏读的限定是，[实时说话人分离](https://help.aliyun.com/zh/model-studio/real-time-speech-recognition-user-guide)当时仍在邀测，不能与文本润色同时开启。句尾可能返回 `sentence.speaker_id`，也可能没有有效编号。它能帮你区分两个人轮流说话，不能证明说“可以发”的那位有审批权。

## 我会让它先做什么？

我会先让它跟着剪辑师审片：“回到上一句，换个字幕断行，先预览，原版留着。”这里值得测的是，能否连续修改同一条字幕，不把第一版的晚到结果盖回去。

至于发片，我会故意安排一次**来不及取消**的测试。邮件已经被服务商接收，用户才说“等等”。此时最好的回答可能是最不中听的一句：“已经提交给发行方了，没能拦住。”听得懂这句“等等”很重要，能如实告诉人它到底拦住了什么，才值得把发送权限交给它。
