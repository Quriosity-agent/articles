---
source: https://x.com/dhruvalgolakiya/status/2138645922770800874
parent: https://x.com/dhruvalgolakiya/status/2138645918861668392
demo: https://wardrobe-physika.floralbox256.chatgpt.site/
date: 2026-12-31
tested: 2027-01-01
---

# Inside Wardrobe’s 667 Pieces: Why the Moons Survive When You Remove the Textures

[中文版](2026-12-31-wardrobe-667-physika.md) · [Dhruval’s demo](https://x.com/dhruvalgolakiya/status/2138645918861668392) · [Download announcement](https://x.com/dhruvalgolakiya/status/2138645922770800874) · [Open Wardrobe](https://wardrobe-physika.floralbox256.chatgpt.site/) · Published December 31, 2026; tested January 1, 2027

I downloaded piece 34 from Wardrobe, a pleated skirt called [Two Moons](https://wardrobe-physika.floralbox256.chatgpt.site/#piece/two_moons). A red crescent hangs over waves on the left. A pale full moon rises over hills on the right. I wanted to know how the artist had wrapped a picture around all those folds, so I took away the pictures.

I imported the same GLB twice in Blender. I left the materials intact on the left skirt, removed all 24 image texture nodes on the right, and rendered both under the same lights.

![Blender comparison: original materials on the left and all image texture nodes removed on the right. Both moons remain visible.](imgs/wardrobe-667-physika/maps.png)

*Same scene and orientation. The skirt on the right still has its geometry, vertex colors and materials. Only the image inputs are gone.*

Both moons survived. In the GLB, **7,565 triangles** carry a material called `Moon cream`. Another **1,973** use `Moon shadow`. The violet hills and the foam on the waves also have their own material assignments. To make the full moon blue, I would start by changing two materials. I wouldn't have to repaint each pleat.

## What the 667 counts

In his [original post](https://x.com/dhruvalgolakiya/status/2138645918861668392), Dhruval describes a collection made in code down to the stitching, without scans or image-to-3D conversion. His [follow-up](https://x.com/dhruvalgolakiya/status/2138645922770800874) links to a site where you can turn each piece around, pull the fabric and download a model.

![The demo poster shows the sleeves, hardware and stitching of a coat separated in space](imgs/wardrobe-667-physika/video-cover.jpg)

*Source: [Dhruval’s demo video](https://x.com/dhruvalgolakiya/status/2138645918861668392). The exploded coat shows how detailed the parts are. Whether you can select them individually after download is a separate question.*

I parsed the site's catalog and counted **667 distinct IDs**: 216 ensembles, 134 pieces of outerwear, 95 bottoms, 92 tops, 83 accessories and 47 footwear entries. For a complete look, start with the Sets tab. To see how an individual piece works, try the coat.

![Wardrobe in the browser, with Vesper, Thermocline, Harfang and Icehouse in the first row](imgs/wardrobe-667-physika/wardrobe.png)

“Made in code” might suggest that the browser sews a coat from scratch every time the page opens. The public client shows a different part of the process. Each ID has two entries in the asset map: a base package and a companion ending in `-air`. The base package for the [Vesper trench](https://wardrobe-physika.floralbox256.chatgpt.site/#piece/vesper) already contains compressed vertex positions, triangle indices, normals and UVs. The browser decodes that data and draws it with Three.js.

The author could have generated the garments in code before publishing them. **How a piece was made and what gets delivered to your browser are different questions.** I could inspect the decoder, interaction logic and exporter. I didn't have the original authoring project for all 667 pieces, so I couldn't verify the origin of every stitch.

## Wind and Pull do different jobs

Vesper's motion package lists **20,806 control points, 19 panels and 330 frames at 30 fps**. That's about 11 seconds of motion. Turn on Wind and the viewer looks up neighboring frames, interpolates between stored displacements and transfers the result to the detailed mesh. Each display vertex can blend transforms from up to four controls. That lets a smaller grid drive a coat with nearly 200,000 vertex records.

Pull has to deal with a choice the author couldn't anticipate: where you grabbed the coat and which way you dragged it. The client selects a connected patch near the contact point and sends local geometry, constraints and a drag target to a worker. The page credits the CPU cloth implementation of [Physika](https://github.com/voyager-so/physika), running through WebAssembly. The worker’s local offsets are added to the current pose and faded out after release. **Wind plays back stored motion. Pull solves a local problem in response to your hand.**

With Wind off, I grabbed the hem on the left of the screen, triggered the download from the keyboard while holding the mouse down, then exported again about 1.9 seconds after release. The triangle indices matched across the resting, pulled and released files. During the pull, **1,247 vertex records moved more than 1 mm, with a maximum displacement of 8.26 mm**. After release, the positions matched the resting file exactly. Those numbers describe one drag at one location.

![Two Vesper exports rendered in Blender. The resting pose is on the left and the wind-blown pose is on the right.](imgs/wardrobe-667-physika/poses.png)

*A separate test: at rest on the left, exported with Wind on at right. Both coats have the same scale and orientation in Blender. Look at the pointed hem and the long straps beside the pockets.*

## What made it into Blender?

The download button says **Download current pose as GLB**. The hem on the right kept the curl it had acquired in the wind. Pressing Play in Blender won't make it flutter again.

I imported three pieces individually into empty Blender 5.1.2 scenes, then put them together for a Cycles render.

| Piece | Triangles | Materials | Embedded PNGs | Materials with normal maps |
|---|---:|---:|---:|---:|
| [Vesper trench](https://wardrobe-physika.floralbox256.chatgpt.site/#piece/vesper) | 333,652 | 15 | 8 | 11 |
| [Two Moons skirt](https://wardrobe-physika.floralbox256.chatgpt.site/#piece/two_moons) | 237,511 | 15 | 6 | 12 |
| [Acetate heels](https://wardrobe-physika.floralbox256.chatgpt.site/#piece/acetate) | 270,584 | 12 | 4 | 6 |

![Local Cycles render of the Vesper trench, Two Moons skirt and Acetate heels](imgs/wardrobe-667-physika/samples.png)

*Pieces scaled individually for visibility. The [Blender script](sources/wardrobe-667-physika/show.py) lists the downloads needed to reproduce all three renders.*

All three models had UVs and vertex colors. None used a base color texture. The embedded PNGs supplied normals and metallic/roughness information, and several materials could share one image. This explains the moons: **which faces get which color can define the boundaries of a motif, while texture maps control how light catches the weave.** The skirt's 24 image nodes referenced just six distinct PNGs.

Each import yielded one mesh object, with no armature, vertex groups, shape keys, animation or cloth modifier. You can select faces by material, but that doesn't make each buckle a separate object. The [glTF format](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html) supports skinning and animation. These three exports simply didn't include them. I checked the entire catalog for IDs and imported only these three pieces.

## The first shot I'd try on a character

For a costume still, I would choose a wind pose, export it and relight it. For a walking shot, I would first ask the character to raise an arm. The shoulder should follow the upper arm, the cuff should follow the wrist, and a dangling strap should still swing on its own. Higher-resolution fabric textures won't help if the whole coat lifts with the arm.

I'd keep the detailed garment for rendering, fit a simpler mesh to the character at the shoulders, underarms and waist, then skin the close-fitting areas to the skeleton. A [cloth solver](../2026-12-30/2026-12-30-physika-blender-cloth-benchmarks-en.md) could handle the loose hem and collisions. The last step would be transferring that motion back to the detailed mesh. [NatuPy](../2026-12-29/2026-12-29-natupy-breast-motion-en.md) can add local motion to the body underneath; the clothing still needs a way to follow the moving surface. That's a proposed character test. The work here covered downloads, imports and still renders.

The design choice I'd borrow is the separation between the mesh you see and the one that drives it. **Gold trim can justify a lot of triangles. Deciding which way the skirt swings doesn't require simulating every gold thread.** Before shipping the garments in a commercial project, I'd also ask the author about redistribution. The component licenses I found on the page didn't answer that question for the garments themselves.
