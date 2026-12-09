# One Blue Truck, Three Truck Beds: Where Does Atlas Start Imagining?

Start with the front wheel and the driver's door of the blue truck below. They stay put across the three rows. Now look at the rightmost column: one truck carries a red sign, another has a balloon dog beside it, and a third has a bed full of pumpkins. The input photos and requested camera path are the same in each row. Only the text prompt changes. Which version records what was actually there? The photos establish where the truck stood, but they don't settle everything behind its sideboards.

![The same truck photographed from several angles, followed by three prompted sequences ordered by overlap with the input views](imgs/atlas-view-synthesis/figure-10.png)

*Source: World Labs, [Atlas paper, Figure 10](https://worldlabs.ai/papers/atlas.pdf#page=8). Columns run from high to low overlap with the input views, not from earlier to later in time.*

## One prediction task, two kinds of answer

[Our earlier look at Atlas](../2026-09-01/2026-09-01-worldlabs-atlas-spatial-intelligence-world-model-en.md) focused on camera control. The [technical report](https://worldlabs.ai/blog/atlas-paper) gets at a harder question: when the camera moves, what makes a detail persist?

Atlas learns to synthesize a view from a requested camera given views it already has. It generates views autoregressively, so an output can condition later views; within each new view, diffusion produces the image by denoising. Several photos constrain where the driver's door belongs. Far fewer constrain the contents of the truck bed. Several completions can fit that evidence, leaving room for the text prompt. Reconstruction and generation share a prediction task here. That doesn't give the viewer a label saying which pixels were observed and which were invented.

The camera encoding, **RICE** (Rigid Invariant Camera Encoding), gives an image patch a viewing ray and lets attention use the relative geometry of pairs of rays. Changing the world's coordinate origin or rotating its axes doesn't change where the camera stood relative to the truck. The encoding respects that distinction. Working with rays also lets a fisheye camera use its own pixel-to-ray mapping instead of pretending it has a pinhole lens. RICE specifies where to look; it carries no evidence that there were pumpkins there.

## Does learning to render help a model measure?

The team further trained the generator to predict depth maps and renderable 3D Gaussian splats, calling the result **Atlas-3D**. Appendix Table G4 isolates an interesting comparison. Both models have 5B parameters and ultimately train on depth. Only the second goes through a novel-view synthesis stage after text-to-image pretraining. The metric is mean absolute relative depth error (AbsRel); lower is better.

| Pretraining before depth prediction | Five-dataset mean | ETH3D | KITTI |
|---|---:|---:|---:|
| Text to image | 0.0877 | 0.102 | 0.123 |
| Text to image, then view synthesis | 0.0630 | 0.0261 | 0.185 |

The average error fell by about **28%** relative to text-to-image pretraining alone. Occlusion and parallax offer a plausible reason: cues that help a model draw an object from the next camera position can also help locate its surface. But KITTI went the other way. The experiment shows useful transfer on average, not a universal gain in measurement accuracy. These are 5B ablation results, not scores for the final 14B model.

For a storyboard artist, the three truck beds are three options. For someone documenting the site, they tell you where to take the next photograph: walk around the truck instead of taking another picture of the door. The authors also report drift over long rollouts and flicker at high frame rates. Their [announcement](https://x.com/ychngji6/status/2130381069740597473) schedules code and weights for early 2027. The results above come from the paper, not an independent reproduction or a measurement of the [online demo](https://atlas.worldlabs.ai).
