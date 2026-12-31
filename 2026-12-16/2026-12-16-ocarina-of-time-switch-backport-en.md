---
source: https://ns749.com/games/138818/
date: 2026-12-16
updated: 2026-12-31
official: https://www.nintendo.com/tw/topics/article/6AhAv55ZhTHRx80FlQALhoRo
profile: https://github.com/arthur-moebios/Ounce2NX/blob/71f2d1fd779492eb58210ec8b41b7468bac84a16/games/oot-test/profile.ini#L1-L7
test_log: https://github.com/arthur-moebios/Ounce2NX/blob/f334a89105d87243f64358b34c04962f90ca21b9/games/oot-test/PROGRESS.md?plain=1#L2363-L2392
follow_up: https://github.com/sthifen/Oot-GonDog/releases/tag/prueba130
---

# The Sky Leaked Through: Getting the Ocarina of Time Remake to Run on the Original Switch

[中文](2026-12-16-ocarina-of-time-switch-backport.md) · [NS749 listing](https://ns749.com/games/138818/) updated December 16, 2026 · Follow-up checked December 31

Link stands by a stone platform deep in the forest. To get the game running faster on the original Switch, the developers turn off a batch of plants. Frame times improve. Then the ground starts to glow and patches of white several times Link’s height appear between the trees.

It took four test builds to work out why. **The white grass at Link’s feet and the white shapes in the canopy had different causes.**

| EVT184: light on the ground and between the trees | EVT187: leaves restored, large white patches gone |
|---|---|
| ![Bright flecks surround the platform, with large white shapes between the trunks.](imgs/ocarina-of-time-switch-backport/evt184.jpg) | ![Link faces the steps under a darker canopy. Only small specks of light remain.](imgs/ocarina-of-time-switch-backport/evt187.jpg) |

*Source: [Ounce2NX console test log](https://github.com/arthur-moebios/Ounce2NX/blob/f334a89105d87243f64358b34c04962f90ca21b9/games/oot-test/PROGRESS.md?plain=1#L2280-L2362). Same clearing, different camera positions.*

These pictures tell us more than a successful boot ever could. What does the original Switch have to give up to play a remake of *The Legend of Zelda: Ocarina of Time* built for Switch 2?

## One extra word on the home screen

[Nintendo released the remake on November 5, 2026](https://www.nintendo.com/tw/topics/article/6AhAv55ZhTHRx80FlQALhoRo) for Switch 2. The [version available on the original Switch through Nintendo’s subscription service](https://www.nintendo.com/jp/games/feature/nintendo-classics/n-3038_j/index.html) is the 1998 Nintendo 64 game. The NS749 listing describes a third possibility: taking the new game back to the older console.

The page lists version `0.1.139`, a size of `22.81G`, and a warning that performance still needs work. The most useful clue in its home screen screenshot is the word in parentheses.

![The selected tile on the NS749 home screen reads Zelda Ocarina of Time (Teste).](imgs/ocarina-of-time-switch-backport/home.webp)

A [December 15 commit](https://github.com/arthur-moebios/Ounce2NX/commit/71f2d1fd779492eb58210ec8b41b7468bac84a16) in arthur-moebios’s Ounce2NX fork contains these two lines in the [game profile](https://github.com/arthur-moebios/Ounce2NX/blob/71f2d1fd779492eb58210ec8b41b7468bac84a16/games/oot-test/profile.ini#L1-L7):

```ini
name = Zelda Ocarina of Time (Teste)
display_version = 0.1.139-evt189
```

The title matches down to the parentheses, and the first part of the version matches too. That makes **EVT189** a good place to begin the investigation. The listing provides no build hash to establish that its package is identical to this commit. The timings below come from the developers’ console logs. I did not retest the game on hardware.

| Moving through the forest on NS749 | Chinese dialogue on the same page |
|---|---|
| ![Link runs along a forest path with movement and camera prompts on screen.](imgs/ocarina-of-time-switch-backport/forest.webp) | ![A character speaks in Chinese as Link approaches.](imgs/ocarina-of-time-switch-backport/dialogue.webp) |

*These stills show the interface and the scenery. They can’t tell you how long you wait for the next frame when you hold the stick forward.*

## The code runs. The leaves need a different renderer.

According to [upstream Ounce2NX](https://github.com/traumzip/Ounce2NX), the game’s CPU code runs directly on the original Switch. A compatibility layer supplies missing functions and converts shaders into programs the older GPU can execute. “Native” describes where the code runs. It says very little about the cost of drawing the world.

Consider a clump of grass. Before shading pixels, the GPU has geometry to process: which blades to draw, where the vertices go and which triangles matter. The remake uses mesh shaders for much of this work. The original Switch’s Maxwell GPU lacks that hardware pipeline, so the project [emulates it with compute shaders](https://github.com/arthur-moebios/Ounce2NX/blob/f334a89105d87243f64358b34c04962f90ca21b9/README.md?plain=1#L39-L50).

Drop the resolution to a few hundred lines and there are far fewer pixels to shade. **When the wind blows, though, there may still be just as many blades of grass to move.** The developers tried taking grass and bushes off the draw list entirely.

## One patch needed less drawing. The other needed more.

Games often draw a frame in several passes. One pass records how far away the nearest surface is at each point on screen. Others fill in color and calculate lighting. Leave a plant in the depth pass but take it out of the color pass, and the lighting calculations inherit two conflicting descriptions of the scene.

That accounted for one set of white shapes in **EVT184**. The developers removed the corresponding plant depth and shadow draws. By **EVT185** most of the glowing grass was gone. Large patches of white remained in the distance.

| EVT185: the ground clears, the canopy stays bright | EVT186: removing another depth draw makes no difference |
|---|---|
| ![The ground around the platform is dark but white gaps remain in the trees.](imgs/ocarina-of-time-switch-backport/evt185.jpg) | ![White areas still extend along the tree trunks beyond the passage.](imgs/ocarina-of-time-switch-backport/evt186.jpg) |

The team laid out the intermediate images from each rendering pass. In the white patches they recognized a familiar color gradient: **the sky**. They’d removed the broad leaves that used to block it. Against the dark forest floor, even a little daylight looked like a glowing hole.

In **EVT187** they brought back the leaves around the clearing but kept the grass and bushes out. The big white shapes disappeared. Thin dotted lines still marked the missing ivy on the walls. The [two runs through the meadow](https://github.com/arthur-moebios/Ounce2NX/blob/f334a89105d87243f64358b34c04962f90ca21b9/games/oot-test/PROGRESS.md?plain=1#L2280-L2362) recorded about **36 milliseconds per frame** in EVT185 and **47 milliseconds** in EVT187. The 11 ms difference can’t be assigned precisely to any one tree, but it gives a sense of what repairing the scene cost.

That distinction is easy to miss in an art budget. Grass and leaves both go under “vegetation.” In this shot the grass adds detail to the floor. The leaves are the roof.

## Seven milliseconds saved, then it rained

Back to EVT189, the build suggested by the listing. The handheld was running on battery with the GPU at 614 MHz. The developers capped lighting at four lights per pixel, updated one face of the environment map every twelve frames instead of every four, and cut volumetric fog to a quarter of the original grid cells. After a camera turn, reflections and ambient lighting could take about 3.5 seconds to catch up.

The [comparison of adjacent builds](https://github.com/arthur-moebios/Ounce2NX/blob/f334a89105d87243f64358b34c04962f90ca21b9/games/oot-test/PROGRESS.md?plain=1#L2363-L2392) covers only slow windows with frame intervals above 25 milliseconds. All numbers below are in milliseconds.

| Measurement | EVT188 | EVT189 |
|---|---:|---:|
| Interval between frame presentations | 45.6 | 38.6 |
| Vertex shaders | 14.0 | 11.7 |
| Emulated mesh shaders | 10.4 | 9.4 |
| Color pass | 17.0 | 16.0 |

The first row improved by **7 milliseconds, or 15.4%**. The other rows are component measurements, not extra costs to add to the first. A steady 30 fps allows about **33.3 milliseconds** per frame. The slowest stretch in EVT189 still took **84 milliseconds** per frame. Inverting 38.6 and calling it the game’s average frame rate would hide the pauses the player feels most.

[The next test, EVT190](https://github.com/arthur-moebios/Ounce2NX/blob/f334a89105d87243f64358b34c04962f90ca21b9/games/oot-test/PROGRESS.md?plain=1#L2393-L2434), took Link to Kakariko Village in the rain. A single rain draw involved about **166,000 vertices** and took **18 to 20 milliseconds**. That’s more than half the entire budget for 30 fps. The scene took 100 to 105 milliseconds per frame. The location and texture settings had both changed, so this doesn’t establish a regression. It shows why saving time on lighting barely touches the most expensive part of a downpour.

## The same bridge, two different journeys

At the bridge by Lake Hylia, a tester who came from the Temple of Time through Castle Town saw frame rates drop to single digits. Loading a save directly at the same bridge gave about **19 fps**.

The [memory notes](https://github.com/arthur-moebios/Ounce2NX/blob/f334a89105d87243f64358b34c04962f90ca21b9/README.md?plain=1#L88-L92) tell the two journeys apart. On the long route, the pool of memory reserved for textures grew from **370 MiB to 750 MiB**. By the bridge there was no free memory left. Loading the save left about **130 MiB** free. When the team capped the pool at 640 MiB, the game kept evicting textures only to read them back in again.

That’s why a video of the camera circling Link at the bridge makes a poor test of this port. Two identical views can hide very different amounts of the last town still sitting in memory.

## Did it eventually reach 30 fps?

On December 28, a related project called Oot-GonDog released [Prueba 130](https://github.com/sthifen/Oot-GonDog/releases/tag/prueba130). Its builds follow a different numbering scheme from EVT189. Here’s what [its developers reported](https://github.com/sthifen/Oot-GonDog/blob/b7d66d780f1d50daf467c310b86f8cd9948467f6/README.md?plain=1#L20-L56).

| Mode | Internal rendering dimensions | Reported fps |
|---|---:|---:|
| Handheld, Performance | From 546 × 307 | 27 to 28 |
| Docked, Dock preset | From 640 × 360 | 27 to 30 in ordinary areas |
| Docked, Extreme | 1024 × 576 | 16 to 19 |

Three conditions matter. The build raises clock speeds automatically. The developers used compressed textures. And their experimental shaders were newer than the ones the public tool generated. Loading a new area still caused drops. The [technical notes](https://github.com/sthifen/Oot-GonDog/blob/b7d66d780f1d50daf467c310b86f8cd9948467f6/README.md?plain=1#L106-L125) also say they disabled frame generation starting with build 100 to give the game itself more GPU time. These figures neither establish a steady 30 fps for the older NS749 listing nor guarantee the same results from a public build.

For the next version, I’d ask to see three things in one continuous run. **Walk into the forest and look up. Fight in the rain. Ride from town to the lake without reloading a save.** The first tests whether the scene still looks right. The second tests the busiest frames. The third tells you how much of the journey the console is still carrying when you reach the bridge.
