# Recreate-AAA: Three Sunflowers Match. Where Did the 25 Sun Go?

[中文](2026-12-02-recreate-aaa.md) · December 2, 2026 · [Fork examined](https://github.com/donghaozhang/Recreate-AAA/tree/a58f3a115a3564910f905e17e5f5f5cf1ce05ad2) · [Upstream project](https://github.com/Recreate-AAA/Recreate-AAA)

Ignore the zombie for a moment. Look at the number in the top left. In Recreate-AAA’s two pictures of the *Plants vs. Zombies* pool level, the same three sunflowers occupy the same squares. The original has **25 sun** to spend. The recreation has **none**.

| Original footage | Project recreation |
| --- | --- |
| ![Original pool level with three sunflowers and 25 sun](imgs/recreate-aaa/pvz-original.webp) | ![Recreated pool level with three sunflowers and no sun](imgs/recreate-aaa/pvz-recreation.webp) |

*From the [project showcase](https://github.com/donghaozhang/Recreate-AAA/blob/a58f3a115a3564910f905e17e5f5f5cf1ce05ad2/README.md#showcase). The authors selected these images; we did not synchronize the frames.*

That discrepancy needn't be a bug. A few frames, or a click to collect some sun, could separate the pictures. It does suggest a better test than comparing grass textures: **at the same instant, click a seed packet that costs 25 sun. Will both games let you plant it?**

## A recording shows one playthrough. The agent has to write the rules.

Recreate-AAA gives your coding agent tools to build a playable browser game from a selected stretch of footage. It doesn't extract the original game's code. After you confirm the clip and settings, the agent studies reference frames, describes the actions and outcomes the build must reproduce, and implements them. The tools replay inputs against that implementation and compare it with the recording. Discrepancies go back to the agent for another pass. The deliverables include the game, a report and comparison images.

Consider a zombie that ends up one square closer to the sunflowers than expected. It might walk too fast, or it might have spawned early. Either explanation fits the final frame. Compare the moment it first appears, then time its progress across two squares, and you know which rule to investigate. That's a way to test a build, not a diagnosis of the two pictures above.

## Whose inputs are being replayed?

The [input-handling code](https://github.com/donghaozhang/Recreate-AAA/blob/a58f3a115a3564910f905e17e5f5f5cf1ce05ad2/bench_builder/inferred_input.py) makes a distinction worth keeping when watching any of the demos. If the footage comes with an input log, the project can use the recorded events. Without a log, the agent writes a timeline: when the player moved, what they pressed, how long they held it, and whether the player or the game turned the camera. The tool converts that timeline into replayable events and stores them as inferred inputs. An attack animation is evidence of a button press, but not a timestamp for the player's finger.

I ran that conversion locally on a small, known input: a click at **1.5 seconds**, a rightward camera pan at the same instant, and a cut at **2 seconds**. The output pressed the mouse button and moved right **15 pixels** at 1.5 seconds, released the button at 1.6, and produced no mouse movement for the cut. This checks the conversion from a timeline to events. It doesn't test whether an agent can infer the right timeline from unfamiliar footage, or whether a full recreation plays well.

## The interesting test is to disobey the recording

Upstream offers a [playable Radahn fight from *Elden Ring*](https://recreate-aaa.github.io/games/elden/). I'd try a sequence like this twice: dodge on cue the first time, then stand still. Does the blow land? Does the health bar change? Can I still act afterwards? The second run asks something the reference footage can't answer for the builder.

For a prototype, I'd keep two input logs: one for the agent to match and one with a different decision, saved for acceptance testing. This article examined the source, the showcase stills and the input converter; it didn't rebuild or play through the demos. The useful promise here is narrow: for one stretch of a game, a player can test the implementation with a badly timed dodge or an unaffordable seed packet. Another matching screenshot can't do that.
