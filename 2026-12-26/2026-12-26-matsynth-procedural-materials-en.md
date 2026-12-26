---
date: 2026-12-26
type: article
---

# Matsynth Fits a 28 MB Pavement Into 85 KB. What Does the GPU Still Have to Draw?

[中文](2026-12-26-matsynth-procedural-materials.md) · December 26, 2026 · [Bangbuilds’ post](https://x.com/bangbuilds/status/2136687681560367215) · [The author’s zoom demo](https://x.com/andreasxirtus/status/2136524711190282720) · [Source snapshot 43de6b6](https://github.com/xirtus/Matsynth/blob/43de6b6ff9ce85756360b4a750c2d28e41ec39f0/README.md)

Draw a red chalk arrow on a granite paving stone, scan the pavement and hand the scan to Matsynth. In the reconstructed street, the stones should be in roughly the right places. The granite should have a convincing grain. What happens to the arrow?

If that arrow tells a detective which way the suspect went, I wouldn’t trust the 85 KB file with the only copy. It has dedicated fields for stone outlines and grain. There’s no field for a chalk mark. A color mesh might retain a smear of red without preserving which way the arrow pointed.

That distinction is the interesting part of [Matsynth’s pavement example](https://github.com/xirtus/Matsynth/blob/43de6b6ff9ce85756360b4a750c2d28e41ec39f0/README.md#tracing-a-scan-kept-as-a-drawing). **A square meter of street is divided into structure worth remembering and detail that can be invented again in front of the camera.** Where you draw that line determines which shots you can trust to the technique.

![Granite paving from standing height down to a close view of its grain](imgs/matsynth-procedural-materials/near-and-far.jpg)

*Four viewing distances on one traced pavement, from the project. This is not a pixel comparison between a source image and its decompressed copy.*

## Two different ways to save 99%

The original post puts two striking numbers side by side. They answer different questions.

| Author’s comparison | What the smaller file contains | What it aims to preserve |
|---|---|---|
| Four natural surfaces: 11.0 MB of 1K JPEGs versus 92 KB | Rust generators and fitted curves for the examples | The look of a class of surfaces, with new variations available by changing a seed |
| One square meter of granite paving: a 28 MB 4K scan versus 85 KB | A `.trace` description derived from this particular scan | The arrangement, shape and some appearance properties of individual stones |

The first teaches the computer how to grow something that looks like willow bark. The second tries to remember which corner was missing from the third stone outside the door. The 92 KB figure doesn’t cover an entire application, its dependencies and every material library. [The author reports](https://github.com/xirtus/Matsynth/tree/43de6b6ff9ce85756360b4a750c2d28e41ec39f0#readme) about 2.8 seconds on four CPU cores for all four 1024² outputs. That’s generation time, not a frame time or a benchmark I ran.

Using decimal units, the second example is about 329 times smaller. Suppose just 10 GB of a 150 GB game could achieve that ratio. Holding everything else constant, the game would shrink to about 140.03 GB before new code and local caches. To estimate savings across a title, first ask how much of its artwork can afford to forget the original detail.

## How a crack in bark acquires an age

Start with the [bark generator](https://github.com/xirtus/Matsynth/blob/43de6b6ff9ce85756360b4a750c2d28e41ec39f0/src/bark.rs#L1-L27). A trunk grows wider each year. Dead outer bark can’t keep up. Wider plates split at weak points, and the cracks run along the trunk until they meet older fractures that have already relieved the stress. Early cracks have had more years to open into deep furrows. Younger ones nestle in between.

Age, width and the way neighboring fissures meet now have a common cause. Changes in height inform the way the surface catches light. Move the light and the ridges still make sense.

![Willow bark: scan on the left and synthesis on the right, showing lit results, albedo and normals](imgs/matsynth-procedural-materials/ab_bark.jpg)

*Project comparison using a Poly Haven reference. Look at the bottom row of normal maps. The generated furrows on the right are straighter and more orderly. The left has more irregular fragments and short cracks, a difference that becomes conspicuous up close.*

Scans still have a job. The [fitter](https://github.com/xirtus/Matsynth/blob/43de6b6ff9ce85756360b4a750c2d28e41ec39f0/src/fit.rs) identifies dominant colors, compares starting templates, measures features such as crack width, searches shape parameters at low resolution and adjusts tone and roughness. A [willow preset](https://github.com/xirtus/Matsynth/blob/43de6b6ff9ce85756360b4a750c2d28e41ec39f0/presets/bark_willow.preset) specifies a one-meter span, forty years of growth and seed 7. For a row of related but distinct trees, those controls are more useful than rotating the same photograph.

I counted the `engine` field in each file in the [preset directory at 43de6b6](https://github.com/xirtus/Matsynth/tree/43de6b6ff9ce85756360b4a750c2d28e41ec39f0/presets). The 22 bark, 35 rock and 35 ground entries account for the README’s 92. Another 28 masonry entries bring the total to **120 preset files occupying 160,498 bytes**. The [build script](https://github.com/xirtus/Matsynth/blob/43de6b6ff9ce85756360b4a750c2d28e41ec39f0/build.rs) embeds the text in the library. These are presets, not 120 separate algorithms.

## Sample the street at a distance, compute the grain up close

The [tracer](https://github.com/xirtus/Matsynth/blob/43de6b6ff9ce85756360b4a750c2d28e41ec39f0/src/trace.rs#L1-L26) records distances in 64 directions from the center of each stone to describe its outline. It keeps the stone’s orientation, separate color meshes for the stones and their bed, and measures of grain strength. Close to the surface, the renderer can synthesize grain from those parameters instead of stretching the last four pixels of a photograph across the screen.

New crystals needn’t correspond to the old ones. The author explicitly notes the loss of litter and tufts of moss. The method favors laid stones with discernible outlines, roughly six to fourteen across an image. Point it at grass and even deciding where to start those 64 measurements becomes difficult.

There are three ways to render the result:

- **Bake ahead.** Expand the description into ordinary textures at level load. They cost about as much to sample as other textures. Get close enough and they still blur.
- **Bake and add grain.** Use the baked result at a distance. When one texel starts covering several screen pixels, restore sharp edges and finer grain. This is the option I’d try first in a game. The [small grain textures](https://github.com/xirtus/Matsynth/blob/43de6b6ff9ce85756360b4a750c2d28e41ec39f0/src/trace_gpu.rs#L31-L35) repeat every ten centimeters. Sharpness and uniqueness are separate properties.
- **Evaluate live.** Calculate the surface directly from the description at each pixel. The author describes it as the sharpest option, the lightest on memory and the slowest.

### How much GPU memory does 85 KB turn into?

The [GPU formats](https://github.com/xirtus/Matsynth/blob/43de6b6ff9ce85756360b4a750c2d28e41ec39f0/src/trace_gpu.rs#L29-L46) give us enough information to do the arithmetic. The compressed path uses BC3 for color and edge, BC5 for normals and BC1 for roughness, openness and height. Each 4×4 block costs 16 + 16 + 8 = 40 bytes across the three textures. The progressively smaller mip levels used at a distance bring the total to about four thirds of the largest level.

| Bake resolution | Three BC textures, all mip levels | [Uncompressed fallback](https://github.com/xirtus/Matsynth/blob/43de6b6ff9ce85756360b4a750c2d28e41ec39f0/src/trace_gpu.rs#L275-L300) |
|---|---:|---:|
| 1024 × 1024 | 3.33 MiB | 13.33 MiB |
| 4096 × 4096 | 53.33 MiB | 213.33 MiB |

These are payload sizes calculated level by level. They exclude scratch buffers, driver alignment and the recipe itself. They are not measured peaks. The 28 MB scan lives on disk, the 85 KB recipe is what travels, and 53.33 MiB is the result of choosing a compressed 4K bake. **All three figures can be true at once.** A conventional pipeline uploading three textures at the same resolution in the same formats can end up with exactly the same texture footprint.

## Why a cut plank still has growth rings

A conventional surface texture needs coordinates on the mesh. The saw cut used to be inside the plank, where the artist may never have assigned coordinates for a picture. The [solid material system](https://github.com/xirtus/Matsynth/blob/43de6b6ff9ce85756360b4a750c2d28e41ec39f0/src/solid.rs#L63-L181) asks a different question: what should be visible here, looking in this direction, at this position inside the original piece of wood?

![Surfaces, broken ends and fire damage across a selection of construction materials](imgs/matsynth-procedural-materials/house.jpg)

*Sixteen examples from the project. Each group shows the surface, a broken end and the surface after exposure to fire.*

The system defines 27 construction materials. Sampling inputs include local position, normal, seed, burn, wetness and wear. The crucial detail in a destructible scene is keeping both fragments in the original plank’s material coordinates. Give every splinter a fresh origin and seed and the grain will jump. The game still has to fracture the geometry, create the exposed faces and handle collisions. The material function supplies their appearance.

## The rain starts after the truck passes

The [ground event system](https://github.com/xirtus/Matsynth/blob/43de6b6ff9ce85756360b4a750c2d28e41ec39f0/src/events.rs#L527-L541) remembers more than a tire-track decal: compaction, depressions and moisture. Slide a tire over the ground, then make it rain. In the [rain routine](https://github.com/xirtus/Matsynth/blob/43de6b6ff9ce85756360b4a750c2d28e41ec39f0/src/events.rs#L729-L755), more compacted soil admits less water in that pass. The excess stays on the surface and can flow. The track can look different on a dry day, during a shower and after the rain stops.

![Curving tire ruts under different surface conditions](imgs/matsynth-procedural-materials/events_sheet.jpg)

*Project example. The tires leave both channels and raised shoulders of displaced soil.*

Local updates have limits. The [rebake stage](https://github.com/xirtus/Matsynth/blob/43de6b6ff9ce85756360b4a750c2d28e41ec39f0/src/events.rs#L1060-L1119) tracks changes in 32×32-texel tiles and combines neighboring tiles into rectangles. A footprint can update a small patch. Rain over the whole surface still visits every cell, and [advancing time](https://github.com/xirtus/Matsynth/blob/43de6b6ff9ce85756360b4a750c2d28e41ec39f0/src/events.rs#L919-L947) scans the state too. Savings in upload bandwidth don’t translate directly into the same savings in simulation work.

## Where I’d put AI

A runner crosses a paved street and breaks through a wooden door. Rain slowly fills the tire tracks. The next day the director asks for the rain to start ten seconds earlier and the door to be old oak. Leave everything else alone.

I’d give a model the reference photos and art direction and ask it to propose material families, parameters and a list of objects worth preserving separately. The scene would keep the paving layout, wood coordinates, random seeds and the time the truck went by. Change the rain cue and replay the affected ground state from that point. The red arrow gets its own layer, with a position and an orientation anchored to stone number three.

The payoff comes on the second round of notes. Plenty of tools can deliver a beautiful street on the first pass. After the weather changes, the detective still needs to look down and see the arrow pointing at yesterday’s door.

---

*Method: source review of [Matsynth at a fixed revision](https://github.com/xirtus/Matsynth/tree/43de6b6ff9ce85756360b4a750c2d28e41ec39f0) and the author’s illustrations. File counts and texture payloads are my calculations. Generation time and scan sizes are the author’s figures; I did not rerun the benchmark. All four images come from that revision’s docs directory. See [credits and license](https://github.com/xirtus/Matsynth/blob/43de6b6ff9ce85756360b4a750c2d28e41ec39f0/README.md#credits-and-licence) for the reference scans.*
