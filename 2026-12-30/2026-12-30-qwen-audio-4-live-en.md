---
date: 2026-12-30
type: article
source: "https://x.com/FishWoWaterA/status/2138132657879814390"
canonical: "https://www.alibabacloud.com/help/en/model-studio/qwen-audio-live"
---

# Qwen-Audio-4 Live: When You Say “Don’t Send It,” What Actually Stops?

[中文](2026-12-30-qwen-audio-4-live.md) · [Original post by @FishWoWaterA](https://x.com/FishWoWaterA/status/2138132657879814390) · [Release notes](https://www.alibabacloud.com/help/en/model-studio/newly-released-models) · [Live API guide](https://www.alibabacloud.com/help/en/model-studio/qwen-audio-live)

The editor is still exporting the trailer when you give the voice assistant three instructions:

> “Send the version with English subtitles to the distributor.”
>
> “Wait, make that the internal review team only.”
>
> “Actually, don't send it. I want another look at the end credits.”

The assistant goes quiet immediately. A few seconds later it says, “Okay, canceled.”

Would you check the outbox?

I would. There are three timestamps I want to see: **when the speaker went quiet, when the backend received the cancellation request, and when the mail service accepted the send.** If the mail service got there first, the assistant can't promise that nothing went out.

Alibaba Cloud released the Qwen-Audio-4 family on December 30. The original post highlights Live's ability to keep talking while work runs in the background. What caught my eye in the API guide was a smaller detail: changing your mind gets its own operation ID, and a cancellation can report failure. That makes the exchange above testable.

## Listening while speaking, working while listening

A volume threshold can silence a speaker when you start talking. But “Mm-hmm, go on” and “Mm... no, don't send it” start much the same way. Is the listener agreeing, looking for a word or trying to take the floor? Tone, context and what comes next can all change the answer.

The [release notes](https://www.alibabacloud.com/help/en/model-studio/newly-released-models) describe `qwen-audio-4-live` as a native full-duplex speech model. It can take in speech while talking and decide whether to continue, wait or yield. Slow work has somewhere else to go. While a service finds the latest cut, checks recipients and prepares a link, the voice model is still there to hear a correction.

![The foreground model keeps talking while either the app or a backend model handles the task](imgs/qwen-audio-4-live/delegation-en.png)

*Source: [Alibaba Cloud's Live guide](https://www.alibabacloud.com/help/en/model-studio/qwen-audio-live). The upper half handles the conversation; the lower half determines who does the work.*

The right member of the family depends on what you need to check:

| Job | Start with | Acceptance test |
|---|---|---|
| Caption a meeting and organize the transcript by speaker | ASR, speech recognition | Are names, timestamps and speaker labels right? |
| Record dialogue from a locked script | TTS, speech synthesis | Does the performance fit the voice, emphasis and timing? |
| Direct edits while watching a rough cut | Live, speech interaction | Did it hear the correction, and which instruction did it carry out? |

You don't have to chain all three services together to use Live. For the work behind the conversation, the API offers three settings:

- **`none`** disables delegation. The foreground can still ask the app to call a function, for example to pause playback.
- **`responses`** lets Model Studio invoke a configured backend model. I might use it to compare several sets of editing notes and talk me through the disagreements.
- **`client`** lets the application call its own APIs, workflows or agents, check the result and decide what to report. I'd choose this for film delivery so the service with access to the outbox controls the send.

Transport is a separate choice. A single WebSocket can carry both audio and control events. If the browser streams audio directly over WebRTC, the application server still maintains a control WebSocket. **Where the microphone connects doesn't decide who can send the email.**

| WebSocket only | Separate media and control |
|:---:|:---:|
| ![Audio and control events share a connection](imgs/qwen-audio-4-live/websocket-en.png) | ![The server keeps the control socket while the client uses WebRTC or AOQ for audio](imgs/qwen-audio-4-live/webrtc-en.png) |

*Both diagrams are from the Model Studio Live guide.*

## Which request gets the answer?

In [our look at Telos-Live-1](../2026-11-24/2026-11-24-telos-live-1-duplex-collaboration-en.md), we worried about stale results reaching a live conversation. Here we can follow individual messages. In [Client mode](https://www.alibabacloud.com/help/en/model-studio/qwen-audio-live), each delegation operation on a connection gets its own `delegation_id`. A, B and C below are illustrative aliases, not a production trace.

| Instruction | Server event | Application behavior |
|---|---|---|
| A: “Send it to the distributor.” | `session.delegation.created` | Start work. In my design, prepare a draft and hold the send. |
| B: “Internal review only.” | `session.delegation.update` | Find A using `target_delegation_id`, change the recipient and report progress and results against **B**. |
| C: “Don't send it.” | `session.delegation.cancel` | Try to stop the specified targets. Reply only to **C** for this cancellation. If any couldn't be stopped, return both `error` and `content`. |

**The target ID tells you what to change. The operation ID tells you where to send the answer.** Asking “How's it going?” gets a separate `session.delegation.get` operation too. A status query shouldn't invalidate a perfectly good draft.

The app doesn't have to read every update aloud. The same guide uses `session.thinking.append` for silent progress such as “exporting,” `session.instruction.append` to ask a follow-up such as “Which internal group?” and `session.commentary.append` to pass a checked result to the voice model for playback. An acknowledgment only means the service accepted that message.

Responses mode has a different trap. An inner `response.completed` marks the end of one reasoning pass. An automatically delegated task can span several passes. Track the outer delegation ID and look for the inner `task.updated` with `task_status=completed`. The voice may still be playing when the task finishes. Before saying “sent,” I'd still require a receipt from the mail service.

## Two drafts, eight possible orders

I ran a small Node.js experiment on the application side. It uses no Qwen calls, recordings or real email. Assume each draft request returns a result once. Even after a cancellation, a message already in transit can still arrive.

Uppercase `A B C` are the three instructions in their fixed order. Lowercase `a b` are the two draft callbacks. Each callback must follow its own request. That leaves eight possible sequences.

| Three examples | If every callback is announced | If we check the active revision |
|---|---|---|
| `AaBbC` | Each draft is current when it arrives. | Announce a and b. |
| `ABbaC` | The internal draft arrives first, then the assistant says the distributor's copy is ready. | Announce b only. |
| `ABCab` | Both drafts are announced after cancellation. | Suppress both. Report the outcome of cancellation separately. |

Across all eight sequences, **seven contain at least one stale callback**. Ten of the 16 callbacks arrive too late to describe the current request. Deduplicating by request ID alone would do nothing: each result arrived exactly once.

<details>
<summary>Reproduce in JavaScript. Columns: sequence, current results, stale results.</summary>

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

That is not an 87.5% model error rate. These orderings aren't equally likely in practice. The point is that announcing every callback can go wrong even with perfect speech understanding. This example follows one job. A real application needs a revision per job, not a global “last message wins” rule.

**Suppressing a stale announcement won't stop an email already handed off to the mail service.** I'd separate drafting from sending and bind approval to the recipient and attachment version. Changing either invalidates approval. Check again immediately before sending. If the request was submitted but the receipt is missing, say “I'm checking whether it went out.” Don't claim cancellation or blindly retry.

## Checking three numbers from the post

**Five wins out of six on full duplex.** [The post](https://x.com/FishWoWaterA/status/2138132657879814390) puts Live ahead of GPT-Live-1.2 and SeedDuplex on FDB. The [benchmark repository](https://github.com/DanielLin94144/Full-Duplex-Bench) describes several tests. Version 1 covers pauses, backchannels, turn-taking and interruption. Version 1.5 adds overlapping audio such as background speech. Version 3 tests multi-step tool use under natural disfluencies, including self-corrections. I couldn't verify an original six-metric table specifying the versions and settings for all three models. I would treat this as the post's claim. Good turn-taking alone wouldn't settle our outbox test.

**First on two TTS boards.** On December 31, Artificial Analysis did list Qwen-Audio-4-TTS first on both boards. The post links to a [Preview model page](https://artificialanalysis.ai/text-to-speech/models/qwenaudio4-tts-preview); the figures and labels here come from the boards themselves.

![Provider Voice: the top two scores are 1370 and 1365, both with a rank range of 1 to 2](imgs/qwen-audio-4-live/provider.png)

[Provider Voice](https://artificialanalysis.ai/text-to-speech/leaderboard/provider-voice) lets each provider use its own voices. Qwen-Audio-4-TTS scored **1370 ± 18** against **1365 ± 17** for the previous 3.1-TTS-Plus. Both have a rank range of 1–2. I wouldn't re-record a finished dub on the strength of those five points.

![Controlled Voice: Qwen scores 1274 against 1245 in second place, using eight English voices](imgs/qwen-audio-4-live/controlled.png)

[Controlled Voice](https://artificialanalysis.ai/text-to-speech/leaderboard/controlled-voice) uses the same eight cloned voices for each model, four US and four UK. Qwen scored **1274 ± 19**, ahead of MOSS-TTS-2.0-Pro-Preview at **1245 ± 17**. These are listener preferences, not biometric measures of how closely the voice matches the original speaker. Subtracting 1274 from 1370 across two different competitions would not measure a loss in cloning quality.

**153 languages for ASR.** [The ASR overview](https://www.alibabacloud.com/help/en/model-studio/asr-model) lists 153 for both file and streaming recognition. [Real-time speaker diarization](https://www.alibabacloud.com/help/en/model-studio/real-time-speech-recognition-user-guide) was still invitation-only at the time of writing and couldn't be enabled alongside text refinement. A final sentence can carry a `sentence.speaker_id`, but the field can be absent. Distinguishing two speakers in a meeting doesn't establish who has authority to approve a release.

## What I'd put in an editor's hands first

“Go back one line. Try a different subtitle break. Preview only. Keep the original.” I'd start there and check whether a series of corrections stays attached to the same subtitle without an earlier preview overwriting the latest one.

Before granting permission to send a cut, I'd deliberately test a cancellation that arrives **too late**. The mail service has already accepted the message when the user says “Wait.” The right answer might be the one nobody wants to hear: “The message to the distributor was already submitted. I couldn't stop it.” That's the exchange I'd want to hear before trusting this assistant with the outbox.
