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

**First on two TTS boards.** The post links to a [Preview model page](https://artificialanalysis.ai/text-to-speech/models/qwenaudio4-tts-preview). On December 31, the two default English boards listed Qwen-Audio-4-TTS first. Switch the controlled test to Mandarin and ByteDance's Seed TTS 3.0 comes out on top. The TTS scores below tell us about synthesized dialogue, not how well Live handles an interruption.

**153 languages for ASR.** [The ASR overview](https://www.alibabacloud.com/help/en/model-studio/asr-model) lists 153 for both file and streaming recognition. Counting Chinese and its dialects as one entry, I count 30 languages for 3.1-ASR-Flash-Streaming versus 153 for 4-ASR-Streaming. That measures coverage, not accuracy. [Real-time speaker diarization](https://www.alibabacloud.com/help/en/model-studio/real-time-speech-recognition-user-guide) was still invitation-only at the time of writing and couldn't be enabled alongside text refinement. A final sentence can carry a `sentence.speaker_id`, but the field can be absent. Distinguishing two speakers in a meeting doesn't establish who has authority to approve a release.

## Qwen and Seed trade places in Mandarin

Before choosing voices for an English and Mandarin dub, I'd ask the producer one question: **Are we still casting this character, or does the audience already know her voice?** In casting, I care about the voices each provider offers. For a pickup ten episodes into a series, I'd rather give every system the same actor-approved recording.

Here is the December 31, 2026 snapshot from Artificial Analysis. The first row lets each model use its own voices. The other two use the same references for every model within a language. Read across, not down: the three Elo scales are fitted independently.

| Listening test | Qwen-Audio-4-TTS | ByteDance Seed TTS 3.0 | ElevenLabs Eleven v4 | Estimated preference for Qwen vs. Seed / vs. Eleven v4 |
|---|---:|---:|---:|---:|
| English, provider voices | **1370** | Not listed | 1343 | N/A / 53.9% |
| English, shared reference voices | **1274** | 1235 | 1159 | 55.6% / 66.0% |
| Mandarin, shared reference voices | 1373 | **1413** | 1301 | 44.3% / 60.2% |

The last column contains two separate pairwise estimates. Following the [arena methodology](https://artificialanalysis.ai/methodology/text-to-speech), take Qwen's Elo minus its opponent's in the same row and apply the standard conversion `1 / (1 + 10^(-Δ/400))`. For example, the 115-point lead over Eleven v4 on the English controlled test works out to about 66%. **That's an estimate of which clip a listener would choose, not a recorded head-to-head vote share or a measure of voice similarity.** I analyzed the published tests; I did not run a three-way dub of the same film.

### English stock voices: keep the finished episodes

![Top six on Provider Voice, including both Qwen generations, Fish Audio, Eleven v4 Turbo and Eleven v4](imgs/qwen-audio-4-live/provider.png)

On [Provider Voice](https://artificialanalysis.ai/text-to-speech/leaderboard/provider-voice), Qwen 4 scored 1370 ± 18 against 1365 ± 17 for 3.1-TTS-Plus. Both have a rank range of 1–2. Five points imply just **50.7%** preference for the new version. Qwen led Fish Audio S3 Pro by 25 points, Eleven v4 Turbo by 26 and Eleven v4 by 27. If I were narrating a series with the previous Qwen, I'd audition the new one for the next episode and leave the first ten alone. Seed TTS 3.0 had no comparable entry here.

### For pickups, audition by language

![English Controlled Voice top twelve: Qwen 1274, Seed TTS 3.0 1235 and Eleven v4 1159](imgs/qwen-audio-4-live/controlled.png)

The [English Controlled Voice board](https://artificialanalysis.ai/text-to-speech/leaderboard/controlled-voice) uses eight reference voices, four American and four British. Qwen 4 scored 1274 ± 19, ahead of runner-up MOSS-TTS-2.0-Pro-Preview at 1245 ± 17. It gained **60 points** over 3.1-TTS-Plus (1274 vs. 1214), implying about 58.5% preference. Its lead was 39 points over Seed and 115 over Eleven v4. I'd audition Qwen first for English pickups and keep the existing ElevenLabs take in the blind test. Listeners may be responding to pauses, diction or phrasing. **Whether the actor recognizes the performance as their own is a separate question.**

![Top six on Mandarin Controlled Voice: Seed first, MOSS second, Qwen 4 third and Eleven v4 fifth](imgs/qwen-audio-4-live/mandarin.png)

On the [Mandarin board](https://artificialanalysis.ai/text-to-speech/leaderboard/controlled-voice?accent=zh), Seed ranked first at 1413, followed by MOSS-TTS-2.0-Pro-Preview at 1394 and Qwen 4 at 1373. Eleven v4 scored 1301. Qwen trailed Seed by 40 points but beat its own 3.1-TTS-Flash by 71. That's **Flash**, not the Plus model used for the English comparison. The methodology specifies only two Mandarin reference voices, one male and one female. They can't stand in for a cast of twelve. I'd have Seed and Qwen read the same scene first.

## A 1.8-second audition

Imagine she's been waiting in the rain for two hours. He arrives and asks, “Been waiting long?” She smiles. “Just… a minute.” In Mandarin, “就……一会儿。” The shot gives her **1.8 seconds**. The pause falls exactly where she looks away.

Heard alone, the most affecting take might hold the last syllable for another half second. Against picture, her lips have closed and the next line has started. Speed up the entire take and you lose the pause that gives away the lie. The useful take is the one that lets the editor shorten the back half without touching that pause.

I'd audition a 30-line scene in three passes:

1. **Listen for the performance.** Within each language, keep the script, authorized reference recording and playback level fixed. Hide model names. Score naturalness first, then play the actor's reference and score resemblance separately.
2. **Watch against picture.** Use the same cue points, mouth closures and scene partner. Count how many first takes work without stretching, retakes or hand edits. Revisit the whispers, lines delivered through suppressed tears and the interruptions.
3. **Do a pickup tomorrow.** Change only line 17. Play lines 16 through 18 together. If the voice, emotional state or breathing no longer carries through, include any time spent repairing the adjacent lines.

Then compare **cost per approved minute of dialogue**: generation and retries plus editing and review labor, divided by the duration of the accepted dialogue in minutes. I'd happily cast different models for different languages on a new film. On a returning series, whether that pickup disappears into the original scene matters more than leaderboard position.

## Back to Live: preview first, send later

“Go back one line. Try a different subtitle break. Preview only. Keep the original.” I'd start there and check whether a series of corrections stays attached to the same subtitle without an earlier preview overwriting the latest one.

Before granting permission to send a cut, I'd deliberately test a cancellation that arrives **too late**. The mail service has already accepted the message when the user says “Wait.” The right answer might be the one nobody wants to hear: “The message to the distributor was already submitted. I couldn't stop it.” That's the exchange I'd want to hear before trusting this assistant with the outbox.
