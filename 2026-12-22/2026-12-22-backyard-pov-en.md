---
source: https://github.com/RezAIT00/agent-demos/tree/main/prompts/backyard-pov
scene: https://github.com/RezAIT00/agent-demos/releases/tag/backyard-pov-scene
date: 2026-12-22
---

# Backyard POV: How 20 AI Agents Kept One Blender Scene Consistent for 60 Seconds

[中文](2026-12-22-backyard-pov.md) · December 22, 2026 · [Project](https://github.com/RezAIT00/agent-demos/tree/main/prompts/backyard-pov) · [Film](https://github.com/RezAIT00/agent-demos/blob/d913075819323a6cda208ba3755c515f49295f4c/prompts/backyard-pov/generations/opus-5.6-claude-code-team/backyard-pov.mp4)

At 5.3 seconds the back door is closed, with light from the garden coming through the glass. At 42.1 seconds the walker looks back across the lawn. The doorway is now a dark rectangle. Back inside, the door still swings inward, and the same garment hangs beside it.

![The door from the kitchen at 5.3 seconds and from the garden at 42.1 seconds](imgs/backyard-pov/return.jpg)

*All four sets of frames here come from RezAIT00's published Backyard POV. I checked the MP4: 1920 × 1080, 30 fps, 1,800 frames, 60 seconds, with stereo audio.*

An orchestrator directed 20 Claude Opus 5.6 agents making a first-person walk in Blender. The creator reports no camera footage and no video generation model. **The door stays in place because it was built once. The harder problem was getting the house, camera, sound and body teams to agree on how far it had swung at any given frame.**

## Twenty briefs, one origin

The [shared brief](https://github.com/RezAIT00/agent-demos/blob/d913075819323a6cda208ba3755c515f49295f4c/prompts/backyard-pov/prompt.md) makes a surprisingly important demand: agents have to inspect their work in the assembled shot. A beautiful tree on its own isn't enough. What matters is how much sunlight its branches block when the walker looks up.

The [floor plan](https://github.com/RezAIT00/agent-demos/blob/d913075819323a6cda208ba3755c515f49295f4c/prompts/backyard-pov/generations/opus-5.6-claude-code-team/source/core/layout.py) puts the origin at the center of the back threshold. Units are meters. Positive Y leads into the garden, negative Y into the house. Only the orchestrator edits this file. Specialists publish separate parts, an assembly script links them, and render requests go through a shared queue.

This saves everyone from repeatedly describing which side of the door the kitchen is on. As the camera moves outside, left and right in the picture can change without anything changing its world coordinates.

## At 12 seconds the door opens and the eye closes

I matched the [door animation data](https://github.com/RezAIT00/agent-demos/blob/d913075819323a6cda208ba3755c515f49295f4c/prompts/backyard-pov/generations/opus-5.6-claude-code-team/source/core/door.json) to the [event timeline](https://github.com/RezAIT00/agent-demos/blob/d913075819323a6cda208ba3755c515f49295f4c/prompts/backyard-pov/generations/opus-5.6-claude-code-team/source/core/events.json). Together they explain a peculiar moment in the shot.

| Time | Scene state |
|---|---|
| 10.80 s | The lever starts moving down while the door stays shut. |
| About 11.23 s | The door starts to pull free of its seal. |
| 12.00 s | The door is open 45.2°, the lever is level again, and the picture is almost black. |
| 12.97 s | The door reaches its stop and then rebounds. |
| 42.10 s | Looking back from the garden, the door is still open about 97°. |

![Frames at 10.8, 12, 13 and 15 seconds, including the dark second frame](imgs/backyard-pov/threshold.jpg)

*The second panel isn't a missing frame. A blink starts on frame 357, closes on 360 and opens on 368. Another blink crosses the lower right panel.*

The eyelid blocks our view, but the sound continues. The [audio engine](https://github.com/RezAIT00/agent-demos/blob/d913075819323a6cda208ba3755c515f49295f4c/prompts/backyard-pov/generations/opus-5.6-claude-code-team/source/audio/engine.py) converts the angle of the door into the open area of the doorway. That area and the position of the listener relative to the threshold help determine how much of the garden reaches the soundtrack. Outside sounds can start filtering in before the walker crosses the threshold.

This is the part of the project I'd reuse first. Change the swing, update the motion record and rerun the dependent stages. Picture and sound have a common clock. Telling two agents to make a door open naturally would leave them guessing about each other's timing.

## Why the camera feels like a person

The [camera script](https://github.com/RezAIT00/agent-demos/blob/d913075819323a6cda208ba3755c515f49295f4c/prompts/backyard-pov/generations/opus-5.6-claude-code-team/source/work/CAMERA/build_camera.py) starts with footfalls, works out body and neck positions, then adds gait, breathing and sway. The gaze gets to a target before the head catches up. The view rises and falls without inheriting every movement of the body.

Brightness changes have a delay of their own. The [adaptation script](https://github.com/RezAIT00/agent-demos/blob/d913075819323a6cda208ba3755c515f49295f4c/prompts/backyard-pov/generations/opus-5.6-claude-code-team/source/post/adapt.py) reads luminance and gaze information, mixes fast and slow responses, and writes [per-frame eye parameters](https://github.com/RezAIT00/agent-demos/blob/d913075819323a6cda208ba3755c515f49295f4c/prompts/backyard-pov/generations/opus-5.6-claude-code-team/source/core/eye.json) in advance. Here are four samples I read from that file:

| Time | View | Simulated pupil | Exposure adjustment |
|---|---|---:|---:|
| 0.6 s | Seated indoors | 4.84 mm | +1.37 EV |
| 20.1 s | Looking down at the lawn | 3.17 mm | −2.35 EV |
| 27.0 s | Looking up into the canopy | 3.10 mm | −2.60 EV |
| 58.6 s | Back indoors | 4.53 mm | +0.67 EV |

![The maple canopy at 27 seconds and the view back out at 58.6 seconds](imgs/backyard-pov/light.jpg)

These are artistic simulation parameters, not physiological measurements. Precomputing the curve also solves a production problem. If a render dies overnight, you can pick up frame 811 without rendering the preceding 810 finished pictures to reconstruct the eye's state.

## Was the grass written in code?

![Shoes, blades of grass, sparse ground and moving shadows at 20.1 seconds](imgs/backyard-pov/shoes.jpg)

Partly. The creator reports about 26,700 scattered clumps. The [model and scan credits](https://github.com/RezAIT00/agent-demos/blob/d913075819323a6cda208ba3755c515f49295f4c/prompts/backyard-pov/generations/opus-5.6-claude-code-team/CREDITS-models.md) document external models, textures and scans, including assets that were tried and discarded. The list cannot tell us how many textures appear in the finished film.

The [lawn script](https://github.com/RezAIT00/agent-demos/blob/d913075819323a6cda208ba3755c515f49295f4c/prompts/backyard-pov/generations/opus-5.6-claude-code-team/source/work/LAWN/build.py) does something static assets can't. Nearby blades bend over roughly four frames as a sole lands. When the foot lifts they spring partway back, then recover more slowly. Distant leaves, nearby grass, indoor curtains and wind sounds draw on [one wind function](https://github.com/RezAIT00/agent-demos/blob/d913075819323a6cda208ba3755c515f49295f4c/prompts/backyard-pov/generations/opus-5.6-claude-code-team/source/core/wind.py).

Sound has physical sources too. The creator provides [recording credits and licenses](https://github.com/RezAIT00/agent-demos/blob/d913075819323a6cda208ba3755c515f49295f4c/prompts/backyard-pov/generations/opus-5.6-claude-code-team/CREDITS-sound.md) and reports mixing 61 real recordings. Making a film without a video generation model is entirely compatible with using existing assets. Code lets materials from different sources respond to the same footstep or gust.

## What did a minute cost?

The [generation log](https://github.com/RezAIT00/agent-demos/blob/d913075819323a6cda208ba3755c515f49295f4c/prompts/backyard-pov/generations/opus-5.6-claude-code-team/generation.json) puts the first assignment at 18:40, render approval at 21:18 and completion with sound at 01:59 the next morning. That's **7 hours and 19 minutes**, excluding subsequent QA. The [production notes](https://github.com/RezAIT00/agent-demos/blob/d913075819323a6cda208ba3755c515f49295f4c/prompts/backyard-pov/generations/opus-5.6-claude-code-team/NOTES.md) put the final render at about 4 hours and 36 minutes. One RTX 3090, shared with another project, ran Blender Cycles at 48 samples with denoising. The average was about 9.2 seconds of wall time per frame.

I recalculated the 20 workers' usage at the prices recorded in the log:

| Category | Tokens | Estimated cost |
|---|---:|---:|
| Uncached input | 6,074 | $0.02 |
| One-hour cache writes | 14,393,869 | $115.15 |
| Cache reads | 663,475,679 | $132.70 |
| Output | 4,225,090 | $84.50 |
| Total | 682,100,712 | **$332.37** |

**97.3%** of those tokens were cache reads. The agents didn't write 682 million new tokens. And $332.37 is a list-price estimate for the workers alone. It excludes the orchestrator, GPU, human labor and subsequent QA. Dividing by 60 gives $5.54 per second, but comparing that with a delivered-video quote would leave out several costs.

## What can you actually revise?

The [separate Blender release](https://github.com/RezAIT00/agent-demos/releases/tag/backyard-pov-scene) is about 1.08 GB. Keep the extracted directory together and open the main file in Blender 5.2 or newer. It links 14 scene parts and includes textures. The release recommends about 19 GB of free memory and 6 GB of video memory for rendering. Cloning the repository alone doesn't give you that scene. Rendering the scene alone doesn't give you the blinks, glare, soft edges or soundtrack.

I inspected the public film, source and frame data without rerendering the full project. The creator also documents a mid-production decision to keep hands out of view. The lever turns off screen, and the door frame dominates the picture for about two seconds. The shot handles spatial continuity well but sidesteps a close view of fingers working the handle.

My first revision request would be: **open the door half a second later and keep everything else as close as possible.** At 30 fps, that's a 15-frame change involving the latch, door, gaze, footfalls and sound. Working out which files have to change and which frames can be kept would tell us how well this production survives a director's notes.

Related: [Can a 3D blockout preserve space after a 180° camera turn?](../2026-12-18/2026-12-18-ai-video-blockout-en.md)
