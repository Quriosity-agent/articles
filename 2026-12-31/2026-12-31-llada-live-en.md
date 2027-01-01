---
source: https://x.com/Linwzot/status/2138507947588149681
paper: https://arxiv.org/abs/2612.44721
project: https://github.com/inclusionAI/LLaDA3.0-Live
weights: https://huggingface.co/inclusionAI/LLaDA3.0-Live
desktop_agent: https://github.com/inclusionAI/Agent-Venus
date: 2026-12-31
---

# LLaDA3.0-Live Scored 94.3. Can You Stop a Click by Interrupting the AI?

[中文](2026-12-31-llada-live.md) · December 31, 2026 · [Post by @Linwzot](https://x.com/Linwzot/status/2138507947588149681) · [Technical report](https://arxiv.org/abs/2612.44721) · [Model weights](https://huggingface.co/inclusionAI/LLaDA3.0-Live) · [Code and deployment](https://github.com/inclusionAI/LLaDA3.0-Live)

I ran a test in the LLaDA3.0-Live desktop example. The assistant had two things to do: click, then type a line of text. A revised instruction arrived as the first click happened. The final action log contained exactly one entry: **`Click`**.

The test passed. If the click landed in a text box, the user would probably say the assistant listened. If it landed on Send, the same passing test would tell a very different story.

In our [earlier look at real-time voice assistants](../2026-12-30/2026-12-30-qwen-audio-4-live-en.md), we asked whether a spoken interruption could stop a background task. With the desktop runner available to inspect, we can ask a more precise question: **What can still happen between the moment you start speaking and the moment your old instruction loses its authority?**

## The advantage behind 94.3 is knowing when to keep talking

Imagine an assistant explaining two options. You say “mm-hmm” to encourage it to continue. A moment later you say “hang on” because you want the floor. An assistant that goes quiet at the first hint of your voice might handle the second case beautifully while constantly cutting itself off in the first.

[Table 8 of the report](https://arxiv.org/pdf/2612.44721#page=16) measures these conversational dynamics. Here are five models from the authors' results on the Artificial Analysis Conversational Dynamics benchmark, scaled to 100 points. The averages are as published. The component scores are rounded to lower precision, so averaging the displayed numbers can give slightly different results.

| Model | Mid-turn pauses | Turn-taking | User interruptions | Backchannels | Average |
|---|---:|---:|---:|---:|---:|
| GPT-Live | 98 | 98 | 96 | 97 | 97.3 |
| Gemini3.8-Live | 98 | 98 | 98 | 91 | 96.1 |
| **LLaDA3.0-Live** | **92** | **97** | **91** | **97** | **94.3** |
| GPT-Realtime | 93 | 100 | 98 | 84 | 93.9 |
| PersonaPlex | 91 | 92 | 94 | 88 | 91.0 |

The claim that LLaDA leads the open models holds **for the average among the models in this table**. Against GPT-Realtime, it actually trails on three of four components. It gains 13 points on backchannels, those brief acknowledgments that mean “keep going,” but gives up seven when the user wants to interrupt. A 0.4-point lead overall establishes neither statistical significance nor an advantage in stopping a computer action.

![The project’s full-duplex conversational scores and latency comparisons](imgs/llada-live/duplex-benchmarks.png)

*Source: the LLaDA3.0-Live team. Watch where each latency clock starts.*

[Figure 6](https://arxiv.org/pdf/2612.44721#page=17) reports three means on Full-Duplex-Bench v1.0 and v1.5. After a normal turn, the assistant starts answering in **0.73 seconds**. When you interrupt, it stops speaking **0.60 seconds** after you start. It begins its next reply **0.99 seconds** after you finish the interruption. The hosted API measurements subtract measured network round-trip time. None of these clocks tracks a mouse.

## Sometimes the background task should survive

You ask about the weather in Hangzhou. As the assistant starts saying it'll look that up, you cut in: “Just the temperature.”

You've changed how long the answer should be, not which city to look up. Starting the search over would make you wait twice. If you'd said “I meant Suzhou,” though, the assistant should no longer read out the Hangzhou result, even if it arrives first.

![A request for a shorter answer interrupts the voice without restarting the Hangzhou lookup](imgs/llada-live/weather.png)

*Source: the team's Hangzhou example. The conversation changes while the lookup continues. Suzhou is our contrasting hypothetical.*

The [inference diagram and description](https://arxiv.org/pdf/2612.44721#page=5) explain how this works. The microphone streams 16 kHz mono audio in 400 ms chunks, including silence. The encoder can look back up to eight chunks and sends five embeddings for the current chunk to the Thinker. This language backbone has 7.9 billion parameters, with about 1.3 billion active per token. That count doesn't cover the entire speech system or the desktop model.

The Thinker can listen, stay silent, answer or make a brief acknowledgment. It can also write a separate instruction to a tool. The system waits for the complete instruction, validates it and dispatches it asynchronously, keeping the tool request out of the spoken response. Meanwhile, the Talker streams 24 kHz speech in 80 ms frames. The voice can stop while the system keeps listening and the lookup runs to completion.

## Two PDFs stay attached while the question changes

Adding [Agent-Venus](https://github.com/inclusionAI/Agent-Venus) introduces another handoff. The voice model interprets the correction. Agent-Venus-35BA3B looks at the current screen to decide what to click or type next. Understanding a correction and delivering it to the desktop are separate events.

![Figure 8: revising a draft with two attachments and correcting a repeated character on a slide](imgs/llada-live/figure8.png)

*Source: [Figure 8, page 20 of the report](https://arxiv.org/pdf/2612.44721#page=20). The light and dark teal intervals in the upper panel share a starting point.*

In the first example, two simulated clinical PDFs are already attached. The user sees a draft and changes the question. The assistant keeps both attachments, revises the text and later gets an explicit request to send it. Here's the middle intervention in detail:

| Start | End | Time in this example |
|---|---|---:|
| User finishes the correction | Desktop receives the revised task | 1.49 s |
| Desktop receives the revised task | First click command issued | 0.87 s |
| Desktop receives the revised task | Text entry command issued | 1.10 s |

Measured from the end of the correction, **the click command went out at 2.36 seconds and the typing command at 2.59 seconds**. Don't add all three intervals together. This is one revision, not an average and certainly not a grace period for canceling a pending send.

The second example is closer to everyday office work. A user notices that a Chinese character, 论, appears several times on a slide. Instead of asking the user to dictate how many times to hit Backspace, the voice model delegates a corrected line. The desktop agent selects the text, rewrites it and saves. This is the part I'd want in an editing room: **point out what's wrong on screen and let the software translate the correction into actions.**

## Four tests passed. One click remained.

Section 6.6 says the research client pauses execution when it detects new speech. In the public macOS example, I looked for two distinct mechanisms: what invalidates speech and what invalidates an action plan?

- The [audio receiver](https://github.com/inclusionAI/LLaDA3.0-Live/blob/4b77a081c4961773ef9ccb68ee59fcdae41bf46e/examples/agent_venus/live_audio.py#L138-L156) handles `cancel_audio` by advancing the audio epoch so stale speech can be dropped. That branch doesn't cancel a desktop task.
- The [bridge](https://github.com/inclusionAI/LLaDA3.0-Live/blob/4b77a081c4961773ef9ccb68ee59fcdae41bf46e/examples/agent_venus/bridge.py#L18-L53) checks sequence numbers and protocol state. It accepts only complete, nonempty delegations. A listening or silence event alone doesn't replace the current plan.
- The [desktop runner](https://github.com/inclusionAI/LLaDA3.0-Live/blob/4b77a081c4961773ef9ccb68ee59fcdae41bf46e/examples/agent_venus/desktop.py#L80-L95) cancels the old asynchronous worker and releases held inputs when it accepts a new task. An explicit stop clears the request; a revision starts a new plan.

I ran [four upstream tests](https://github.com/inclusionAI/LLaDA3.0-Live/blob/4b77a081c4961773ef9ccb68ee59fcdae41bf46e/examples/agent_venus/test_desktop.py#L52-L132) locally with Python 3.12. They exercise the real scheduling code with a simulated desktop and scripted model responses. I didn't load either model or control a live desktop.

| Scenario | Local result |
|---|---|
| Incomplete task, listening state or protocol error | Nothing dispatched. Pass. |
| Two tasks in a batch followed by replayed messages | Order preserved, stale messages ignored. Pass. |
| Revision between a click and typing | Click recorded, old text never typed. Pass. |
| Old inference returns after cancellation; a stop follows the revision | Only revised text typed, no active request left. Pass. |

These tests don't give a deadline in milliseconds for blocking a click after speech begins. They establish that **once a valid replacement arrives, the runner can suppress the stale actions in these tests. It doesn't undo a click that already happened.** Pausing on voice activity in the research system and canceling on a new delegation in the example are different events.

## Speech quality, task success and desktop control need separate tests

The post also compares speech synthesis with GPT-Realtime-2. In [Table 6](https://arxiv.org/pdf/2612.44721#page=15), LLaDA's Chinese character error rate and English word error rate on Seed-TTS-Eval were **1.10% / 1.56%**, against **2.80% / 1.93%** for GPT-Realtime-2. Its automated UTMOSv2 naturalness score was also higher, 3.47 versus 3.32. Fewer misread words help with dialogue pickups. To decide which performance sounds more convincing when a character starts laughing through tears, I'd still run a blind listening test.

On the [task delegation test in Table 10](https://arxiv.org/pdf/2612.44721#page=19), LLaDA's Full-Duplex-Bench v3 Pass@1 was **53%** with Ling3.3-Flash or DeepSeek4.1-Flash, and **49%** with Qwen3.5-9B. GPT-Realtime scored **60%**. None of those numbers measures Agent-Venus desktop success. A conversational score of 94.3 and a first-attempt task pass rate of 53% answer different questions.

One more distinction matters on a Mac. The [default web demo](https://github.com/inclusionAI/LLaDA3.0-Live/blob/4b77a081c4961773ef9ccb68ee59fcdae41bf46e/README.md?plain=1#L63-L88) previews delegations without executing them. GGUF supports Metal, and the experimental MLX path is for offline audio. Both use greedy autoregressive decoding. In Figure 7, the autoregressive variant scored 91.40 on conversational dynamics; **94.30 came from self-speculative decoding**. Don't assume the default Mac setup reproduces the paper configuration. The [desktop example](https://github.com/inclusionAI/LLaDA3.0-Live/blob/4b77a081c4961773ef9ccb68ee59fcdae41bf46e/examples/agent_venus/README.md) additionally needs voice and GUI endpoints, plus microphone, screen capture and input permissions.

The team recommends a disposable account and a blank document. Hold Esc for an immediate stop. The voice service receives microphone audio, and the desktop model sees the main display. Keep real messaging windows and client materials out of a first test.

In an editing room, I'd start with a request like “Hold the second shot half a second longer. Leave the music where it is.” Let the assistant make selections, try edits and generate previews on a copy right away. Before replacing a master or sending a file to a client, I'd have the program display the current version, recipients and attachments, then require confirmation tied to that exact version. Any intervening edit would invalidate approval.

That way, even if the assistant hears “wait” half a second too late, all it has clicked is Preview.
