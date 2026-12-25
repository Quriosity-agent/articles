---
source: https://x.com/haozhang623/status/2136228146013733108
video: https://x.com/BenMildenhall/status/2136197002346263020
date: 2026-12-24
---

# What Would It Take for an AI to Outdo an Expert at Peeling an Orange on Screen?

[中文](2026-12-24-codex-muse-orange.md) · December 24, 2026 · [Hao Zhang’s comment](https://x.com/haozhang623/status/2136228146013733108) · [Ben Mildenhall’s comparison video](https://x.com/BenMildenhall/status/2136197002346263020)

A woman looks down as she peels an orange. Her hands keep working as she glances sideways and smiles. Pause five seconds in. The two versions agree on details as small as the chipped red nail polish and the sliver of peel between her thumb and forefinger.

![At five seconds, the Muse Video 2 reference above and the Codex reconstruction rendered in Blender with Cycles below](imgs/codex-muse-orange/comparison-05.jpg)

*All three frames come from Ben Mildenhall’s 20-second comparison. The second half replays the ten-second performance with a production breakdown in the lower panel.*

Hao Zhang shared the clip with three increasingly ambitious tests for AI agents. Can an agent generalize as well as an ordinary person? Can it deliver an expert’s work faster? Could it do something that would elude even a top expert given all the time in the world?

The second question is surprisingly hard to score here. **The two stopwatches stopped at different milestones.**

## What arrived after 54.6 seconds? What arrived after eight hours?

[NeRF co-first author Ben Mildenhall](https://www.matthewtancik.com/nerf) generated the upper shot with Muse Video 2. He then gave Codex the night to match that specific performance, with one extra condition: the scene had to stand up to another camera angle. Otherwise a video playing on a flat card in 3D space could score perfectly from the front.

Look closely at the labels separating the two panels.

| On-screen measure | Muse Video 2 | Codex (Astra 6.3) with Blender / Cycles |
| --- | --- | --- |
| Time | 54.6 seconds to a result, including 46.3 seconds of inference | 8 hours 24 minutes **to the start of rendering** |
| Cost | $0.80 for ten seconds | $315.37 in estimated API equivalent, about 28% of the weekly allowance |
| Assignment | Generate a convincing performance | Match a specified performance and build a scene that tolerates a camera move |

Divide 315.37 by 0.80 and you get roughly 394. That’s the ratio between an estimate of API-equivalent usage and the listed price of a generation. It says little about the cost of delivering the same job. Mildenhall also reported that his laptop had started queuing roughly 20 hours of renders when he stopped. Adding that projection to the first eight hours would give a fictitious completion time.

For a director who wants a woman smiling to herself as she peels an orange, I’d start with the video model. Now change the brief: “Keep that smile, move the camera half a meter to the right, and give me an insert of her hands.” The first deliverable has become reference footage for a different job.

## Watch the fingers at 13 seconds and the eyes at 15

![The clay pass at 13 seconds shows the fingertips, fruit and hanging strip of peel](imgs/codex-muse-orange/breakdown-13.jpg)

*At 13 seconds, follow the strip of peel down from the pinch point in the clay render.*

One hand supports the fruit. The other pinches a thin flap while the long strip hangs below. From the front, the silhouettes of the peel and the fingertips need only meet to suggest a grip. From the side, you might find half a centimeter of air between them, or a finger passing through the peel. The clay pass shows that the shapes exist. It can’t establish good contact throughout the shot.

![The mesh view at 15 seconds separates the eyes, face and hair](imgs/codex-muse-orange/breakdown-15.jpg)

*The gold eyes are part of the visualization at 15 seconds. Their color isn’t evidence of a defect.*

Mildenhall reported problems with the fingers, the face from other angles and the eyes. He also noted that Codex drew some texture maps from the reference pixels. That’s a familiar technique. The risk is baking in something that ought to change with viewpoint. Paint a window reflection into an eye texture, for instance, and the window may travel with the pupil when the actor looks away. **That’s a failure mode to test, not a diagnosis of this scene’s code.**

Mildenhall also suspected a lack of subsurface scattering. Light enters skin at one point, scatters inside it and emerges nearby, softening the transition into shadow around the nose and cheeks. [Jensen and colleagues’ classic comparison](https://graphics.stanford.edu/papers/bssrdf/) shows how much the material alone can change the look of a face. A better skin shader might soften a waxy cheek. It won’t close a gap between two fingers and an orange.

## A surprise pickup shoot

To test Zhang’s claim, I’d give a human team and an agent the same brief, then hold back three revision requests until both have delivered their first shot.

1. **Move the camera half a meter right.** Keep the action. Inspect the newly visible fingers and check that the torn edge of the peel matches across the cut.
2. **Delay the glance by half a second.** At 24 frames per second that’s twelve frames. The hands and the edit point must stay on their original timing.
3. **Move the window light to the other side.** Do the eye reflections, nose shadow and shadows cast by the fingers on the fruit all respond?

Measure time from the request to an accepted shot, human interventions, total expense and frames with visible errors. My first question would be **what the second usable shot cost**. A reusable scene earns back its setup cost through revisions. That advantage shrinks if every new camera angle requires rebuilding half a face.

Even a sweep would establish Zhang’s second level: expert work delivered faster under specified constraints. A more interesting step toward the third would be an agent developing a new reconstruction method that independent teams could reproduce on unfamiliar performers, lights and camera positions. One beautiful clip cannot establish what a human could never do.

I’d use a video model to find the most affecting smile, then give the hands, the peel and the camera a shared 3D representation wherever continuity matters. If a pixel model finishes the shot, check the contact points and gaze timing against the approved motion. When the director asks for the smile a little later, she shouldn’t have to peel the orange again.

Related: [Blocking camera moves in 3D](../2026-12-18/2026-12-18-ai-video-blockout-en.md) · [Martel: Moving the camera versus changing the set](../2026-12-21/2026-12-21-martel-3d-en.md)
