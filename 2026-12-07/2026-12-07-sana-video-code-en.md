# Can LLMs Replace Video Diffusion? Follow the Orange in NVLabs’ Last Train

[中文](2026-12-07-sana-video-code.md) · [NVLabs / Sana research blog](https://nvlabs.github.io/Sana/Can-LLMs-Replace-Video-Diffusion/) · December 7, 2026

The last train is late. Maya, in a yellow raincoat, makes room on the bench for an older man with a cane. She offers him an orange. He peels it in a long spiral, gives half back and stays on the platform as she boards.

The easiest shot to make beautiful is the close-up of the peel. The easiest beat to lose is **the man giving half back**. Without it, the kindness only goes one way. Three versions of the same six-shot script in the NVLabs study make the difference unusually clear.

![At 18 seconds Maya offers the orange. At 34 seconds the two coded versions show the exchange while the man on the right is still peeling.](imgs/sana-video-code/orange.jpg)

*Top: 18 seconds. Bottom: 34 seconds. Left to right: Fable 5.2 targeting realism, Fable in anime style and MiniMax H3 from text alone. The brief says 40 seconds; the published [three-way comparison](https://huggingface.co/datasets/Efficient-Large-Model/Sana-assets/resolve/main/Can-LLMs-Replace-Video-Diffusion/media/films/story-script.mp4) runs 45 seconds at 24 fps. Times here refer to the file.*

## One script, three results

Fable wrote code to stage the actors and cameras in Blender. The anime version reused the scene with characters adapted from VRoid Studio samples and a cel shader. MiniMax H3 generated shots from text. The two coded versions could carry the same bench, choreography and camera setups from one shot to the next.

In the [team’s shot-by-shot review](https://nvlabs.github.io/Sana/Can-LLMs-Replace-Video-Diffusion/#script-to-film), both coded versions hit the requested beats in all six shots. In H3’s version Maya stands to offer the orange and a second older man appears behind her. The insert skips the handover and goes straight to peeling. He’s still peeling when he should give her half. She boards but never looks back.

| Version of *Last Train* | Visual fidelity / 10 | Consistency / 10 |
| --- | ---: | ---: |
| Fable, aiming for realism | 4.8 | 7.8 |
| Fable, anime | 6.3 | 8.3 |
| H3, text only | 8.3 | 4.3 |

The scores average blind ratings by Claude and Astra (GPT-6.2) on 24 frames per film. The team marked the story beats separately. Anime scored highest for consistency and H3 for fidelity. A still-frame rating can’t tell you how naturally fingers peel an orange. The researchers themselves point out stiffness in the coded motion.

## Let code block the scene, then show it to diffusion

The team gave H3 two more inputs for each shot: a first frame to establish appearance and an untextured moving render from Fable to lay out the blocking and camera path.

![Compare the bench and clock in the wide shots above, then the framing of the offer below.](imgs/sana-video-code/guide.jpg)

*At 4 and 20 seconds. Left to right: Fable, H3 from text, H3 with guidance. [Guided comparison](https://huggingface.co/datasets/Efficient-Large-Model/Sana-assets/resolve/main/Can-LLMs-Replace-Video-Diffusion/media/films/story-last-train.mp4)*

Follow the clock in the top row. The right panel returns to the frontal view of the clock and bench on the left. The middle panel looks past the man at an angle. In the lower right, the camera is already looking at the wall. Guidance helped the opening and closing wides, but H3 still introduced cuts and angles in closer shots. A guide doesn’t lock the framing of a glance or a handoff.

The team also reversed the flow. H3 rendered a pass using Fable’s first version, then Fable watched that pass and revised its own scene. **Both sides below are code renders.** Only the right side had H3 feedback going into round two.

![The man’s coat shows a clearer weave on the right, with similar framing of the bench and wall.](imgs/sana-video-code/feedback.jpg)

*At 12 and 28 seconds. Left: no H3 feedback. Right: after seeing H3. Compare the coat fabric and light on the tiles. [Feedback comparison](https://huggingface.co/datasets/Efficient-Large-Model/Sana-assets/resolve/main/Can-LLMs-Replace-Video-Diffusion/media/films/story-h3-rounds.mp4)*

## When is another round worth it?

In the [Newton’s cradle test](https://nvlabs.github.io/Sana/Can-LLMs-Replace-Video-Diffusion/#physical-dynamics), six values fitted to four seconds of footage predicted all eight collisions in the next four seconds. If a collision lands a frame early, there’s a parameter to revisit. In a drone reconstruction, the lighthouse grounds looked sharp along the original flight path, but trees stretched into streaks from [an unseen angle](https://nvlabs.github.io/Sana/Can-LLMs-Replace-Video-Diffusion/#unseen-content). More iterations don’t supply the missing observation. Diffusion can imagine a plausible view without establishing what was really there.

The [cost table](https://nvlabs.github.io/Sana/Can-LLMs-Replace-Video-Diffusion/#test-time-cost) puts scene and camera reconstruction at $28 initially and $29 in total. Script-to-film went from $62 to at least $853, with 48 hours listed. H3’s $4.80 is a single minute at the quoted 768p API price for one pass. Dividing a multi-round production bill by a one-pass quote would give a misleading cost ratio.

## A handoff for a short drama

[Our glass bear](../2026-12-03/2026-12-03-code-as-pixels-glass-en.md) acquired a lamp. This platform acquired a second man. A good-looking frame can conceal a change in the cast or the props. For the next shoot I’d specify three observable states: Maya holds a whole orange, he takes it, then each holds half.

Block the exchange in an editable scene first. Let the video model try skin, fabric and light. If the handoff disappears, revisit the staging or the cut. If the material looks wrong, try another render. **The strongest case here is for giving code some of the director’s and editor’s work. Photorealistic video still benefits from diffusion.**
