---
source: https://github.com/RezAIT00/agent-demos
revision: db518cd688d330c02b0e7af099145224591e5dd1
date: 2026-12-23
---

# Agent Demos: One Model Built Paris Four Times. What Did 17 Extra Minutes Buy?

[中文](2026-12-23-agent-demos.md) · December 23, 2026 · [Repository snapshot](https://github.com/RezAIT00/agent-demos/tree/db518cd688d330c02b0e7af099145224591e5dd1) · [Play the demos](https://rezait00.github.io/agent-demos/) · [Run data (CSV)](sources/agent-demos/runs.csv)

Ask the same local model to build Paris in 1888. With reasoning off, it delivers in 4 minutes 33 seconds. At the highest effort setting, it takes 21 minutes 20 seconds. What did the extra 16 minutes and 47 seconds buy?

Look at the seventh second of the film. In the upper left, the Seine runs along the front of the city, a bridge connects the two banks, and a work yard spreads out below the tower. In the lower right, the top of the tower disappears beyond the frame and a few rows of boxes stand in for the city. Both agents delivered moving pictures. A director asking for an instantly recognizable Eiffel Tower under construction would have very different notes for each.

![Four Paris runs on one RTX 5090 at seven seconds](imgs/agent-demos/paris.png)

*From RezAIT00's [Paris experiment](https://github.com/RezAIT00/agent-demos/tree/db518cd688d330c02b0e7af099145224591e5dd1/prompts/paris). Top row: xhigh and high. Bottom: low and off. The time is fixed; the framing was up to each run.*

## Count the comparisons first

Agent Demos keeps a fixed prompt for each assignment alongside the pages, films, stills and production records submitted by different coding agents. I counted the individual `prompt.md` and `generation.json` files at the December 23 revision `db518cd` rather than adding the homepage totals.

| Recorded runs per assignment | Assignments | Total runs |
|---|---:|---:|
| 0 | 20 | 0 |
| 1 | 68 | 68 |
| 2 to 4 | 18 | 47 |
| 5 | 1 | 5 |
| 8 | 2 | 16 |
| **Total** | **109** | **136** |

Only **21 assignments have more than one recorded result**. Another run can mean a different effort setting, a different tool or an entire team replacing a single agent. Paris has eight entries, four from the same Qwen model. In the other direction, the root table lists one result for [Ultra-Realistic Blockworld](https://github.com/RezAIT00/agent-demos/tree/db518cd688d330c02b0e7af099145224591e5dd1/prompts/ultra-realistic-blockworld), but the directory contains two records.

The accompanying CSV has a row for each of the 136 runs plus 20 placeholders for prompts without a recorded run. Each row links to the relevant file at the pinned revision. Blanks mean missing fields, not zero. For one build recorded in stages, I used its reported total. Display labels, requested names and reported names are separate columns, so a nickname never has to stand in for a verified model checkpoint.

## Paris: where the time went

The assignment requires a working Three.js page and a 14-second video at 30 fps. The cross-braces should be visible through the open lattice, the second level only partly built. The river needs a boat and the streets need people. A callable `window.renderAt(t)` must reproduce the scene at a specified moment.

All four runs took turns on one RTX 5090 with the same quantized Qwen4-35B-A3B model, llama.cpp and OpenCode. The author reports that two runs stopped to ask whether they should continue and received permission without hints. Times below come from the individual assignment page, which records seconds.

| Effort | Elapsed | Inference turns | Generated tokens |
|---|---:|---:|---:|
| off | 4:33 | 38 | 38,376 |
| low | 20:54 | 88 | 113,221 |
| high | 25:25 | 111 | 127,550 |
| xhigh | 21:20 | 122 | 158,622 |

Going from off to xhigh multiplied generation volume by about 4.13 and elapsed time by 4.69. But I'd put high and xhigh in front of an art director first. The upper-right composition makes the tower a strong frontal subject. The upper left gives more space to the river and surrounding city. The choice depends on whether the client wants to see a tower or a city building one. The slowest run wasn't the highest effort setting, either.

## Tokyo reverses the result

[Tokyo](https://github.com/RezAIT00/agent-demos/tree/db518cd688d330c02b0e7af099145224591e5dd1/prompts/tokyo) also asks for a floating voxel city. This one needs Mount Fuji, two towers, an elevated train, a river and waterfalls. Same local model and settings, this time at six seconds.

![Tokyo at six seconds, with the settings arranged as in Paris](imgs/agent-demos/tokyo.png)

| Effort | Elapsed | Inference turns | Generated tokens |
|---|---:|---:|---:|
| off | 25:45 | 345 | 147,707 |
| low | 41:20 | 240 | 169,567 |
| high | 41:01 | 160 | 158,884 |
| xhigh | 25:54 | 113 | 123,675 |

Off and xhigh finished just **nine seconds apart**. With reasoning off, the agent took 232 more turns and generated 24,032 more tokens. Disabling explicit reasoning still leaves an agent free to write code, run it, inspect a frame, revise and run again. The record establishes more turns. It doesn't establish that every extra turn was rework.

I wouldn't pick a winning setting from one observation per combination. Even the Three.js versions varied across the Paris runs. For a production decision I'd repeat each setting three times, pin dependencies and review angles, then request a late change: reverse the train without moving a single building or bridge. When first drafts look similar, a second delivery often reveals which code is easier to change.

## Did a 60-second film take four hours or twelve?

[Inside One Token](https://github.com/RezAIT00/agent-demos/tree/db518cd688d330c02b0e7af099145224591e5dd1/prompts/inside-one-token) asks an agent to train a roughly seven-million-parameter language model, then turn one forward pass into a minute of film. Beams stand for attention weights, towers of lights represent neurons, and the roof displays candidate words. The author reports checking browser output against PyTorch on 20 sentences. A beautiful beam that ignores its underlying value would fail the assignment.

![Architecture and lights representing a forward pass in Inside One Token](imgs/agent-demos/token.png)

The [timing record](https://github.com/RezAIT00/agent-demos/blob/db518cd688d330c02b0e7af099145224591e5dd1/prompts/inside-one-token/generations/sonnet-5.6-next-new-checkpoint/generation.json) shows 726.2 minutes from the prompt to the final reply, including 473.4 minutes waiting in the shared GPU queue. Subtract the wait and **252.8 minutes** remain. The 141.2 minutes allocated to GPU jobs are already inside that figure. Plan on roughly 12 hours for delivery under those conditions, or use 4 hours 13 minutes to study the workflow without queueing.

Even identically named fields can mean different things. In [Drawn Swords](https://github.com/RezAIT00/agent-demos/blob/db518cd688d330c02b0e7af099145224591e5dd1/prompts/drawn-swords/generations/sonnet-5.6-next-new-checkpoint/generation.json), `build_time_minutes` already excludes the wait. Subtracting it again produces a negative time. [The Zipper](https://github.com/RezAIT00/agent-demos/blob/db518cd688d330c02b0e7af099145224591e5dd1/prompts/the-zipper/generations/opus-5.6-next/generation.json) also excludes about 1,154 minutes spent paused at an account usage limit. That's why I kept the reported timing columns separate instead of averaging the whole repository.

## Building a useful screen test

I'd keep the repository's practice of saving the prompt, runnable source, frames at known times and production notes together. Then I'd add a question: **How much money and elapsed time did it take to reach the first acceptable delivery?**

For Paris, check the silhouette, open bracing, connections to both riverbanks and continuity across 420 frames. For Tokyo, watch a complete circuit of the train and request the reversal. For the model visualization, compare the picture to the actual numbers. Set those tests before commissioning the shot. Then you can tell whether the extra 17 minutes saved a revision or just bought a few more rows of buildings.

Related: [How 20 agents shared one first-person Blender shot](../2026-12-22/2026-12-22-backyard-pov-en.md)
