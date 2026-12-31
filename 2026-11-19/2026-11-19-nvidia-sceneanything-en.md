---
date: 2026-11-19
type: article
---

# NVIDIA SceneAnything: Can You Remove Just the Bucket in a Blender Scene Rebuilt from Video?

[中文](2026-11-19-nvidia-sceneanything.md) · [NVIDIA project](https://research.nvidia.com/labs/rtr/project/sceneanything/) · [Paper](https://arxiv.org/abs/2611.25340) · [Supplement](https://research.nvidia.com/labs/rtr/project/sceneanything/supplementary.pdf) · Paper submitted November 19, 2026. Sample tested December 31.

A yellow toy loader sits on a kitchen table. The next shot is from the other side. The director has one note: “Leave the loader where it is. Take off the bucket. I want to see the placemat behind it.”

That small request tells me more about a 3D reconstruction than a smooth camera orbit. Somewhere the bucket has to end and the lift arms have to begin. When the bucket goes, there should be woven fabric underneath, ready to catch a different shadow.

![The kitchen input, reconstruction at the original camera, and a new view](imgs/nvidia-sceneanything/mip360_kitchen.webp)

*From [NVIDIA's Mip-NeRF 360 kitchen example](https://research.nvidia.com/labs/rtr/project/sceneanything/). Left to right: input, reconstruction, new viewpoint.*

## One change in Blender

I opened the official [mip360_kitchen.blend](https://research.nvidia.com/labs/rtr/project/sceneanything/blend/mip360_kitchen.blend) in Blender 5.1.2. It contains **145 mesh objects, 142 materials, four light objects and one camera**. Under a parent named `LEGO_root` are 11 separate meshes. Each track has its own name, as do the body, cab, arms, hinge and bucket.

I tightened the framing with a 52 mm lens, disabled depth of field and rendered twice in Cycles with the camera, lighting and sampling seed locked. For the second render I changed one property: `bpy.data.objects["LEGO_bucket"].hide_render = True`.

| Bucket visible | Only the bucket hidden |
|:---:|:---:|
| ![Local render with the bucket on the pink placemat](imgs/nvidia-sceneanything/loader.webp) | ![Same view without the bucket, exposing the connections, wood and woven mat](imgs/nvidia-sceneanything/no-bucket.webp) |

The bucket alone has **4,076 vertices**. With it hidden, the black linkage and gray pivot stay put. The pink weave continues under the space it occupied, and its shadow goes away. No video model had to fill in those pixels.

I restored the bucket and moved the camera across the table for the reverse shot.

![Local reverse angle showing the opposite track, gears, bucket on the left, and edge of the table](imgs/nvidia-sceneanything/reverse.webp)

*All three renders above are local, at 960 × 600 with 32 samples. I tested the delivered asset, not the end-to-end reconstruction pipeline. A workable reverse shot cannot tell us whether every gear matches the real toy.*

One detail matters for anyone hoping to animate this file. The 11 meshes are siblings under one parent, with no Blender rigid bodies assigned to them. Moving an arm isn't enough to make the bucket follow the linkage as it would on the toy. For its robot disassembly demonstration, NVIDIA supplied assumptions about mass, friction and how tightly the bricks grip each other. **Knowing which pieces come apart is different from knowing how much force it takes.**

## From footage to a program that builds a set

SceneAnything processes one continuous shot at a time, filmed or generated. Its text-to-scene route starts with a text-to-video model. The reconstruction itself begins with measurements that can be corrected. Agents then write Blender programs against those measurements. [Paper, Section 3](https://arxiv.org/html/2611.25340v1#S3)

![Figure 2: vision and graphics tools, checks, and division of work between owner, authors and judges](imgs/nvidia-sceneanything/pipeline.png)

*Figure 2, Xue et al. The central band shows where the system checks measurements, deliveries and revisions.*

**Establish the cameras.** The reconstruction branch of Lyra 2 estimates camera poses, depth and a 3D Gaussian representation. Tools check whether points project back to the right pixels, whether the camera path jumps and whether nearby objects show plausible parallax. The scene owner aligns the vertical axis and cross-checks scale against two independent size references. The Gaussians serve as a measuring aid. The final objects are meshes.

**Keep track of the same object.** Mask2Former labels broad regions. SAM 3.1 isolates instances from prompts, and SAM 2.1 propagates their masks across frames. The system projects 3D points into each view, filters occluded points and combines the remaining labels. If the camera walks halfway around a table, the two sightings of a cup can now inform one position and one supporting surface.

**Build in code.** The owner assigns terrain, a building or a family of similar objects to an author, specifying dimensions, neighbors, supports and observations. Authors deliver parameterized programs, named meshes, labels and a record of what they inferred. A later scene can reuse the procedure for building a window and fit new widths and spacing. No model weights need to change.

### Where did the wood grain come from?

The kitchen contains **five packed material maps**. The tabletop uses 3,260 × 1,620 maps for base color, height and roughness. The teal placemat uses 1,000 × 640 maps for base color and height.

The important distinction is between **using textures and pasting footage onto surfaces**. [Supplement S5](https://research.nvidia.com/labs/rtr/project/sceneanything/supplementary.pdf#page=5) rules out the latter. Authors estimate properties such as color, roughness, pattern scale and wear after accounting for illumination. They can use procedural materials or examples. The file names alone cannot establish exactly how these five maps were made.

Copy a patch of the filmed table directly into its base color and the bucket's shadow could become a permanent stain. The system checks whether the same material yields consistent intrinsic color in lit and shaded areas. If not, it revisits the lighting. Exposure, white balance and the tone curve stay fixed during material comparisons, so a camera adjustment cannot disguise a bad material.

## How much of a city was actually measured?

In Prague, the challenge is deciding where to spend the modeling effort. Should an author build windows individually on a roofline only a few pixels wide? At the other extreme, should every plant close to the lens come from a generic template?

| What the footage resolves | Suggested construction | Example |
|---|---|---|
| L0: a region | Generate from density, size and color statistics | A patch of vegetation |
| L1: a distinct instance | Fit position, scale and orientation to masks across views | One plant at a particular spot and height |
| L2: individual parts | Build parts from their own measurements | The leaves you can actually distinguish |

![Figure 3: two flower beds and a city, with parts in green, fitted instances in blue and procedural detail in red](imgs/nvidia-sceneanything/levels.webp)

*Figure 3, Xue et al. The last column maps how elements were built. Part-by-part construction covers 77% of the building pixels in the city example. That is not a count of accurately reconstructed buildings.*

The system puts the detailed candidate back in the assembled scene and renders it through the original cameras. It divides the area where the silhouette and the observed mask overlap by their combined footprint. If the median intersection-over-union (IoU) across the track falls below 0.6, the policy recommends falling back to a fitted instance. The test checks the outline. It cannot certify the arrangement of the leaves inside it. [Paper, Section 3.5](https://arxiv.org/html/2611.25340v1#S3.SS5)

Here's the trap for a director planning a close-up. If a new camera moves closer than any input view, the system adds another tier of detail and records it as inferred. **The camera got closer. The evidence didn't improve.** If the plot depends on a particular crack in a window, get a close-up of that crack on location.

## Can a bigger budget make up the difference?

NVIDIA's [later Astra 6.3 comparison](https://research.nvidia.com/labs/rtr/project/sceneanything/astra63/) shows two useful experiments. In these screenshots, the input is on the left, Astra 6.3 working within SceneAnything is in the center, and Astra 6.3 given the task directly is on the right. The figures are the site's estimated model costs for this scene.

![Prague at the lower budget: compare the line where the red roofs meet the trees](imgs/nvidia-sceneanything/prague-simple.webp)

**Around $20.** The simplified pipeline kept the detail policy and cost $20.17. The direct prompt cost $21.23. Look at the lower-right corner of each enlargement. Where the video shows a canopy of trees, the direct result has rows of red roofs. Each house looks plausible. The neighborhood is in the wrong place.

![Prague at the higher budget: compare the towers and their spacing on the skyline](imgs/nvidia-sceneanything/prague-full.webp)

**Around $250 to $270.** The [full pipeline](https://research.nvidia.com/labs/rtr/project/sceneanything/astra63/#compare-full-prague) cost $269.97. The direct run was asked to keep refining its first attempt to reach a similar token budget and cost $250.89. Now look at the skyline: one tall structure and two shorter ones in the input. The center image preserves that arrangement. Only one prominent tower stands out on the right.

The two screenshots magnify different areas. They can't tell us how much accuracy each extra dollar bought. They do suggest what I would specify before paying an agent to keep iterating: **which patch must stay forest, and which three silhouettes must survive every revision.**

The paper also describes a way to enforce that discipline. Declare the intended change, check for broken supports, intersections and motion errors, then ask independent judges to compare the two versions with the reference without knowing which is newer. A vote counts only if the same result wins when the images switch sides. Ordinary visual revisions need a statistically significant win in the primary group of views and no significant loss in the others. [Paper, Section 3.6](https://arxiv.org/html/2611.25340v1#S3.SS6)

### Three different samples behind the numbers

The [paper's evaluation](https://arxiv.org/html/2611.25340v1#S4) spans 100 scenes, including real footage, generated video and photo sets. The following results come from different subsets.

| Sample | Reported result | What it measures |
|---|---|---|
| 30 scenes, 101 original-camera frames | LPIPS: 0.51 for SceneAnything, 0.66 for direct Opus 5.5, 0.69 for direct GPT-6 Astra | Lower means less perceptual difference. This tests the whole system, with different model versions from the web comparison above. |
| 10 of 21 scenes where all four methods could be aligned | Novel-view DINOv3 similarity: 0.53 versus 0.38 for the best baseline, Pi3-X. Both scored 0.74 at original views. | Each novel view is compared to its closest **input frame**, not a ground-truth photograph from that new position. |
| 40 Wikimedia scenes | Median of about 2.4 million output tokens per run. At USD 20 per million output tokens, the authors report a median cost of USD 47. | Agent output only. Vision inference, fitting and rendering are extra. This isn't an end-to-end price quote. |

## Where I'd use it on a shoot

In [our piece on building a 3D blockout before generating video](../2026-12-18/2026-12-18-ai-video-blockout-en.md), the starting point was a description. SceneAnything offers a second route: **film the location once and keep a set you can put cameras in.**

For a dinner scene, I'd walk around the table, making sure to show the edges, windows, chair backs and important props. I'd also reserve a few reverse-angle photos that the reconstruction never sees. In Blender I'd check occlusion and scale against those photos before moving props, changing lights and exporting depth and object masks for the next stage. That test can catch a result that still looks like a kitchen but no longer looks like *this* kitchen. This is a proposed production workflow, not an end-to-end test in the paper.

The actors are a separate job. The November paper explicitly excludes human reconstruction. NVIDIA describes the skier on the project page as an early extension. In the gym demo, people added the machine joints and authored the skier's workout. Those examples don't establish that the system can recover a performance down to facial motion, muscles and clothing.

As of December 31, I counted [100 distinct Blender file links](https://research.nvidia.com/labs/rtr/project/sceneanything/all_results/) on the results page, but found no public link to the full reconstruction code on the project page. The easiest test today is to open the kitchen, search for `LEGO_bucket`, hide it and move around the table. **One change to a prop can carry across both sides of a conversation. That's why I'd keep the set for the next scene.**
