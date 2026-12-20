---
source: https://x.com/petergostev/status/2134354362520723467
canonical: https://github.com/petergpt/salmon-run
date: 2026-12-19
---

# Salmon Run: Nine Textures, a Playable River and a $193 Estimate

[中文](2026-12-19-salmon-run-webgpu.md) · December 19, 2026 · [Open-source announcement](https://x.com/petergostev/status/2134354362520723467) · [Play](https://salmon.petergostev.chatgpt.site/) · [30-second film](https://salmon.petergostev.chatgpt.site/film.html) · [GitHub](https://github.com/petergpt/salmon-run)

A salmon fillet swims upstream. The camera sits right on the waterline. The top half of the cut sheds a trail of droplets. The lower half, seen through green water, looks slightly displaced. The least plausible thing in the scene is the protagonist. The most convincing thing is the instant it touches the water.

![A fillet clears the waterline while part of the cut and the riverbed remain visible below](imgs/salmon-run-webgpu/leap.jpg)

Peter Gostev [posted the demo on December 18](https://x.com/petergostev/status/2133740637417591225) and released the source the next day. He traces the idea back to an AI image of salmon fillets swimming upriver. Now you can steer one, hold E to dive under a log, press Space to clear the rapids, or let go and drift.

I went through [the published code](https://github.com/petergpt/salmon-run/tree/47a7e3463c0968861c001becc584ace90245aae0) with two questions. How many images does a scene like this take? And when the author says GPT-6.3 Astra built the game in Codex for the equivalent of $193 at API rates, what did that sum cover?

## Take the movie away

There is a 22 MB MP4 in the repository. Could the river be prerecorded scenery? [The build script](https://github.com/petergpt/salmon-run/blob/47a7e3463c0968861c001becc584ace90245aae0/build.py) makes the distinction easy to check. The standalone HTML embeds the scripts, shaders, textures and river audio. The Film button links out to the hosted movie. The standalone game can run offline; the movie still needs a connection.

Counting the file types the build selects from [the assets directory](https://github.com/petergpt/salmon-run/tree/47a7e3463c0968861c001becc584ace90245aae0/assets) gives **nine bitmaps totaling 12,934,075 bytes, or about 12.9 MB**. That excludes the page icon, social preview and demo footage. It tells us nothing about how many candidate images the artist generated along the way.

| Files | Count | Job |
|---|---:|---|
| `king.webp`, `salmon.webp` | 2 | Flesh color and marbling |
| `rock.jpg`, `gravel.jpg` and their normal maps | 4 | Rock and riverbed surfaces, with normals to catch the light |
| `canopy.jpg`, `froth.jpg`, `swell.jpg` | 3 | Canopy, foam and wave detail |

![A close view of fat bands curving across the wet surface of the fillet](imgs/salmon-run-webgpu/cut.jpg)

The [credits](https://github.com/petergpt/salmon-run/blob/47a7e3463c0968861c001becc584ace90245aae0/DEVELOPMENT.md#credits) attribute the marbling to ImageGen and the environment materials to Poly Haven. Turning two fish textures into a swimming school requires an answer to a question a still image can leave open: **when the player turns sharply, which part bends first, and which part is still wet?**

## Three calculations for one splash

**Bend the fillet.** [geometry.js](https://github.com/petergpt/salmon-run/blob/47a7e3463c0968861c001becc584ace90245aae0/src/geometry.js) divides the body into 96 spans. [motion.js](https://github.com/petergpt/salmon-run/blob/47a7e3463c0968861c001becc584ace90245aae0/src/motion.js) describes its pose with 97 local coordinate frames along its length. A tight turn uses up some of the tail’s available bend. Momentum keeps the body flexing in the air. Water contact follows the same cross sections and frames used to draw the flesh. When one edge enters first, the simulation knows where the spray should start.

**Give the river a memory.** The [GPU pipeline](https://github.com/petergpt/salmon-run/blob/47a7e3463c0968861c001becc584ace90245aae0/src/gpu.js) allocates a 640 × 1280 grid for the surface simulation. [solver.wgsl](https://github.com/petergpt/salmon-run/blob/47a7e3463c0968861c001becc584ace90245aae0/src/solver.wgsl) reads the previous state, traces the flow backward, and updates waves and foam using changes in the area intersecting the waterline and the momentum of entry. Stones shed vortices downstream. Short-lived foam on the surface and slower-rising bubbles below it evolve separately, so the traces of a passing fillet fade at different rates.

![A bright patch of spray and bubbles persists behind the fillet after landing](imgs/salmon-run-webgpu/splash.jpg)

**Work out what the camera sees.** [water.wgsl](https://github.com/petergpt/salmon-run/blob/47a7e3463c0968861c001becc584ace90245aae0/src/water.wgsl) handles reflection and refraction. At a grazing angle, reflections of trees and sky grow stronger. Dive underneath and look up: beyond the critical angle the surface becomes a mirror. There is also a very specific artifact to avoid. A refraction sample that steps across the edge of the fish onto the distant riverbed can produce a ghost fillet. The shader checks whether the new sample agrees with the depth at that position.

![The submerged fillet reflects in the rippled underside of the water](imgs/salmon-run-webgpu/dive.jpg)

The [bulk current used for steering](https://github.com/petergpt/salmon-run/blob/47a7e3463c0968861c001becc584ace90245aae0/src/play.js), local disturbances on the GPU and camera optics each have their own calculations. The game gets away without solving for every cubic centimeter of the river. It spends detail where viewers can catch mistakes: the contact edge, the wake left behind and the moment the camera crosses the surface.

## Extend the river, trim the render

![An overhead view of the school threading between rocks and whitewater](imgs/salmon-run-webgpu/shoal.jpg)

[reach.js](https://github.com/petergpt/salmon-run/blob/47a7e3463c0968861c001becc584ace90245aae0/src/reach.js) builds the next stretch of valley and vegetation in a browser worker, then transfers meshes, obstacles and terrain data to the main thread. The repository contains 13 WGSL files. Python assembles and serves the files. JavaScript and WebGPU take over in the browser. Players need no model API key.

I ran two tests from commit `47a7e34` under Node.js 22.22.3:

- [Movement stress test](https://github.com/petergpt/salmon-run/blob/47a7e3463c0968861c001becc584ace90245aae0/tests/gauntlet.cjs): drift, sprint, upstream travel, swerving, touch and reverse at simulated 24 Hz, 60 Hz and mixed intervals. All 18 runs passed. The three sprint runs each recorded 62 leaps.
- [Automatic quality test](https://github.com/petergpt/salmon-run/blob/47a7e3463c0968861c001becc584ace90245aae0/tests/quality.cjs): a single 800 ms stall did not trigger a downgrade. Two consecutive 1.2-second windows of slow delivery under load did. Returning to full detail took seven consecutive windows with headroom.

At the lower setting, each render dimension can shrink by up to 18%. Reflections use a smaller buffer, and mist, depth of field and bloom take fewer samples. The simulation, fish models and controls stay intact. Under pressure, the player should lose a little image detail before losing the ability to make a familiar turn.

These tests supply synthetic inputs. The movement harness also skips effects such as spray. **Passing 18 runs says nothing about whether a particular machine renders at 60 fps.** The five stills here come from the author’s [in-game recording](https://github.com/petergpt/salmon-run/blob/47a7e3463c0968861c001becc584ace90245aae0/media/salmon.mp4), not a local GPU benchmark.

## Cached input was the largest expense

The [development ledger](https://github.com/petergpt/salmon-run/blob/47a7e3463c0968861c001becc584ace90245aae0/DEVELOPMENT.md#game-development-cost) covers the main session and seven development agents through December 18, totaling 2,158 requests. Here is the arithmetic using the rates the author reported:

| Category | Tokens | Per million | Cost |
|---|---:|---:|---:|
| Uncached input | 4,081,895 | $8 | $32.66 |
| Cached input | 318,365,644 | $0.40 | $127.35 |
| Output | 831,507 | $40 | $33.26 |

Adding the amounts before rounding gives **$193.26**. Cached tokens accounted for 98.73% of input. Even at one twentieth of the regular input price, they made up about 66% of the total. Hold request lengths and output fixed but charge all input at the uncached rate, and the calculation comes to **$2,612.84**. That is a hypothetical comparison, not a second invoice.

Anyone trying to match this budget should ask how much context can be reused at the cached rate across thousands of requests. The author’s table lets us check the arithmetic, not audit each request. It also leaves out filming, editing, the score, video exports, repository packaging and separate tool charges. It puts no price on human time.

For a filmmaker, the experiment I would try is shooting the same landing three times: at the waterline, underwater and overhead. Exact replay would also require fixing inputs and timing. The project already demonstrates the prerequisite: the flesh, rocks, foam and camera each have editable rules. Move the camera ten centimeters lower and the original marbling still works while the water optics change with the view. **That is how nine images can support far more than nine shots.**

*Stills: Peter (petergpt) and Salmon Run contributors, from the repository film at approximately 0.55, 5.35, 27.5, 14.5 and 7.5 seconds. [License and attribution](https://github.com/petergpt/salmon-run/blob/47a7e3463c0968861c001becc584ace90245aae0/LICENSE).*
