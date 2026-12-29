---
date: 2026-12-29
type: article
---

# A 365-Byte Pen Spinner: What Happens If the Hand Starts One Tick Ahead?

[中文](2026-12-29-dex5s-365-byte-pen.md) · [Jiayi Weng’s post](https://x.com/trinkle23897/status/2137789994047852852) · [Experiment notes](https://trinkle23897.github.io/beating-neural-nets/#en-appendix-unitree) · [Our replay script](sources/dex5s-365-byte-pen/replay.py)

On the tenth drop, the pen hit the floor after **0.97 seconds**. The counter stopped at **0.29 effective turns**.

We rewound the simulation. Same pen, same release position and orientation, same eight hand poses. This time the loop started at tick 37 instead of 36, counting from zero. **The pen stayed off the floor for a minute and scored 30.73 turns.**

That was seed `845239` in our MuJoCo run on a Mac. We stumbled on it by deliberately giving the hand the previous pen’s observation. That reading happened to select tick 37.

What if we started every trial one tick ahead? We tried it. The hand passed **111 out of 128 drops** both ways. They weren’t the same 111.

## One look, then a minute on repeat

![Weng’s simulation with the eight hand poses arranged around a dial](imgs/dex5s-365-byte-pen/poses.jpg)

[The Python policy](https://github.com/Trinkle23897/beating-neural-nets/blob/bbf62bc062c414a93d293769867ca0a9adfae2ae/unitree/365b.py) really does fit in 365 bytes, including its parameters. The apparent jumble of characters is a table. The first eight give the first joint’s target angles across eight poses. The next eight do the same for the second joint. Read every eighth character and you get all 22 joint targets for a single pose.

That’s **8 × 22 = 176 numbers**. The hand receives a command every 20 milliseconds. Six consecutive commands hold one pose, so a full loop lasts 0.96 seconds. One loop of the hand doesn’t equal one revolution of the pen. Contact and friction determine how far the pen actually turns.

The interesting decision comes before the first command. At release, the simulator supplies six noisy numbers describing the pen’s centre and axis. The program uses just three: an encoded height and two components of the axis. They pick one of 48 ticks in the loop. The hand can start partway through a pose, so the first switch needn’t wait the full 120 milliseconds.

For the rest of the minute, the program never checks where the pen went. The joint servos still track their targets. It’s the higher-level controller that runs without further pen feedback. The 365 bytes don’t include a vision system, a physics engine or the servos.

## Give the hand the wrong observation

We used [Weng’s CPU evaluator](https://github.com/Trinkle23897/beating-neural-nets/blob/bbf62bc062c414a93d293769867ca0a9adfae2ae/unitree/eval.py) on 128 release conditions. The wrist is fixed. The 23 cm, 35 g pen falls from rest. Its centre starts within a 3 cm square above the palm, 35 to 65 cm above the floor. It can point in any horizontal direction, but its pitch stays within 10 degrees of horizontal at release.

The hand has to touch the pen, keep it off the floor for 60 seconds and accumulate at least ten effective net turns. The score measures how the pen’s axis sweeps across the horizontal plane. Reversals cancel and a nearly vertical pen earns little credit. Passing doesn’t require spinning every second.

For a control, we gave each trial the previous trial’s observation, wrapping the last back to the first. That preserved the exact distribution of starting ticks while breaking the link between a tick and the pen about to land.

| Same 16 mm pen and poses | Passes | Rate | Median effective turns on passes |
|---|---:|---:|---:|
| Correct observation | 111/128 | 86.7% | 30.77 |
| Previous trial’s observation | 38/128 | 29.7% | 30.75 |

We lost 76 passes and gained three, including the drop at the start of this article. **Watch only the successful takes and you’d barely notice a difference in the turn counts. Count how often the hand lasts the minute and the gap is enormous.** The scores alone don’t tell us when each failed attempt went wrong.

## Nine saves, nine new misses

We gave the hand its own observation back, then advanced the starting point by a fixed number of ticks. A loop that would have started at tick 36 now began at 37 and wrapped around. The first command still went out at the same instant. **This tests the phase of the motion, not hardware latency.**

| Advance into the loop | Passes | Rate |
|---|---:|---:|
| None | 111/128 | 86.7% |
| 1 tick, 20 ms | 111/128 | 86.7% |
| 3 ticks, 60 ms | 86/128 | 67.2% |
| 6 ticks, 120 ms, one pose | 62/128 | 48.4% |
| 24 ticks, 480 ms, half the loop | 11/128 | 8.6% |

One tick rescued nine failures and cost nine previous passes. The aggregate score hid **18 changes of outcome**. Advancing by half a loop was worse than using the previous pen’s reading.

## What changed for a thicker pen?

![Weng’s video highlights the characters edited for a 10% thicker pen. Percentages refer to his 1,024 drops.](imgs/dex5s-365-byte-pen/thicker.jpg)

Weng increased the diameter from 16 to 17.6 mm and tried two grips. We decoded [the revised policy](https://github.com/Trinkle23897/beating-neural-nets/blob/bbf62bc062c414a93d293769867ca0a9adfae2ae/unitree/365b-thick.py) alongside the original. Both files are 365 bytes. The formula that chooses the starting tick is unchanged. Of the 176 target angles, **62 changed** across 21 joints. The largest adjustment was about 2.4 degrees.

| Pen and grip | [Weng’s 1,024 drops](https://github.com/Trinkle23897/beating-neural-nets/blob/bbf62bc062c414a93d293769867ca0a9adfae2ae/REPRODUCE.md#pen-spinning) | [Our separate 128 drops](sources/dex5s-365-byte-pen/drops.csv) |
|---|---:|---:|
| 16 mm, original grip | 913 (89.2%) | 111 (86.7%) |
| 17.6 mm, original grip | 869 (84.9%) | 113 (88.3%) |
| 17.6 mm, adjusted grip | 923 (90.1%) | 118 (92.2%) |

In our smaller sample, the thicker pen actually gained two passes with the original grip. We didn’t reproduce the decline in Weng’s run. Adjusting the grip rescued ten drops but cost five, a net gain of five. That’s a result for one particular change in diameter.

The **1.3 seconds** in the video covered reading eight seconds of simulated motion with the original pen, computing new angles and writing out the program, according to Weng. The unchanged grip tells us something about tolerance to size variation. The edited grip tests adaptation. Neither result says the controller learned pen spinning from scratch in 1.3 seconds.

## What do 89.2% and 6.9% compare?

![Weng’s comparison of his policy and Unitree’s network with a reference selector on the same random drops](imgs/dex5s-365-byte-pen/comparison.jpg)

On his 1,024 random drops, Weng reports 913 passes for the short program and 71 for Unitree’s network paired with a reference selector. The drops were the same, but only one controller had been developed specifically for this test.

[Unitree’s benchmark](https://github.com/unitreerobotics/unitree_dex5s_pen_spin/blob/c94e1e8496f743f469d14475475166b14923747c/docs/RESULTS.md) starts with the pen in hand and asks the policy to follow ten reference motions. Dropping the pen, straying too far from the reference position or exceeding the tilt limit can all end a trial. Unitree [reports simulated success rates](https://github.com/unitreerobotics/unitree_dex5s_pen_spin/blob/c94e1e8496f743f469d14475475166b14923747c/README.md#4-benchmark-results) of 93.4% without extra disturbances and 86.3% with training disturbances. Weng’s test adds a catch but leaves the spinning technique open. It tells us about transfer to that particular task, not whether eight poses can replace Unitree’s control system.

[The task brief](https://github.com/Trinkle23897/beating-neural-nets/blob/bbf62bc062c414a93d293769867ca0a9adfae2ae/prompts/unitree/TASK.md) allowed the agent to inspect its own trajectories and design a score. Weng says he used Astra 6.3 for the heuristic search and scored attempts using the pen’s position, orientation and rotation. No external reward function was supplied, but there was feedback. The final controller has no neural net; a model still helped write and refine it.

## A nudge at twenty seconds

If the program never looks again, does the slightest nudge knock the pen out?

In [an extra simulation](sources/dex5s-365-byte-pen/push.py) we used the original pen and grip. At 20 seconds we applied a force at the pen’s centre of mass along the world’s positive X axis for 20 milliseconds. The zero-force control matched the original run across all 128 trials. With 0.25 N the same 111 trials passed. At 1 N we lost two. The remaining 109 passes still recorded a median of 5.15 effective turns in the final ten seconds. [Trial data](sources/dex5s-365-byte-pen/push.csv)

As in [Weng’s earlier Go experiment](../2026-12-26/2026-12-26-code-beats-its-author-en.md), the expensive trial and error can happen during development. What surprised us here was the contrast. Starting one pose ahead took the hand from 111 passes to 62. Once the rhythm was established, the same motions could tolerate this particular push. The program never detected the disturbance. The motion, joint servos and contact physics worked together. A different direction, a different moment or a physical hand would need another test.

---

**Scope.** Apple Silicon, Python 3.12.12, NumPy 2.2.6, MuJoCo 3.15.0, [pinned simulation files](https://github.com/Trinkle23897/beating-neural-nets/blob/bbf62bc062c414a93d293769867ca0a9adfae2ae/unitree/README.md), seeds 845230 through 845357. Eight grip and timing runs plus three force runs (including a repeated control) gave us 1,408 scored simulations but only 128 distinct releases. We did not repeat Weng’s 1,024 independent drops, network baseline or policy search. We did not test on hardware. Stills are from his post. [Reproduction instructions](sources/dex5s-365-byte-pen/README.md)

[Replay script](sources/dex5s-365-byte-pen/replay.py) · [Grip and observation data](sources/dex5s-365-byte-pen/drops.csv) · [Timing data](sources/dex5s-365-byte-pen/phase.csv) · [Recount](sources/dex5s-365-byte-pen/summarize.py)
