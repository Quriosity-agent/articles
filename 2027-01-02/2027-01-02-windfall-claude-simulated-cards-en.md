---
source: https://github.com/donghaozhang/windfall
canonical: https://github.com/geerlingguy/windfall
blog: https://www.jeffgeerling.com/blog/2026/windfall-gpu-driver-for-macos/
revision: 8607fbd713211e6e2e3b6c0801b269196ab97c3d
date: 2027-01-02
---

# Every Simulated Card Passed, Then the Real One Stopped: What Did Claude's GPU Driver Miss?

[中文](2027-01-02-windfall-claude-simulated-cards.md) · [Windfall](https://github.com/geerlingguy/windfall) · [My fork](https://github.com/donghaozhang/windfall) · [Test scripts and results](sources/windfall-claude-simulated-cards) · [Previous article: eGPU benchmarks and costs](2027-01-02-windfall-mac-mini-egpu-en.md)

Windfall is an open-source driver that lets Macs, and even a Raspberry Pi 5 running macOS, use AMD and Nvidia graphics cards. [A commit from January 2](https://github.com/geerlingguy/windfall/commit/56cc668bf28abf8f553cedac6544fb3ee1f9519f) describes what happened when an RX 7600 was started in a Raspberry Pi for the first time. Its firmware loaded, and the card's power controller answered. Then the program reported `NOT RUNNING` and stopped halfway.

The same code had passed every check on a simulated card. I went back to the version before the fix and ran those checks again. They still all pass.

The problem was one address. When the power controller is up, it sets a flag. The driver looked for it at `0x3b10024`; this card keeps it at `0x3b10028`. The simulated card didn't object, because it kept the flag at `0x3b10024` too.

![The driver reads the flag at 0x3b10024. The simulated card keeps it there, but a real RX 7600 has it at 0x3b10028](imgs/windfall-claude-simulated-cards/address-en.svg)

*Figure: drawn from that commit, which also fixed it. The right address was in [Linux 6.18's source](https://github.com/torvalds/linux/blob/v6.18/drivers/gpu/drm/amd/pm/swsmu/smu13/smu_v13_0_7_ppt.c#L71) all along. The driver and the simulated card had both used the one for a neighboring chip.*

Claude wrote the driver, and Claude wrote the simulated card. **When code and test copy the same wrong answer, a pass only shows that they agree with each other.** Anyone who lets an AI write both will run into this sooner or later. So I took Windfall to my M4 Pro Mac mini and broke it on purpose, hundreds of times, to see how big that blind spot is.

## Who wrote this driver?

[The previous article](2027-01-02-windfall-mac-mini-egpu-en.md) covered speed and cost. This one is about how the code came to be. Leaving out merges, the repository has 1,670 commits. Claude is the author of 1,583, or **94.8%**. Of the other 87, 73 name Claude as co-author. Only 14 don't mention it at all.

![Commits per day in Windfall: 1,670 in 13 days, 1,583 of them authored by Claude](imgs/windfall-claude-simulated-cards/commits-en.svg)

*Figure: counted from the history at `8607fbd7` ([data](sources/windfall-claude-simulated-cards/commits-per-day.csv)). The commits name 146 Claude sessions, as many as 11 of them overlapping.*

Those 13 days didn't start from a blank page. Six minutes after the repository was created, it had taken in GPU code from two other projects, Pectin and macos-on-ampere, and held about 37,000 lines. The version I read has about 206,000, including documentation and tests.

People weren't absent either. In [the blog post](https://www.jeffgeerling.com/blog/2026/windfall-gpu-driver-for-macos/), Jeff Geerling describes testing a dozen cards in three Macs through about 40 rounds of the driver. All 478 merged pull requests went in through Geerling's account, half of them within 68 minutes of being opened, and GitHub shows no formal review on any. That doesn't mean nobody looked. But line-by-line human review probably isn't the main safeguard here.

The repository's [rules for coding agents](https://github.com/geerlingguy/windfall/blob/8607fbd713211e6e2e3b6c0801b269196ab97c3d/AGENTS.md) are short and specific. Register names and values come from Linux, Mesa or Nvidia's published headers, never from memory, and if one can't be found, the agent has to say so. Pull requests have to say what ran on a real card and what only ran in a simulator.

## No card? Write one

To a driver, a graphics card looks like a cabinet of numbered drawers called registers. Writing a number into one gives an order. Reading one shows the card's state. Go through a long list of them in the right order, and the card wakes up.

[The simulated card](https://github.com/geerlingguy/windfall/blob/8607fbd713211e6e2e3b6c0801b269196ab97c3d/amdgpu/gfx11_sim.cpp) is a program that plays the cabinet. The driver is the real code, but everything it writes lands in the fake drawers. Nearly 40 rules cry foul: firmware in the wrong order, a command queue opened before memory is ready, an address outside the card's own memory. It also plays sick. Of its 13 scenarios only one is a healthy card. In the other 12, one thing is off each time, such as firmware that never finishes loading or a shader with one wrong result, and the driver has to notice.

It's quick, too. For each of four AMD generations, building and running all of it took 12 to 24 seconds on my machine. After a change, Claude can find out whether the order still holds without waiting for someone to plug in a card.

That's how RX 7600 support came about. On January 1, someone asked [in an issue](https://github.com/geerlingguy/windfall/issues/510) about the GPD G1, an external graphics box with the same chip. An hour and 43 minutes later Claude, posting from Geerling's account, offered a build to try, and was frank about it: no real card had run it, it had only passed against a simulated one, and theirs could be the first. The next day it was back: **skip yesterday's build, it stops partway through the start.**

The simulated card had still earned its keep. On the first real start, [that one flag](https://github.com/geerlingguy/windfall/blob/8607fbd713211e6e2e3b6c0801b269196ab97c3d/docs/porting.md#example-navi-33-rx-7600-rx-7600m-xt-gpd-g1) was the only thing in the wrong place.

## I broke it 452 times

How many mistakes does the simulated card really stop? With [a script](sources/windfall-claude-simulated-cards/mutate.py), I went through the start-up code for the RX 7700 XT's chip, broke one thing at a time and ran the project's own simulator to see whether it complained.

| What I broke | Times | Noticed |
|---|---:|---:|
| One register write left out | 140 | 32 |
| An address one register off, in the driver only | 156 | 35 |
| The same wrong address in driver and simulated card | 156 | 13 |

In fairness to the simulator, 45 of the 140 missing writes make no difference in the simulation to begin with: 7 never run there, and 38 write what the register already held. Of the other 95 it noticed 32, about a third. Most of those it let through are settings for caches, default addresses and clocks, which it stores without comment. [The top of the file](https://github.com/geerlingguy/windfall/blob/8607fbd713211e6e2e3b6c0801b269196ab97c3d/amdgpu/gfx11_sim.cpp#L2-L4) says plainly that it can't tell whether real hardware agrees. Would a real card trip over a missing one? I don't have a card, so I can't say.

The last two rows matter most. They cover the same 156 registers. With the mistake in the driver alone, 35 were noticed. If the header they share is wrong, driver and simulated card go wrong together, and only **13** were noticed. The 22 that went quiet are the RX 7600 kind.

## What if the test has its own source?

In the same repository, the [simulated Nvidia card](https://github.com/geerlingguy/windfall/blob/8607fbd713211e6e2e3b6c0801b269196ab97c3d/nvidia/gsp_sim.cpp#L2-L5) is built differently. It keeps its own copy of the offsets in the firmware's data structures and doesn't take them from the driver's header, precisely so that a mistake in the header shows.

So [I broke that header](sources/windfall-claude-simulated-cards/mutate_nvidia.py) as well, swapping two neighboring fields at a time. Of 137 possible swaps, 40 make no difference to the driver. Of the remaining 97, the simulator caught 84, and the compiler stopped another 10, because the header also states some sizes and positions as fixed numbers. **Only 3 got through.**

![The three AMD tests were noticed 23%, 22% and 8% of the time, and swapped fields in the Nvidia header 97%](imgs/windfall-claude-simulated-cards/caught-en.svg)

*Figure: every single result is in the tables for [AMD](sources/windfall-claude-simulated-cards/amd-start-up-mutations.csv) and [Nvidia](sources/windfall-claude-simulated-cards/nvidia-header-mutations.csv). I broke different kinds of things in each, so this doesn't compare the quality of the two drivers.*

Claude wrote most of both simulators. The main difference is where the right answers come from. It only helps if the two copies really are made separately, of course. Write the same misunderstanding down twice, and both will be wrong together.

An outside source also brought another difference on the RX 7600 to light. The firmware for its security processor has one more security table than the neighboring chip's. The simulated card works with made-up firmware files, so it couldn't know. [Checking against the real files](https://github.com/geerlingguy/windfall/pull/518) from linux-firmware showed it at once.

## 49.8 tokens per second, and every one a comma

Wrong answers can still score well, as the project found out for itself. On December 30, it turned out that Qwen4 35B wrote nothing but commas on an RTX A2000 and an RTX A4000. Offsets in shaders had been [cut to 32 bits](https://github.com/geerlingguy/windfall/pull/379), so with more than 4 GiB of weights the card read from the wrong place.

| Card and computer | Writing only commas | After the fix |
|---|---:|---:|
| RTX A2000, M4 Mac mini | 23.2 | 32.7 |
| RTX A4000, Ampere Altra | 49.8 | 45.5 |

*Tokens per second with UD-IQ2_XXS, from [the project's list of reruns](https://github.com/geerlingguy/windfall/issues/382). Some of the reruns also use faster settings.*

The benchmark only keeps time. It doesn't look at what the model writes, and nothing about 49.8 looks suspicious. It's even faster than the correct run. The project then marked every doubtful result for a rerun, and each time the model has to write some text, which gets read before the number counts. At the version I looked at, 11 reruns were still open. The Qwen3-Next result in my previous article was measured after the fix, so it stands.

## Without a card, you can still compile Blender for it

One thing can be settled without any card: whether the software you use gets through the compiler. Windfall's own, which builds on Mesa's back ends, turns Metal programs into the card's machine code right on the Mac.

I began with the smallest useful line, `y[i] += a * x[i]`. For an RX 9070 XT, the heart of it is five instructions:

```text
global_load_b32  v1, v0, s[2:3]     read x[i]
global_load_b32  v2, v0, s[0:1]     read y[i]
s_wait_loadcnt   0x0                wait for both
v_fmac_f32_e32   v2, s4, v1         y += a * x
global_store_b32 v0, v2, s[0:1]     write y[i] back
```

I read these back out of the machine code with LLVM's disassembler, and they match what Windfall prints itself.

Then the real thing. The project tests with Blender 4.2.0, and my Mac has 5.1.2. Blender ships the Metal source of its Cycles renderer inside the app, so I compiled that:

| Card | Programs compiled | Largest one |
|---|---:|---:|
| RX 7700 XT | 75 / 75 | 7.9 MB |
| RX 9070 XT | 75 / 75 | 8.4 MB |
| RTX 30 series | 75 / 75 | 21.5 MB |
| RTX 50 series | 75 / 75 | 23.1 MB |

This is the general version, without hardware ray tracing. A program that compiles may still compute the wrong thing, or run slowly. But before buying a card for a newer Blender, a few minutes of [compiling](sources/windfall-claude-simulated-cards/compile_all.py) at least rules out the earliest way to fail.

## When an AI writes more code than I can read

I'd add three rules.

1. **The right answers in a test need a source of their own.** Have the AI list the file and line behind every important number, one column for the code and one for the test. Where both columns name the same source, I look first.
2. **When everything passes, break something and run it again.** Breaking this code 452 times took 10 minutes of machine time. If nothing you do to a part makes a test fail, nobody is watching that part.
3. **Read what it produced, not just the score.** A model that writes only commas can still do 49.8.

As for that RX 7600: with one address corrected, it drew the macOS desktop on the Raspberry Pi 5, and the project reports all 203 of its Metal checks passing. **A simulated card can cover most of the road. The last step still takes a real one.**

---

**About the tests:** run on January 3, 2027, on an M4 Pro Mac mini (48 GB, macOS 27.2.1) with version `8607fbd7`. I connected no card, installed no driver and left SIP on. Every result from a real card comes from the project's own records. The project runs its simulators on Linux. To redo the work on this Mac, I had to get past three things. The build script uses `wait -n`, which macOS's own bash 3.2 doesn't know. Two names in the Nvidia simulator clash with system headers. And Windfall's compiler expects a change in LLVM one version too early, at 22. I used [a patch](sources/windfall-claude-simulated-cards/run-on-a-mac.patch) for these in my test copy only and left the start-up code alone. One check in the Nvidia simulator's `--ga106` part depends on the order in which work finishes and fails now and then, so the tests with a broken header ran only the `--ad103` and `--gb202` parts. Claude wrote the test scripts and the first draft of this article, which judges code that Claude wrote. Please take that into account.
