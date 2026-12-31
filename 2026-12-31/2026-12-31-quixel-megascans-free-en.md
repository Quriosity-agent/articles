---
source: https://x.com/sleepyfishi/status/2138538514967077234
announcement: https://quixel.com/news/update-megascans-are-going-free-again
catalog: https://www.fab.com/sellers/Quixel%20Megascans
date: 2026-12-31
---

# A 294 MB Roof Tile: What Free Quixel Megascans Save Game and AI Film Crews

[中文](2026-12-31-quixel-megascans-free.md) · December 31, 2026 · [Original post by @SleepyFishi](https://x.com/sleepyfishi/status/2138538514967077234) · [Quixel announcement](https://quixel.com/news/update-megascans-are-going-free-again) · [Fab catalog](https://www.fab.com/sellers/Quixel%20Megascans)

Ask an AI agent to tile the roofs along an old street. It finds a beautifully chipped tile in an asset library and lays down a thousand copies. You have spent nothing. You may also have put nearly a billion triangles into a wide shot, along with a thousand identical chips.

The tile is real. It is free on Fab, where the raw archive weighs **294.23 MB**. Before bringing it into the scene, I have one question for the cinematographer: how close does the camera get to the roof?

## What the 23K count includes

[Quixel’s November 5 announcement](https://quixel.com/news/update-megascans-are-going-free-again) confirmed two changes. The entire Megascans library is free again on Fab, and the updated terms allow AI model training on Megascans and Megaplants. A [December 31 post](https://x.com/sleepyfishi/status/2138538514967077234) brought the news back to the attention of game developers and filmmakers.

![The original video cover shows the Fab categories on the left and a derelict corridor sample at bottom right.](imgs/quixel-megascans-free/poster.jpg)

I opened the [Quixel Megascans storefront](https://www.fab.com/sellers/Quixel%20Megascans) and found the same figures shown in the video: **23K** products overall, including about **9.4K** in 3D, **11K** in materials and textures, **2.2K** decals and **519** brushes. The figures ending in K are rounded. They do not mean 23,000 distinct 3D models, and they are certainly not a count of downloadable files. For vegetation, there is also a separate [Megaplants storefront](https://www.fab.com/sellers/Quixel%20Megaplants).

Take the corridor at bottom right. A broken board needs a silhouette, a wall can take a tiled material, and a water stain may cover only a small patch. Three things sitting next to each other on screen can come from three different catalog categories.

## Why one roof tile weighs 294 MB

![Quixel’s weathered concrete roof tile. Look for the broken edge on the left, the chips along the bottom and the small pits in the curved surface.](imgs/quixel-megascans-free/tile.jpg)

[This weathered concrete tile](https://www.fab.com/listings/6eb52376-8437-4c0b-991b-6bb2962e67dc?lang=en) measures 17 × 25 × 7 cm. Quixel [captures physical objects with photogrammetry](https://quixel.com/) and processes the scans for production. The image above shows three different jobs for an artist.

- The break on the left changes the silhouette. When the camera skims the eaves, sky can show through that gap. Spend geometry there.
- A normal map can change the shading of the small pits on the curved face. It cannot open up a hole you can see through.
- Roughness helps determine where reflected light spreads out or stays tight. Change the direction of the sun and the highlight should move. A highlight painted into the base color will give the trick away when the camera turns. [Three.js material reference](https://threejs.org/docs/pages/MeshStandardMaterial.html)

![Fab’s FBX panel lists a 294.23 MB raw ZIP, 1,926 to 999,996 triangles, resolutions from 1,024 to 8,192 and nine textures.](imgs/quixel-megascans-free/formats.png)

Expand the FBX file details and the triangle count ranges from **1,926 to 999,996**, a factor of about 519. The panel also lists nine textures and resolutions from 1,024 to 8,192. The 294.23 MB figure describes the listed raw ZIP. It is neither the size of every format nor the amount of GPU memory required at runtime.

At those two extremes, 1,000 tiles represent **1,926,000 or 999,996,000 triangles** before culling and level-of-detail selection. That is arithmetic, not a frame-rate benchmark. [Instancing in Three.js](https://threejs.org/docs/pages/InstancedMesh.html) lets repeated objects share geometry and materials and reduces draw calls. It does not simplify the mesh or move that chip to a different corner.

## A roof tile only 17 pixels wide

I ran a small projection test with a [Three.js perspective camera](https://threejs.org/docs/pages/PerspectiveCamera.html). The frame is 1920 × 1080 with a 60° horizontal field of view. Center a horizontal 25 cm edge parallel to the image plane, project both endpoints and measure the gap in pixels.

| Distance | Projected width | What I would use |
| ---: | ---: | --- |
| 0.5 m | 831 pixels | For a close-up of the eaves, preserve the thickness and broken edges of the front row. |
| 5 m | 83 pixels | Use lighter geometry, put pits in the normal map and vary the damage across tiles. |
| 25 m | 17 pixels | Cover most of the roof with a material. Keep individual tiles along the skyline and around holes. |

<details>
<summary>Reproduce the three measurements</summary>

Run this ES module with Three.js r180. The camera constructor takes a vertical field of view, so the first step converts the horizontal 60°. This projects an edge. It neither loads the tile mesh nor benchmarks a GPU.

```js
import { PerspectiveCamera, Vector3 } from "three";

const width = 1920, height = 1080;
const vfov = 2 * Math.atan(Math.tan(Math.PI / 6) * height / width);
const camera = new PerspectiveCamera(vfov * 180 / Math.PI, width / height, 0.1, 100);
for (const d of [0.5, 5, 25]) {
  const x = offset => new Vector3(offset, 0, -d).project(camera).x;
  const pixels = (x(0.125) - x(-0.125)) * width / 2;
  console.log(d, Math.round(pixels));
}
```

</details>

That is a useful job for an agent that writes scene code. Have it read the shot plan and estimate the largest screen footprint of each object across the shot before choosing a file. An aerial shot that ends inches from the eaves is a poor candidate for baking every tile into a flat surface on the strength of frame one.

## A corridor you can go back to

![Quixel’s derelict corridor, with the windows and electrical box on the right, a loose board on the floor and a small window in the door at the far end.](imgs/quixel-megascans-free/corridor.jpg)

The corridor in the post is [Derelict Corridor](https://www.fab.com/listings/d825ff9c-77da-45a4-9619-c989e6dfdda6?lang=en), an Unreal Engine sample project. The tile, by contrast, lists FBX, glTF and a converted GLB among its formats. **A license that permits different tools does not make every project a drag-and-drop Three.js asset.**

Take the [3D blockout workflow we explored earlier](../2026-12-18/2026-12-18-ai-video-blockout-en.md). An actor walks to the far end of the corridor, hears a sound and turns. Here is how I would stage it.

1. **Block the movement.** Set the width, window openings, door and pillars with simple boxes. Walk the actor past the electrical box on the right. In a gray preview, check whether the doorframe masks the face during the turn.
2. **Give the damage a cause.** Pile debris along the wall and leave a path down the middle. Put a decal like [Concrete Leakage](https://www.fab.com/listings/919a15e5-66aa-4d29-aa40-c0bda19b3f0f?lang=en) below a pipe. That scan covers just 0.5 × 1 m, with an opacity map that lets the paint show through around the stain. This is a set-dressing suggestion, not a claim about the sample’s asset list.
3. **Test the reverse angle.** Shoot back down the corridor. The electrical box should now be on the other side of the frame, still fixed to the same pillar. If the director wants it 20 cm higher, move it once and render both angles again. If a video model finishes the shots, check that it hasn’t put the box back.

For a single piece of concept art, direct generation may be faster. For coverage in both directions, by day and by night, the time saved comes from being able to reopen the same set instead of recovering the same details shot by shot.

## What could a model learn from this?

I would start with a small paired dataset. Keep the corridor and object IDs fixed. Render four lighting setups at each of 12 camera positions for 48 color images, with depth, normals and object masks. Render a bare blockout from those same cameras.

Now test two things separately. With a fixed camera, does the water stain stay put under new lighting? With fixed lighting, does the pillar occlude the electrical box correctly as the camera moves? Hold out a second corridor to test whether the model learned spatial relationships or memorized 48 images. This is a proposed experiment, not a model Quixel has trained or a claim that 48 images would suffice.

![The tile’s listing shows a Standard License, Yes for AI usage and No for AI generation.](imgs/quixel-megascans-free/rights-detail.png)

Two fields on [the tile listing](https://www.fab.com/listings/6eb52376-8437-4c0b-991b-6bb2962e67dc?lang=en) are easy to confuse. **Allows usage with AI: Yes** describes how you may use it. **Generated with AI: No** describes how it was made. Both can be true.

The [Fab Standard License](https://www.fab.com/eula) permits use in commercial films and games and private sharing with project collaborators. It does not permit selling or giving away standalone source assets. For an open-source web project, I would publish placement code, placeholder meshes and listing links, keeping originals in controlled project storage. Permission to train does not by itself authorize publishing the source dataset. For other sellers, check the terms and NoAI designation at acquisition.

**Paid for scans? Check your account balance.** The [refund notice](https://quixel.com/news/update-megascans-are-going-free-again) covers purchases of Megascans or Quixel bundles on or after January 1, 2025. Buyers must sign in and accept the latest Epic terms. The notice says qualifying refunds should appear in the Epic Account Balance by the end of 2026, with the existing license retained and the new AI rights added. This is account credit, not a reversal to a bank card. Studio licenses remain subject to their contracts. [Fab support](https://support.fab.com/) handles questions.

*Images: [@SleepyFishi’s video cover](https://x.com/sleepyfishi/status/2138538514967077234), Quixel’s [tile](https://www.fab.com/listings/6eb52376-8437-4c0b-991b-6bb2962e67dc?lang=en) and [corridor](https://www.fab.com/listings/d825ff9c-77da-45a4-9619-c989e6dfdda6?lang=en) previews, and our screenshots of the Fab listing.*
