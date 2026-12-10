# Terrabanana: The Blue Stroke Is a River Route, Not a Shoreline

Follow the bend at the lower left of these three images. In the sketch it is a blue line of nearly constant width. In the generated overhead view, the channel winds along the canyon; its width changes and it ends somewhere else. Lay a water surface over every pixel of the original stroke and some perfectly dry gravel turns blue. That was an actual bug in Terrabanana.

![The Desert Canyons layout, generated overhead landscape and segmented water mask, in that order](imgs/terrabanana/canyon-comparison.jpg)

*Left to right: the layout, the generated surface and the water mask. All three come from the bundled [Desert Canyons sample](https://github.com/donghaozhang/terrabanana/tree/8bc31b989e890c8de01a731650dfcbc418d0fcc7/public/samples/desert-canyons), resized for comparison. The middle panel is generated imagery, not a satellite observation.*

## Four model calls, none of them for a mesh

[This repository](https://github.com/donghaozhang/terrabanana) is a fork of [xikhar/terrabanana](https://github.com/xikhar/terrabanana). A scene designer supplies a color layout to place ridges, open ground and waterways. The [generation routine](https://github.com/donghaozhang/terrabanana/blob/8bc31b989e890c8de01a731650dfcbc418d0fcc7/src/fal/generate.js) uploads it to fal and asks Nano Banana 3 for an overhead image without cast shadows. If a cliff's shadow were painted into its color, it would stay there even when the lighting changed.

Three requests then run **in parallel** on that generated image: depth estimation, surface normals and water segmentation. The last asks where water ended up, not where the designer put the brush. The [worker](https://github.com/donghaozhang/terrabanana/blob/8bc31b989e890c8de01a731650dfcbc418d0fcc7/src/pipeline/worker.js) marks a pixel as water if its largest RGB channel exceeds 48, then slightly softens the boundary. Applying that threshold to the original canyon mask counted **45,744 of 2,048 × 2,048 pixels, or 1.09%**. That agrees with the author's [1.1% figure](https://github.com/donghaozhang/terrabanana/blob/8bc31b989e890c8de01a731650dfcbc418d0fcc7/docs/FINDINGS.md); it checks the area, not the correctness of every bank. If segmentation fails, the terrain can still be built. The fallback uses painted lakes and sea but does not turn river strokes into water surfaces.

## How two images become a mountain

The overhead image gives the cliff its color, but not its height. Depth supplies the broad rise from valley floor to ridge. A normal describes which way the surface tilts at one spot. Depth alone tends to smooth away small gullies; accumulating local slopes alone can send the far end of a valley drifting uphill. The [fusion code](https://github.com/donghaozhang/terrabanana/blob/8bc31b989e890c8de01a731650dfcbc418d0fcc7/src/pipeline/math/fuse.js) calibrates the depth values against those slopes, keeps the broad landform from depth, and adds fine relief from the integrated normals. Now there is a height field that can be viewed from the side.

The browser simulates droplet and thermal erosion, distributes six tiled materials according to properties such as elevation, slope and deposition, and renders the terrain with Three.js. Orbit behind a ridge and you're looking at **the same surface from another camera**, not asking the model for a fresh picture. There is a geometric limit: one height per ground position cannot describe both the roof and floor of a cave. An 8K height export won't turn inferred elevations into surveyed ones either.

## What to check before paying for generation

The [upstream demo](https://xikhar.github.io/terrabanana/) offers four finished samples without a key. Select **Desert Canyons**, locate the bend from above, then lower the camera to inspect the banks. For an engine handoff, the useful deliverables are the **16-bit height field, masks or GLB mesh**, not just a screenshot. Do the banks line up? Does the relief hold up at the intended camera height? Would the shot require separate cave geometry? A bundled sample can answer those workflow questions before a paid generation.

“Browser-based” applies to reconstruction, preview and export: no application backend to host. Generating maps from your own sketch still sends requests to fal with your key. This article inspects the source and bundled images and independently counts the water-mask pixels; it does not report a fresh paid generation.
