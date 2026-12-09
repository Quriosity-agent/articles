# One Blue Truck, Three Truck Beds: Where Does Atlas Start Imagining?

Start with the front wheel and the driver's door of the blue truck below. They stay put across the three rows. Now look at the rightmost column: one truck carries a red sign, another has a balloon dog beside it, and a third has a bed full of pumpkins. The input photos and requested camera path are the same in each row. Only the text prompt changes. Which version records what was actually there? The photos establish where the truck stood, but they don't settle everything behind its sideboards.

![The same truck photographed from several angles, followed by three prompted sequences ordered by overlap with the input views](imgs/atlas-view-synthesis/figure-10.png)

*Source: World Labs, [Atlas paper, Figure 10](https://worldlabs.ai/papers/atlas.pdf#page=8). Columns run from high to low overlap with the input views, not from earlier to later in time.*

## From the driver's door to the tailgate

**Base Atlas takes a camera pose and synthesizes the view.** In a Three.js renderer, the truck already exists as geometry; moving the camera projects that geometry into a different image. Atlas doesn't need that intermediate truck model. It takes reference images and a target camera and predicts what the camera would see. That's what the camera controls in [our earlier article](../2026-09-01/2026-09-01-worldlabs-atlas-spatial-intelligence-world-model-en.md) specify.

Suppose we have one photograph from the front left. We want a side view, then a view from behind.

1. **Place the side camera.** Its position, orientation and lens determine a viewing ray for each image patch. Atlas's camera encoding, **RICE**, lets attention use the relative positions and directions of rays to look for relevant patches in the photograph. A ray supplies a direction, not a depth. By itself it cannot say whether it hits the door or the seat behind it.
2. **Generate the side view.** The reference photograph stays clean. The target starts as noise in the model's image representation. Atlas denoises it repeatedly, conditioned on the target camera and available views. The distilled model used for most paper results takes eight steps to produce **one image**, not eight frames of video. The photographed handle constrains the new door; the newly visible inside of the truck bed has to be inferred.
3. **Keep that view when moving to the rear.** Once the side view is complete, it becomes a reference too. The model caches attention features from completed views (the KV cache), so it can use the photograph and the synthesized side view without processing them again from scratch. An invented detail can now persist: a later image inherited it, not because another camera independently observed it.

![Atlas task sequences, with the first row showing a clean input, a finished view, a view being denoised and a view not yet generated](imgs/atlas-view-synthesis/view-blocks.webp)

*Read the top row: teal is input, orange is output. Only the current view is noisy; the completed ones to its left remain available as references. Source: [World Labs technical report companion, corresponding to Figure 2](https://worldlabs.ai/blog/atlas-paper).*

### Playback order is not generation order

Side first, rear second is only one schedule. Consider seven cameras along a path from A to G, with a photograph at A. Atlas can generate B, C, D and so on. Or it can **generate key views D and G first**, then fill in B and C in one segment and E and F in another. When generating C, it can consult D: that view appears later in the movie but already exists in memory. “Autoregressive” refers to the order the model *makes* the views, not the order someone *watches* them. Shared key views help limit drift on long paths without eliminating it.

![Sequential, bit-reversal and hierarchical generation schedules for the same seven cameras](imgs/atlas-view-synthesis/rollout-orders.webp)

*Read the bottom row: after D and G are set, the two segments can be filled in parallel. The point cloud above is there to show the reader where the cameras are, not as an input required to generate each frame. Source: [World Labs technical report companion, corresponding to Figure 4](https://worldlabs.ai/blog/atlas-paper).*

### When is there an actual 3D scene to render?

**Atlas-3D** provides a separate route for a viewer that needs a freely navigable scene. Given posed views, it predicts depth for each pixel. That supplies the missing piece of the viewing ray: how far along it is the surface? Camera and depth together place the pixel in 3D. A second prediction branch supplies a position offset, color, opacity, scale and orientation to represent the surface with renderable Gaussian splats. Once that asset exists, a renderer can project the **same splats** from successive cameras without running diffusion again. A smooth orbit video, by itself, doesn't establish that you have such an asset. [Paper, §3.3.](https://worldlabs.ai/papers/atlas.pdf#page=4)

## Does learning to render help a model measure?

Depth error gives us a way to test what the model learned about spatial relationships. Appendix Table G4 compares two 5B models: both ultimately train on depth, but only the second goes through novel-view synthesis after text-to-image pretraining. The metric is mean absolute relative depth error (AbsRel); lower is better.

| Pretraining before depth prediction | Five-dataset mean | ETH3D | KITTI |
|---|---:|---:|---:|
| Text to image | 0.0877 | 0.102 | 0.123 |
| Text to image, then view synthesis | 0.0630 | 0.0261 | 0.185 |

The average error fell by about **28%** relative to text-to-image pretraining alone. Occlusion and parallax offer a plausible reason: cues that help a model draw an object from the next camera position can also help locate its surface. But KITTI went the other way. The experiment shows useful transfer on average, not a universal gain in measurement accuracy. These are 5B ablation results, not scores for the final 14B model.

For a storyboard artist, the three truck beds are three options. For someone documenting the site, they tell you where to take the next photograph: walk around the truck instead of taking another picture of the door. The authors also report drift over long rollouts and flicker at high frame rates. Their [announcement](https://x.com/ychngji6/status/2130381069740597473) schedules code and weights for early 2027. The results above come from the paper, not an independent reproduction or a measurement of the [online demo](https://atlas.worldlabs.ai).
