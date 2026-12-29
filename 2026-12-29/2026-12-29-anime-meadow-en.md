# Anime Meadow: How Nine Textures Become a Landscape You Can Walk Through

December 29, 2026 · [中文](2026-12-29-anime-meadow.md) · [Andrew DiZenzo’s post](https://x.com/andrew_dizenzo/status/2137779352645636541) · [Source code](https://github.com/andrewtdiz/anime-meadow)

Pause halfway through the transformation. There’s a concrete wall ahead, a dirt path underfoot and a ragged line of glowing squares between the two. The nearest blades of grass are already bending. A few metres away, the floor tiles haven’t budged.

![Local browser capture: the meadow reaches the foreground before the distant walls disappear](imgs/anime-meadow/reveal.png)

Andrew DiZenzo built Anime Meadow in Clay Engine. You can turn during the transition, walk under a tree and look back at the path. The trick is to give each spot in the landscape a way to work out what has happened there, regardless of where the camera is looking.

## One clock for the whole field

The scene opens in a graybox, the rough layout that game designers use to test distances and proportions. The walls, ramps and steps still have measurements on them.

![Local browser capture: a point of light falls into the test arena](imgs/anime-meadow/start.png)

In [reveal.ts](https://github.com/andrewtdiz/anime-meadow/blob/2b8ebe1bd25abede1ca88bc25ca9e80ad8ca8ce7/src/reveal.ts), a drop of light hits the ground after 0.75 seconds. The shaders share the impact point and a clock. A function called [wakeAge](https://github.com/andrewtdiz/anime-meadow/blob/2b8ebe1bd25abede1ca88bc25ca9e80ad8ca8ce7/src/field/wave.ts) answers the same question for each patch of ground: **How long ago did the wave pass here?**

One spot might read 0.3 seconds. The grass can come up. Another reads −0.2, so the tiles stay put for now. Distance sets the rough order. Angular ripples and noise push some parts of the front ahead of others, breaking up what would otherwise look like an expanding circle.

Each material has its own response. Half-metre squares on the graybox light up along their edges, twist and shrink. Flying fragments use the same timing to take their place. Grass overshoots its final height and springs back. Tree trunks thicken and sprays of leaves open a little later. Press Space and watch the handoff at the edge of the wave.

## What ships in those nine images?

I counted the files in [the assets directory at the tested revision](https://github.com/andrewtdiz/anime-meadow/tree/2b8ebe1bd25abede1ca88bc25ca9e80ad8ca8ce7/assets). The count excludes documentation images, shadow maps and intermediate frames created at runtime.

| Asset | Count | Purpose |
|---|---:|---|
| Meadow PNGs | 6 | Clouds, ground cover, leaves, a wildlife atlas and two rock textures |
| Graybox PNGs | 3 | Sky, tile colour and a tile normal map |
| GLB files | 2 | Rocks and scree, with several shapes per file |
| WAV files | 3 | Wind, birds and the impact cue |

“Built from code” describes how the art was made. Some of that work happens well before you open the scene. DiZenzo says generating the rocks takes about five minutes, so he ships the baked geometry. Clay builds the arena separately from a recipe in `clay.json`. Nine textures are a small part of what it takes to draw this view.

## Why the repetition is hard to spot

![DiZenzo’s making-of still: the arrangement of blades in one tuft](imgs/anime-meadow/grass.jpg)

**The detail moves with the camera.** At full quality, [grass.ts](https://github.com/andrewtdiz/anime-meadow/blob/2b8ebe1bd25abede1ca88bc25ca9e80ad8ca8ce7/src/field/grass.ts) allocates 11,000 nearby tufts, each with seven blades spaced about 137.5 degrees apart. That gives the near patch a budget of 77,000 blades, before paths, distance and growth timing thin it out. A second patch uses 9,000 simpler tufts. Both are centred about 11 metres ahead of the camera. Wind and footsteps move the tips while the roots stay planted.

![DiZenzo’s making-of still: overlapping volumes define the crown](imgs/anime-meadow/leaves.jpg)

**Leaves draw the edges. The crown shapes the light.** The [six crown designs](https://github.com/andrewtdiz/anime-meadow/blob/2b8ebe1bd25abede1ca88bc25ca9e80ad8ca8ce7/src/field/trees.ts) start with overlapping spheres of different sizes. Sprays of leaves scattered across them move in the breeze, but their lighting still takes cues from the surface of the larger mass. Squint and you can see one connected patch of sunlight across a ragged silhouette.

![DiZenzo’s making-of still: colours in sunlight and shade](imgs/anime-meadow/light.jpg)

**Shade has a colour of its own.** In [air.ts](https://github.com/andrewtdiz/anime-meadow/blob/2b8ebe1bd25abede1ca88bc25ca9e80ad8ca8ce7/src/field/air.ts), the sunlit multipliers for red, green and blue are 1.06, 1.00 and 0.90. In full shade they are 0.15, 0.27 and 0.38. More blue survives than red. The rocks share this palette, with moss favouring upward-facing surfaces. Trees and stones look like the work of the same painter even though their geometry comes from different processes.

![DiZenzo’s making-of still: moss on upward-facing stone](imgs/anime-meadow/moss.jpg)

## The first browser run showed only sky

The original targets **Clay Engine 0.5.11** and runs with `clay run`. The code imports cameras, geometry, materials and post-processing passes from Three.js. Clay supplies the scene, renderer, input, asset loading and modeling tools. Porting the scene made the boundary between the two particularly clear.

Downloading the native engine on the test Mac required a sign-in. **The version tested here is a local Three.js r180 / WebGL adaptation.** It runs the project’s scene logic, shaders and assets with a browser host. It builds the arena from the original layout with different lettering and bevels. Two bugs survived a basic check that the camera worked:

- **I could turn, but there was no ground.** Clay puts the far plane at depth zero. WebGL’s default convention runs the other way. The sky covered the terrain until I moved it to the far plane and corrected how the atmosphere pass read depth.
- **A huge boulder appeared in the path.** The browser shaders needed an explicit transform for each rock instance. Without it, many rocks and their contact shadows piled up at the origin. The tree shadow pass also had to follow the trunks and leaves as they grew.

![Local browser capture after turning and walking: separate boulders on the right and a waterfall in the distance](imgs/anime-meadow/walk.png)

I checked screenshots in Chrome at 1200×675 and 390×844, dragged to turn, walked forward with W, toggled the mute state and pressed Space to return to the arena. The portrait viewport was a desktop simulation, not a phone benchmark. The author’s figure of about 9 ms per frame at 1080p on a Radeon RX 9060 XT describes his setup, not this port.

For a storyboard, I’d borrow the timing system first. Suppose the director moves the impact point under a tree. Change the origin and the tiles, grass and trees work out their new cues. That saves the animator from having to retime dozens of small events after one change to the shot.

---

[Original instructions](https://github.com/andrewtdiz/anime-meadow/blob/2b8ebe1bd25abede1ca88bc25ca9e80ad8ca8ce7/README.md) · [Clay setup](https://docs.clayengine.com/basics/getting-started.html) · [Tested source revision](https://github.com/andrewtdiz/anime-meadow/tree/2b8ebe1bd25abede1ca88bc25ca9e80ad8ca8ce7)

Making-of stills by Andrew DiZenzo, from the project’s `docs/` directory. Three other captures are from the local browser port. [MIT license](imgs/anime-meadow/LICENSE).
