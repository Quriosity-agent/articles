---
date: 2026-12-28
type: article
---

# Where Does Nobody Keep His Face? Four Lines Take Up 18.4% of the Source

[中文](2026-12-28-nobody-webgpu-face.md) · [Xinzhiyuan’s report](https://mp.weixin.qq.com/s/YQsvzseRUVMtMhpi7oqSIA) · [Live demo](https://lab.edizegemercan.com/posts/nobody/) · [Source](https://github.com/EddizEge/nobody) · [Measurement script](sources/nobody-webgpu-face/measure.mjs)

I put Chrome offline and opened a 3.35 MB HTML file. I set the age slider to 13, then 34, then 84. By the last stop, the eyelids drooped, the hair had thinned and the cheeks had hollowed out. The page made zero HTTP or HTTPS requests.

| 13 | 34 | 84 |
| --- | --- | --- |
| ![Local offline render at 13](imgs/nobody-webgpu-face/07-local-13.png) | ![At 34](imgs/nobody-webgpu-face/08-local-34.png) | ![At 84](imgs/nobody-webgpu-face/09-local-84.png) |

*Local Chrome captures, labeled with the slider values. The page continues preparing other ages after the first face appears.*

That made one claim in [the WeChat story](https://mp.weixin.qq.com/s/YQsvzseRUVMtMhpi7oqSIA) particularly intriguing. If there were no images and no 3D modeling, how did the browser know where to put a wrinkle decades later?

**Nobody ships the measurements, not the portraits.** It also has a 3D model. The browser builds part of it at startup, which explains why there is no ready-made head to find in the download.

## How heavy are four lines of code?

In [his account of the project](https://github.com/EddizEge/nobody/blob/92cc8d2ab8a786dc62e78721d5c5da79521201b8/README.md#what-was-measured), Ediz Ege Mercan describes using Gemini to generate portraits of one fictional person at 8, 24, 58 and 90. The team extracted shape offsets, the locations and directions of creases, spots, skin color distributions and movements of the lips and eyelids. Mercan credits Claude Opus 5.6 in Claude Code with writing the code, including the measurement scripts, under his direction and repeated review.

The numbers are public. The portraits and the scripts that measured them are not. We can rebuild this particular face. We cannot hand the repository a new set of portraits and expect to get a second actor back.

I ran the project’s line counter at [`92cc8d2`](https://github.com/EddizEge/nobody/blob/92cc8d2ab8a786dc62e78721d5c5da79521201b8/README.md), then read just the second line of each of four files:

| File | Age | Bytes on line 2, excluding the newline |
| --- | ---: | ---: |
| [ogrenci08.ts](https://github.com/EddizEge/nobody/blob/92cc8d2ab8a786dc62e78721d5c5da79521201b8/src/doku/ogrenci08.ts#L2) | 8 | 290,277 |
| [ogrenci24.ts](https://github.com/EddizEge/nobody/blob/92cc8d2ab8a786dc62e78721d5c5da79521201b8/src/doku/ogrenci24.ts#L2) | 24 | 328,017 |
| [ogrenci.ts](https://github.com/EddizEge/nobody/blob/92cc8d2ab8a786dc62e78721d5c5da79521201b8/src/doku/ogrenci.ts#L2) | 58 | 313,006 |
| [ogrenci90.ts](https://github.com/EddizEge/nobody/blob/92cc8d2ab8a786dc62e78721d5c5da79521201b8/src/doku/ogrenci90.ts#L2) | 90 | 303,882 |

Those four lines account for **1,235,182 bytes** out of 6,712,107 across the 392 files reached by the counter. That is 18.40% of the uncompressed source on disk, not a share of the compressed download. Other files hold additional shape and expression data.

The 17,393 lines in the headline match the [initial commit](https://github.com/EddizEge/nobody/blob/6d7ed038166e333833c3849921e12c53178f13fa/README.md#how-it-was-made). My checkout counted 17,477, including 5,626 lines of GPU shaders. To that counter, a 328,017-byte declaration and an ordinary variable assignment carry the same weight.

![The project’s progression from wireframe through geometry and skin to final lighting](imgs/nobody-webgpu-face/04-layers.jpg)

*From the project documentation. The wireframe and unshaded geometry show how much of the face exists before the lights come on.*

## Why a stretched cheek goes pale

On a Mac mini, I opened the local build in Chrome with WebGPU, grabbed the cheek on the left of the screen, dragged up and left, then let go.

| Before | Held under tension | After release |
| --- | --- | --- |
| ![Resting face](imgs/nobody-webgpu-face/01-before.png) | ![Cheek under tension](imgs/nobody-webgpu-face/02-pull.png) | ![Cheek after release](imgs/nobody-webgpu-face/03-release.png) |

Watch the patch between the nostril and the corner of the mouth. The pointer grabs one spot, but the neighboring tissue follows. Three calculations share the work:

1. **Keep details attached.** Three subdivisions bring the [head mesh](https://github.com/EddizEge/nobody/blob/92cc8d2ab8a786dc62e78721d5c5da79521201b8/src/kafes/kafa.ts) to about 165,000 points. Age and expression move those points without changing their indices. Skin details have stable addresses.
2. **Transmit the force.** The project describes 51,855 tetrahedra representing tissues of different stiffness. They constrain one another as the cheek stretches and rebounds. The [standard physics step](https://github.com/EddizEge/nobody/blob/92cc8d2ab8a786dc62e78721d5c5da79521201b8/src/fizik/kur.ts#L136) is 1/480 of a second of simulated time. That does not mean 480 displayed frames per second. A path for slower devices can combine solver steps.
3. **Give color its own recovery time.** A [compute shader](https://github.com/EddizEge/nobody/blob/92cc8d2ab8a786dc62e78721d5c5da79521201b8/src/fizik/harita.wgsl#L14) reads pressure, local area change and the previous state to update a value representing blood content. Blanching and recovery have different time constants. No individual red blood cell has to travel through a simulated capillary.

Stretch the mesh alone and it looks like rubber. Paint a pale circle around the cursor and it looks like an eraser. Let the same deformation drive both changes and the material starts to read as skin.

## The giveaway is in the eyes

![Close-up of the lid, iris and moving reflections](imgs/nobody-webgpu-face/05-eye.gif)

*Eye animation from [Xinzhiyuan](https://mp.weixin.qq.com/s/YQsvzseRUVMtMhpi7oqSIA). Watch the reflection move relative to the iris.*

Paint a window reflection onto an iris texture and the window turns with the pupil. A real reflection depends on the light, the orientation of the cornea and the viewer. Nobody’s [eye shader](https://github.com/EddizEge/nobody/blob/92cc8d2ab8a786dc62e78721d5c5da79521201b8/src/goz/goz.wgsl) separates the cornea from the iris. It bends the viewing ray at the cornea before tracing it to the iris. The upper lid’s shadow and the bright strip of fluid along the lid get separate treatment.

I aimed the water tool between the eyebrows. In this local frame the spray is still flying outward and the eyes have already shut.

![Local Chrome capture as the water hits the face](imgs/nobody-webgpu-face/10-splash.png)

[Water changes representation](https://github.com/EddizEge/nobody/blob/92cc8d2ab8a786dc62e78721d5c5da79521201b8/src/su/deri.wgsl) too. The author describes 34,800 particles for a full glass. Once water reaches the skin, a film and individual drops take over. In close-up, what remains on the face after the spray clears matters as much as the impact.

## At 90, the physics still runs on a 58-year-old

![Four reference heads at 8, 24, 58 and 90 from the project documentation](imgs/nobody-webgpu-face/06-ages.jpg)

The [age module](https://github.com/EddizEge/nobody/blob/92cc8d2ab8a786dc62e78721d5c5da79521201b8/src/yas/yas.ts) has four reference ages. At 34 the program blends the 24- and 58-year-old versions. It even calibrates the slider for perceived age: a displayed 42 maps to 40.5 internally. The developer’s comment says the original blend looked too old in that range.

The soft-tissue solver keeps working on the 58-year-old reference and transfers the displacements to the visible head. Grip strength, damping after release, sagging and lid position can still vary with age. The slider gives a continuous performance across four art-directed versions of one fictional person. It cannot tell us what a particular child will look like in 80 years.

## Could we use it for our own cast?

[Our earlier look at GNM](../2026-12-21/2026-12-21-google-gnm-head-en.md) asked how to build a character from a photograph. Nobody starts at the other end. Given a character, how well does that face hold up to fingers, a flashlight and a glass of water at close range?

For an interactive character, I would borrow the way Nobody handles **the consequences of contact**. Have one point of pressure drive both shape and skin color. Let hair, clothing and droplets respond to the same gust. A viewer can reverse direction or switch tools at will. Contradictory reactions give the illusion away faster than a short list of expressions.

For a whole cast, I would price out something else first. Who supplies compatible geometry, skin measurements across ages, and lip and eyelid motion for each new actor? That is the measurement process missing from the release. **The 3.35 MB page is easy to reproduce. The next face is the hard part.**

---

**Test notes:** December 28, 2026. Mac mini M4 Pro, headless Chrome, WebGPU adapter reporting Apple / Metal 3. Node 22.22.3, Vite 8.4.5. Type checking and build passed. The single HTML file measured 3,354,737 bytes, about 2.49 MB gzipped. The offline test used a local file; a separate localhost run verified dragging, splashing and age changes. We did not benchmark sustained frame rates. After building, run the [measurement script](sources/nobody-webgpu-face/measure.mjs) with Node from the project root. Layer and age comparisons from [Ediz Ege Mercan’s project documentation](https://github.com/EddizEge/nobody/blob/92cc8d2ab8a786dc62e78721d5c5da79521201b8/README.md), with the [original license](imgs/nobody-webgpu-face/LICENSE.txt).
