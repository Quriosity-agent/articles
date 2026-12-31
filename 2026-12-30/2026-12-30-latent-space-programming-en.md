---
source: https://x.com/deepakpathak/status/2138320054005686614
project: https://latent-space-programming.github.io/
method: https://latent-space-programming.github.io/#how-it-works
benchmark: https://arxiv.org/abs/2606.18943
date: 2026-12-30
---

# Latent Space Programming: How a Model Removed a Speck Beside a Skater’s Hand

[中文](2026-12-30-latent-space-programming.md) · December 30, 2026 · [Deepak Pathak’s announcement](https://x.com/deepakpathak/status/2138320054005686614) · [Latent Space Programming](https://latent-space-programming.github.io/)

Tony Hawk spins in midair. His hand passes in front of a cool white ceiling light. Follow his fingers and a small yellow speck moves with them. The light works. The camera angle works. That speck shouldn’t be along for the ride.

![The second pass gets the backlight right. A close-up shows a yellow speck moving with the skater’s hand.](imgs/latent-space-programming/speck.jpg)

*From the [team’s walkthrough](https://latent-space-programming.github.io/#how-it-works), about 1:50 in. Original skate footage: [RIDE Channel](https://www.youtube.com/watch?v=TnvPt_a7iOQ).*

A compositor working from the finished shot might track the wrist, draw a small mask and paint out the speck. Astra, the language model editing this shot, has something a compositor working from an MP4 doesn’t: **a saved copy of the numbers inside the video model partway through the previous pass.** It can return to that state, make a local correction and inspect the decoded result.

Deepak Pathak and colleagues call this Latent Space Programming, or LSP. The language model gets permission to run code it writes while generation is underway. That code can read and change intermediate states. The video model’s weights stay fixed.

## Three passes, three places to make an edit

The encoder compresses footage into a smaller grid spanning space and time. Each position holds a set of features rather than an RGB pixel. A denoising network repeatedly updates the representation, and a decoder turns it back into pictures. These intermediate representations vary with the shot. They’re what the program edits.

![The program can move encoder features, re-noise patches, steer attention in the DiT and refine latents before decoding.](imgs/latent-space-programming/diagram.jpg)

*The [team’s diagram](https://latent-space-programming.github.io/#where-the-code-runs) marks four intervention points. The loop underneath matters: revise the program, render, review, then decide what to do next.*

**First pass: move the camera.** The brief calls for a 32° orbit and a 1.5× zoom. Sliding the whole frame would drag the skater along. Instead, the program separates the athlete from the venue in the VAE encoder, moves background features and uses a foreground mask to preserve his pose. The test is whether this particular move works. It doesn’t establish that the program recovered the geometry of the entire venue.

**Second pass: time the light.** The ceiling lamp should flare behind the skater during the spin. In selected layers of the diffusion transformer, or DiT, the program makes regions near the light pay more attention to words describing a cool white lamp. Strengthening those words across the entire picture could change the color of the athlete and venue as well. The useful control here is where and when the words matter.

**Third pass: fix the hand.** Review of the lighting pass reveals the yellow speck. The program revises the foreground mask near the hand and adds a local difference back to the saved second-pass latents. The walkthrough shows three selected passes with simplified code. It doesn’t establish a three-try success rate.

![Latent frames 27, 28 and 29 show 104, 104 and 82 changed positions.](imgs/latent-space-programming/repair.jpg)

*From the same [walkthrough](https://latent-space-programming.github.io/media/method-light.mp4) at about 2:11. Latent frames 27, 28 and 29 need not correspond to output video frames with those numbers.*

The patch touched `104 + 104 + 82 = 290` of 154,560 positions, or **0.188%** of the grid. That number tells us how narrow the write was. It doesn’t tell us the area of the finished image that changed, since the decoder can mix neighboring information. Locating the error, computing the mask, decoding and reviewing also cost time.

**Leaving 99.81% of the grid untouched doesn’t imply a 99.81% saving in GPU time.** To make a cost claim, time both approaches on the same footage and hardware until they produce a shot someone approves.

## How this differs from Code as Pixels

[Code as Pixels](../2026-12-03/2026-12-03-code-as-pixels-en.md) also intervened during generation. In that example the problem was an extra sheep. The distinction is what the program can see and where it writes its changes.

| Approach | What the program edits | Where I’d use it |
| --- | --- | --- |
| Conventional compositing | Pixels, masks and layers in existing footage | The shot is locked except for a speck |
| [Code as Pixels](https://arxiv.org/abs/2612.17346) | Decode the current clean-image estimate, edit visible pixels, then re-encode it for sampling | Remove an extra object and draw precise boundaries around what should stay |
| [LSP](https://latent-space-programming.github.io/#skill-library) | Encoder features, noisy latents, attention and state carried across time | Keep a performance while changing the camera or lighting, or preserve an object across an occlusion |

For one stray speck, I’d still choose compositing. What interests me about LSP is that the approved camera move can survive into the lighting pass, and the lighting can survive into cleanup. That requires access to intermediate states. Adding a coding agent to a service that only accepts uploads and prompts and returns MP4 files won’t give it that access.

## What actually went from 39.8% to 64.9%?

The launch video shows 61.1% on the right. The post says 64.9%. The small print under the orange bar resolves the discrepancy: Sol 6.2 wrote the programs for the chart in the video. The post reports the result with Astra 6.3.

![Sol 6.2 in the launch video: 61.1% on image-to-video and 68.4% on video-to-video.](imgs/latent-space-programming/dpscore.jpg)

*From the [launch video](https://x.com/deepakpathak/status/2138320054005686614) at about 1:07. The [full project table](https://latent-space-programming.github.io/#physics-scores) below uses MiniMax-H3 throughout.*

| Test | Base model | With Sol 6.2 | With Astra 6.3 | Astra gain over base |
| --- | ---: | ---: | ---: | ---: |
| Physics-IQ Verified, image to video | 39.8% | 61.1% | 64.9% | +25.1 percentage points |
| Physics-IQ Verified, video to video | 47.9% | 68.4% | 72.2% | +24.3 percentage points |
| World Models’ Last Exam, physics | 54.9% | 70.2% | 70.5% | +15.6 percentage points |

[Physics-IQ Verified](https://arxiv.org/abs/2606.18943) aggregates scores across samples and metrics. A score of 64.9% doesn’t mean that 65 out of 100 film shots will pass review on the first try. These are the team’s results. I haven’t independently run the benchmark.

Both coding models used high reasoning effort and up to five iterations. The previous best scores listed for the two Physics-IQ tracks were 55.1% for Cosmos3-Super and 66.1% for Odyssey-3 Pro. Each used language-model assistance with the descriptions and an algorithm to select one of eight videos. **Five program revisions and eight candidate renders are not matched compute budgets.** The training-free claim concerns the generator’s weights, not the number of inference calls.

For editors, [IVEBench](https://latent-space-programming.github.io/#football) is closer to the job. Instructional video editing scores rose from 0.698 to 0.733 on short clips and from 0.703 to 0.756 on long clips. Those gains are on a different scale from the physics scores.

In the [audio experiments](https://latent-space-programming.github.io/#sound), the program controlled when sounds occurred, how long they lasted and how often they repeated. With AudioX-MAF, count error on AudioTime fell by 38% and duration error by 34%. Those metrics can tell you whether three knocks turned into four. They can’t tell you whether the door sounds like wood.

## A walk through 16 phone photos

![A hand reaches for a cup after a pickup instruction in the campus walkthrough.](imgs/latent-space-programming/campus.jpg)

*From the [launch video](https://x.com/deepakpathak/status/2138320054005686614). The team says it started with 16 phone photos and used neither a 3D reconstruction model nor a simulator for this scene.*

The [campus demo](https://latent-space-programming.github.io/#scene) takes us down a corridor and lets us reach for a cup. The specified route and interactions make a coherent experience. I’d add a test: take the cup to the other end of the hall and return by another route. Is there still a cup on the original table? From a different angle, is the empty spot in the same place?

The [long-sequence experiments](https://latent-space-programming.github.io/#chess) offer a clue. In chess, the program kept a record of the board position outside the picture. When extending a clip, it carried clean latents forward so the generator had a visual reference. As pieces moved, the program steered attention back to earlier views of them. **Where a piece belongs and what it looks like can live in separate records.**

I’d try this on a shot and reverse shot. Someone picks up a cup. Cut to the other actor, then back. The director wants the camera on the opposite side. Change one thing at a time and log whether the cup reappears on the table, switches hands or costs the actor a facial expression. Then count minutes of rework. The team’s [failure examples](https://latent-space-programming.github.io/#limitations) show why a human still needs to watch: the language model missed trouble in crowd faces and around players’ heads during a camera move.

The feature I’d most like in an editor is the ability to save three decisions separately: keep the performance, keep the camera move, revise the light. The next time a director changes a lamp, the actor shouldn’t have to perform all over again, even if the actor was generated in the first place.
