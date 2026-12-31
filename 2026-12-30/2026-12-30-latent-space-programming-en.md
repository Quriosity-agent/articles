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

**First pass: move the camera.** The brief calls for a 32° orbit and a 1.5× zoom. [The demo starts with two views](https://latent-space-programming.github.io/#where-the-code-runs). The close shot supplies the skater and board. A wider shot supplies the background revealed by the turn. The program shifts background features in the VAE encoder while tracking the skater separately to preserve his pose. The move owes as much to what the second camera saw as to the code.

**Second pass: time the light.** The ceiling lamp should flare behind the skater during the spin. The program adds noise back near the lamp so the model can redraw it, using a mask to protect the athlete. During the spin, only selected regions get extra attention to words describing a cool white lamp in 12 blocks of the diffusion transformer (DiT). That puts the location and timing of the change into the computation, rather than asking for a “cool white” look across the shot.

**Third pass: fix the hand.** Review of the lighting pass reveals the yellow speck. The program revises the foreground mask near the hand and adds a local difference back to the saved second-pass latents. The walkthrough shows three selected passes with simplified code. It doesn’t establish a three-try success rate.

![Latent frames 27, 28 and 29 show 104, 104 and 82 changed positions.](imgs/latent-space-programming/repair.jpg)

*From the same [walkthrough](https://latent-space-programming.github.io/media/method-light.mp4) at about 2:11. Latent frames 27, 28 and 29 need not correspond to output video frames with those numbers.*

The patch touched `104 + 104 + 82 = 290` of 154,560 positions, or **0.188%** of the grid. That number tells us how narrow the write was. It doesn’t tell us the area of the finished image that changed, since the decoder can mix neighboring information. Locating the error, computing the mask, decoding and reviewing also cost time.

**Leaving 99.81% of the grid untouched doesn’t imply a 99.81% saving in GPU time.**

## How this differs from Code as Pixels

Both methods can revisit intermediate states, use masks and work without retraining the generator. **The difference is what the code edits directly.** Code as Pixels lets the program draw a proposed change on a legible picture. LSP also lets it change how the model processes the shot at the next step.

| Approach | What the program edits | Where I’d use it |
| --- | --- | --- |
| Conventional compositing | Pixels, masks and layers in existing footage | The shot is locked except for a speck |
| [Code as Pixels](https://arxiv.org/abs/2612.17346) | Decode the current clean-image estimate, edit visible pixels, then re-encode it for sampling | Remove an extra object and draw precise boundaries around what should stay |
| [LSP](https://latent-space-programming.github.io/#skill-library) | Encoder features, noisy latents, attention and state carried across time | Keep a performance while changing the camera or lighting, or preserve an object across an occlusion |

Look again at the [extra sheep in our earlier example](../2026-12-03/2026-12-03-code-as-pixels-en.md):

![Clockwise from top left: the five-sheep preview, grass painted over the fifth sheep, the new render and the edit mask.](../2026-12-03/imgs/code-as-pixels/sheep-masked-reentry.png)

*From the [public Code as Pixels edit history](https://hongyang-du.github.io/code_as_pixels/data/cases/case01_four_sheep_trumpet/tree.json). Look at the grass on the right, then at the clouds outside the mask.*

At step 34 the program gets an estimate of the finished picture. It borrows nearby grass to paint over the fifth sheep. The intention is clear in the upper right, though the grass looks rough. The [sampler](https://github.com/Hongyang-Du/code_as_pixels/blob/eaa126202287f0fec7e51928dfb1166374c8804a/src/code_as_pixels/t2i/engine.py#L204-L235) encodes that draft, returns to the noise level at step 30 and continues generation. In the lower right, even the clouds have changed. This path controls where the edit reenters sampling. It doesn’t permanently lock every other pixel.

Back in the skatepark, the program can specify that only a small region near the lamp should respond more strongly to the lighting instruction while the hand crosses it. Nobody needs to draw the light in every frame first. Conversely, if a sign must preserve every stroke of its lettering, I’d keep the type on a separate layer and composite it at the end. Access to internal states and pixel-perfect delivery are different capabilities.

## What does editing 0.188% save?

**The hand repair reused a saved state. It didn’t have to regenerate the entire clip from random noise. The team hasn’t given a matched GPU timing for that repair.** An editor who receives only the MP4 can encode it again, but that produces a new representation. It doesn’t recover the original noise and intermediate computations.

Three different savings are worth checking:

1. **Fewer steps.** Resume at a checkpoint and skip the earlier steps. This is the easiest saving to count in a log.
2. **Less work per step.** Check whether unchanged regions are skipped *before* model evaluation. In [a separate Code as Pixels image-editing path](https://github.com/Hongyang-Du/code_as_pixels/blob/eaa126202287f0fec7e51928dfb1166374c8804a/src/code_as_pixels/ti2i/renderer.py#L286-L306), the model predicts on the full input before the mask restores the surroundings. Only part of the result survives, but the work is already done. Saving that work in video would require reusing unaffected computation or processing only the patch and the context it needs.
3. **Fewer rejected takes.** If every lighting change risks losing a good performance, the full reroll may take several attempts. Keeping the performance can pay off even if each inference costs just as much.

I added up the [four-sheep edit history](https://hongyang-du.github.io/code_as_pixels/data/cases/case01_four_sheep_trumpet/tree.json). One evaluation is one model computation counted by the sampler. This is **an image example**, not a video benchmark for H3.

| Version | Resume step | Model evaluations | Seconds logged for branch |
| --- | ---: | ---: | ---: |
| First render | 0 | 50 | 47.86 |
| Remove the fifth sheep | 30 | 20 | 21.47 |
| Add a scarf to the leftmost sheep | 30 | 20 | 21.50 |
| Turn the gold trumpet silver | 34 | 16 | 16.46 |
| Total | | **106** | **107.29** |

Removing the sheep took 20 evaluations instead of a fresh 50, a **60%** reduction for that edit. Count the initial render and all three revisions, and four full runs would have required 200 evaluations. The recorded 106 is **47%** fewer. This comparison counts model evaluations. The four branch timers don’t measure total production time from brief to delivery.

For a separate budgeting exercise, take a ten-second video. At $10 for the first take and $10 for each full rerender, five revisions bring the total to $60. Suppose a future system charges $0.30 for adjusting the gaze, $0.50 for lip movement, $1 for wardrobe color, $0.50 for a background prop and $2 for lighting. The total including the first take is **$14.30**. These are invented prices, not LSP rates. If the light changes reflections across an entire glass wall and that edit still costs $10, the total rises to **$22.30**.

For a production decision I’d give two teams the same model, hardware, footage and approval criteria. One rerenders the shot; the other edits from cached states. Log GPU-seconds per attempt, then separately count language model fees, cache I/O and manual cleanup. Compare costs **per approved shot**.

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

## The blockout knows where the key is

Return to [the 3D blockout example](../2026-12-18/2026-12-18-ai-video-blockout-en.md). Someone says the key is lost. The camera circles a picture frame and the audience sees the key taped to the back. The director likes the performance but wants the reveal half a second later.

At 24 frames per second, the key should first appear **12 frames later**. Here’s the workflow I’d build. This is a proposal, not a plug-in released by the LSP team.

1. **Retime the blockout first.** Have the language model adjust the Three.js or Blender camera curve so the camera lingers by the edge of the frame for half a second. The key stays attached to the backing. If the shot length is fixed, recover those 12 frames later in the move. Watch the gray preview to see if the acceleration feels rushed.
2. **Compare the views.** Export camera parameters, depth, surface normals and object IDs for each frame. The ID pass tells you when the key becomes visible. Depth tells you what occludes it. Compare camera paths and flag the newly visible backing, occlusion boundaries and neighboring frames for possible edits. Erasing the key for 12 frames would leave the backing exposed and make the key appear out of thin air.
3. **Translate geometry into generation instructions.** With access to internal states, try moving corresponding background features into the new view, adding noise where the old view had no coverage and using the original actor features as a reference. The new angle may also require a different facial profile and glass reflections. If most of the view changes, regenerate that stretch rather than forcing old pixels to fit.
4. **Check the dramatic beat.** First verify the 12-frame shift in the blockout’s ID pass. Then show the final shot to someone who hasn’t read the script and ask when they recognized the key. The first visible sliver and the moment the audience realizes they’ve been lied to may be several frames apart.

There’s no need to feed Three.js source code directly to the video model. The blockout supplies spatial information that a program can inspect and use. For an example of a network that takes depth and occlusion conditions directly, see [Figure 3 of DepthDirector](https://arxiv.org/html/2601.10214v1#S3.F3). That system was trained for camera retargeting. An arbitrary frozen generator won’t necessarily accept those channels.

## What I’d put in an editable latent project

Alongside the MP4, I’d like to deliver a shot directory like the one below. Call it `shot_042.latent` for discussion. **This is a proposed format, not an existing LSP standard.**

| What to save | What the next editor needs to know |
| --- | --- |
| `source/` Footage, reference frames, dialogue, timecode and frame rate | Which line anchors the half-second delay? |
| `scene/` Blockout, camera curves, object IDs, depth and normals | Which camera can see the key? Is it still attached to the backing? |
| `recipe/` Model and VAE versions, sampler, schedule, prompts, random state and runtime | Which software can interpret these numbers and how was the shot generated? |
| `states/` Selected latent checkpoints, required noise states and references for the actor and motion | Which approved version can we resume without reverse-engineering the final frames? |
| `edits/` Programs, masks over space and time, deltas, parent versions and dependencies | Can we undo a lighting pass without losing the approved camera move? |
| `review/` Approved renders, comparison clips and sign-off notes | Do the face, movement, dialogue timing and props still match after reopening? |

Undo is the hard part. The first version got the camera move approved. The second added a backlight. The third fixed the yellow speck that came with it. Now the director wants the backlight gone. **Subtracting the second edit could leave a correction on a perfectly clean hand.** The project should let us return to the approved camera move, flag the hand repair as dependent on the light and check whether it’s still needed.

I’d archive the footage, blockout, programs and approved renders for the long term, keeping bulky intermediate states at selected milestones. A different generator or encoder may not understand the old latents. A seed alone won’t guarantee pixel-for-pixel reproduction. Even if a future editor has to rebuild the shot, they’ll know which performance was approved, when the key should appear and that the director only wanted to change one light.
