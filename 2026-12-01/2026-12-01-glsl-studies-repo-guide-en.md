# How Many Shaders Does Half a Glass of Water Take? A Guide to GLSL Studies

[中文](2026-12-01-glsl-studies-repo-guide.md) · [Repository at the reviewed revision](https://github.com/gokayfem/glsl-studies/blob/eedc89ba80088e3037cd4b8c739bc658a9e850db/README.md) · December 1, 2026

Follow a line across the table below. It shifts as it enters the glass, and shifts differently above and below the waterline. Yet there is no bright patch of concentrated light beside the tumbler. Nothing stopped halfway through the frame. Seeing the table *through* the glass and finding where lamplight lands *after passing through* the glass are two different jobs. We ran only the first.

![Local render of a half-filled tumbler: the ruled lines shift at the glass walls](imgs/glsl-studies-guide/tumbler.png)

*Chrome, WebGL 2, 512 × 320. Local render using the upstream camera program without the table caustic map, not a gallery thumbnail.*

Gökay Aydoğan’s [GLSL Studies](https://github.com/gokayfem/glsl-studies/blob/eedc89ba80088e3037cd4b8c739bc658a9e850db/README.md) lists 454 studies at commit `eedc89b`. Browsing by subject is a good way to find a look. Choosing something to integrate requires a different question: **does this file give me a finished pixel, data my own shader can use, or one stage in a larger rendering process?**

## Three ways into the collection

| What you need | Where to start | What the host supplies |
|---|---|---|
| An animated effect | [Charge-and-release nova](https://github.com/gokayfem/glsl-studies/blob/eedc89ba80088e3037cd4b8c739bc658a9e850db/vfx_animated/lib/01_charge_and_release_energy_nova.glsl) | A full-screen triangle, framebuffer dimensions and an advancing clock in seconds. |
| Terraces on your own terrain | [Terrace function](https://github.com/gokayfem/glsl-studies/blob/eedc89ba80088e3037cd4b8c739bc658a9e850db/sculpt/lib/01_terrace.glsl) | Common functions and a fragment entry point that uses the returned ground height, water height and bank mask. |
| Refraction and focused light on a tabletop | [Glass and liquid interfaces](https://github.com/gokayfem/glsl-studies/blob/eedc89ba80088e3037cd4b8c739bc658a9e850db/interfaces/README.md) | A camera program assembled from modules and, for the light pattern, a separate receiver map. |

For a motion study, start with the nova. Its three-second cycle draws inward, releases near 1.2 seconds and sends a shockwave outward. A thumbnail or a clock stuck at zero misses the choreography. The terrace module makes the opposite bargain: it deliberately leaves the final image to you. Its ground height can become grayscale to inspect the steps. For flooded paddies, compare ground and water heights instead of painting every horizontal surface blue.

## A camera looking in, a light shining through

The [tumbler file](https://github.com/gokayfem/glsl-studies/blob/eedc89ba80088e3037cd4b8c739bc658a9e850db/interfaces/lib/01_half_filled_tumbler.glsl) describes a specimen rather than a complete program. Following the [camera-pass instructions](https://github.com/gokayfem/glsl-studies/blob/eedc89ba80088e3037cd4b8c739bc658a9e850db/interfaces/README.md#camera-pass), we combined the common geometry, the specimen, the boundary transport code and the camera fragment entry point. Setting `uHasReceiver=false` produced the picture above. The lines on the table act as a ruler: a displacement that would be all but invisible against flat gray is easy to spot on either side of the waterline.

For a shot about the bright pattern beside the glass, the host has another job. The upstream light pass launches 384 × 384 packets and accumulates the energy reaching the table into a 256 × 256 floating-point texture. Where the paths converge, the table gets brighter: that concentration of light is the caustic. Move the lamp and the map must be rebuilt, or the highlight on the glass will change while the bright patch stays behind. We did not run this pass or measure its frame rate.

## A check that does not depend on taste

Replace the camera entry point with the repository’s [tumbler check](https://github.com/gokayfem/glsl-studies/blob/eedc89ba80088e3037cd4b8c739bc658a9e850db/interfaces/checks/tumbler.glsl) and the output stops being a picture of a glass. It becomes a 64 × 32 test grid. Its four channels test reflectance at normal incidence, the transition to total internal reflection, the order in which rays encounter air, glass and water, and the heights of the intersections.

Reading the buffer back from Chrome yielded **2,048 of 2,048 samples passing all four checks**. That is useful evidence if you’re porting the specimen: a plausible-looking render alone would not catch every boundary error. It is not a validation of all viewing angles, let alone of all 454 studies. Pick the part of the rendering process you need, then find a check that isolates it. For a material example using a single controlled edit, see the companion [dropped-stitch experiment](2026-12-01-glsl-studies-en.md).

*Shaders and scene by Gökay Aydoğan. See the [license](https://github.com/gokayfem/glsl-studies/blob/eedc89ba80088e3037cd4b8c739bc658a9e850db/LICENSE) and [third-party notices](https://github.com/gokayfem/glsl-studies/blob/eedc89ba80088e3037cd4b8c739bc658a9e850db/THIRD_PARTY_NOTICES.md) when reusing the work.*
