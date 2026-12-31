---
source: https://x.com/menrva33/status/2138226255048667557
repository: https://github.com/marcohildebrandmh-ops/booca-all-sports
revision: ba802ff80134aa35f25e3bfe1dfa1e1530120cfe
demo: https://booca.org/app/index.html
date: 2026-12-30
---

# Inside Booca’s 1,928 Motions: Why a Checked Header Still Gets a Yellow Light

[中文](2026-12-30-booca-all-sports.md) · December 30, 2026 · [Marco’s post](https://x.com/menrva33/status/2138226255048667557) · [Try the app](https://booca.org/app/index.html) · [GitHub](https://github.com/marcohildebrandmh-ops/booca-all-sports) · [Motion gallery](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/gallery/README.md)

A player jumps to head the ball. Slow the shot down and one mistake becomes painfully obvious: the ball can leave before the forehead gets there. Booca All Sports gives this header a precise **contact time of 1.233 seconds**. I wanted to know if the exported animation agreed.

![The run-up, jump, header and landing in Booca’s motion gallery](imgs/booca-all-sports/kopfball.webp)

I found two records for the same header. The [football export](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/export/fussball.clips.json) marks `kopfball` as `geprueft: true`, meaning the motion passed the project’s checks. The [app’s data file](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/app/a/daten.json) gives the muscle evidence a yellow light. The note explains why: the athletes in the reference study took off from one foot. The animated player jumps from two.

For a game or a film, that leaves three questions. Does the player meet the ball on cue? Where do the muscle colors come from? And what survives a change of character?

## Putting 1.233 seconds back on the timeline

I took [revision `ba802ff8`](https://github.com/marcohildebrandmh-ops/booca-all-sports/tree/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe) and loaded [`fussball.glb`](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/export/fussball.glb) with Three.js. The file contains a 22-bone rig and 231 animation clips. Every clip name matches its entry in the manifest. There is no player mesh, and the ball does not ride on the character rig. Its coordinates live in the companion JSON file.

The header lasts 2.4 seconds. At 60 samples per second, the ball has 145 positions including both endpoints. At each sample time I advanced the character animation, read the world position of the `Head` bone origin and measured the straight-line distance to the center of the ball. Here is the closest sample and its two neighbors.

| Sample, zero-based | Time | Ball center, Z axis | Ball center to head bone origin |
| ---: | ---: | ---: | ---: |
| 73 | 1.2167 s | 0.692 m | 53.64 cm |
| **74** | **1.2333 s** | **0.509 m** | **24.14 cm** |
| 75 | 1.2500 s | 0.759 m | 37.89 cm |

At sample 74 the distance reaches its minimum and the ball reverses direction along Z. **The rig, the ball path and the contact marker agree on timing.** The 24.14 cm measurement ends at a bone origin. It tells us nothing conclusive about a gap between the forehead and the surface of the ball. That test needs the target character’s head mesh and the ball radius.

The next test changed how I would stage the shot. On a **24 fps** timeline starting at zero, frame 29 lands at 1.2083 seconds and frame 30 at 1.2500 seconds. With linear interpolation between ball samples, the distances at those two instants are **69.07 cm and 37.89 cm**. Looking only at those frames, I would miss the closest approach entirely.

Before touching the pose, I would delay both the player and the ball by **1/60 of a second**. That puts the closest sample on frame 30. Moving only the ball would break the synchronization the artist already got right.

<details>
<summary>Reproduce the measurements in Three.js</summary>

In an empty directory, place the repository’s [export folder](https://github.com/marcohildebrandmh-ops/booca-all-sports/tree/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/export) and install `three@0.180.0`. Run this as a Node.js ES module. No browser is required. It prints the closest sample index, its time in seconds, then the minimum distance and the distances at frames 29 and 30 in meters.

```js
import { readFileSync } from "node:fs";
import { AnimationMixer, LoopOnce, Vector3 } from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";

const meta = JSON.parse(readFileSync("export/fussball.clips.json", "utf8"));
const shot = meta.clips.find(c => c.key === "kopfball");
const bytes = Uint8Array.from(readFileSync("export/fussball.glb"));
const { scene, animations } = await new GLTFLoader().parseAsync(bytes.buffer, "");
const clip = animations.find(c => c.name === shot.name);
const mixer = new AnimationMixer(scene);
const action = mixer.clipAction(clip).setLoop(LoopOnce, 1);
action.clampWhenFinished = true;
action.play();

const head = scene.getObjectByName("Head");
function distance(t) {
  mixer.setTime(t);
  const i = t * shot.ball_fps, j = Math.floor(i);
  const ball = new Vector3(...shot.ball[j]);
  ball.lerp(new Vector3(...(shot.ball[j + 1] ?? shot.ball[j])), i - j);
  return head.getWorldPosition(new Vector3()).distanceTo(ball);
}
const gaps = shot.ball.map((_, i) => distance(i / shot.ball_fps));
const k = gaps.indexOf(Math.min(...gaps));
console.log(k, k / shot.ball_fps, gaps[k], distance(29 / 24), distance(30 / 24));
```

</details>

## Why the post says 1,678 sports and the repository says 414

[Marco](https://x.com/menrva33/status/2138226255048667557) wanted a paddling animation for his whitewater game. Five days later he announced a collection covering 1,678 sports and variants. What exactly was he counting?

I counted **1,928 distinct motion keys and 414 distinct sport categories** in `daten.json`. Another 1,264 names point to identical or related movements. The [lookup table](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/app/js/aehnlich.js), for instance, sends both beach basketball and walking basketball to existing basketball motions. A search result does not imply a separate recording session.

![One player chips the ball as the other closes in. Both actors share a clock and a coordinate system.](imgs/booca-all-sports/fx_lupfer.webp)

The football pack counts something different again. Of the 231 clips, 110 play roles in **55 two-player actions**. The other 121 are solo clips. In the chip above, `fx_lupfer` and `fx_lupfer_b` are the two players in the same play. The [export guide](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/export/README.md) puts them on one clock in one coordinate system. Zero both starting positions on import and you lose the distance between attacker and defender, even if each moves beautifully in isolation.

One more integration detail: the jumping, spinning goal celebration is keyed as `ju_siu` in the app and `ju_dre` in the export. The titles and descriptions match. A strict join on the key misses the entry.

Across the whole library, the production tags break down into 1,743 reconstructed motions, 167 mixed and 18 tagged as recordings. Mixed clips can also use capture data. **What you get is a searchable, editable motion library, not 1,928 separate motion-capture performances.**

## The squat gets a green light. What was measured?

![Booca’s squat. Watch the thighs on the way down, at the bottom and on the way back up.](imgs/booca-all-sports/kniebeuge.webp)

Watch the quadriceps as the athlete drops into the squat and rises again. The colors change smoothly. The evidence behind them changes in discrete steps.

The [production notes](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/README.md#how-the-figure-was-made) describe two bodies. One is for display. Starting from a generated reference image and a 3D model, the team mapped 25 muscle groups per side onto the male figure’s 38,755 vertices, extended the rig to 66 joints and transferred the joints and muscle map to the female figure. The other body, MyoFullBody, has 416 muscles and runs in MuJoCo. The team had it imitate movements to estimate missing values, then calibrated those estimates against published measurements. The repository ships the results, not that simulator.

During playback, the [coloring code](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/app/js/figur.js#L133-L141) blends between phases using 50 values across the two sides. You can pause on any frame and see a color. That does not mean anyone recorded an EMG sample for that frame.

Applying the [project’s rating function](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/studio/motion.py#L68-L78) to the 1,928 base entries, I counted **90 Verified (4.67%), 487 Partly backed and 1,351 Calculated**. [Switching to the female figure](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/app/js/stand.js#L8-L16) can lower a rating when the evidence lacks female participants.

The squat, `kniebeuge`, is one of those 90. Four phases crossed with 25 muscle groups give 100 cells, each holding a right/left pair. Just six cells are tagged as directly measured: the quadriceps, hamstrings and spinal extensors during descent and ascent. Eleven more have partial support. The other 83 appear on neither list. Look at the quadriceps alone:

| Phase | Right / left values in the file | Evidence for this cell |
| --- | ---: | --- |
| Descent | 43 / 43 | Direct measurement |
| Bottom | 68 / 68 | Partial support |
| Ascent | 75 / 75 | Direct measurement |
| Standing | 18 / 18 | Neither list |

A green light for the squat cannot vouch for every cell. These are display values for one example, not personal training targets. The project spells out its [limits on use](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/DISCLAIMER.md).

![Booca’s angle comparison screen for a shot on goal, not the header](imgs/booca-all-sports/angles.jpg)

Joint angles have a separate scorecard. The shot on goal above shows 10 out of 10 comparisons in range. The [angle data](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/app/a/winkel.json) covers only 65 motions across the entire library, with 260 of 321 comparisons flagged as in range. The [authors note](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/README.md#how-accurate-is-it) that they adjusted 19 of those motions against the same studies. A reference used to tune an animation cannot double as an independent test.

## Who checks the instruction “squat a little deeper”?

The most interesting part of the post for me was the invitation to have an AI edit a motion. After reading the [AllSports MCP tools](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/studio/server.py#L161-L265), here is how I would turn that request into something I could check. This is a proposed workflow based on the code. The test I ran was the Three.js analysis above.

1. Use `measure` to locate the lowest hip position and record the height of both ankles. Keep front and side views for comparison.
2. Around the bottom of the squat, use `move` to lower the hips by 5 cm with `keep_feet: true`. Inverse kinematics solves for a new leg pose while keeping the feet in place.
3. Run [`check`](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/studio/checks.py#L47-L97) for foot sliding and floor penetration. Use `picture` to compare the descent, bottom and ascent. Fixing just the lowest frame can move a jerk one frame earlier or later.

My favorite detail is in the save routine. The original stays intact and the edits go into `studio/my/<key>/edits.json`. [When publishing a revision](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/studio/motion.py#L148-L165), the program sets `ungeprueft` whenever edits remain, and the app displays Calculated. The squat got deeper, but the study participants never performed that new squat. The software cannot conjure fresh measurements.

There is also an [independent review procedure](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/.claude/skills/motion-gauntlet/SKILL.md#L10-L25). Inspect both figures at six times from two angles, then give a separate reviewer just the motion keys and ask for faults with timestamps. In one case a forearm had twisted roughly 280 degrees while passing every numerical check in place at the time. The [workflow notes](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/README.md#refine-motions-with-your-own-ai-allsports-mcp) say the 577 motions in version 1.1 went through the process. That does not establish the same coverage for all 1,928 motions today.

## Three shots to try with your own actor

When we looked at [Humanoit’s foot controls](../2026-12-18/2026-12-18-humanoit-feet-en.md), the question was whether a planted foot stayed planted. Some Booca clips add a ball, an opponent and a contact cue. Change the actor’s proportions and the bone rotations may transfer perfectly while the distances to the props change.

[Replacing the character in the web app](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/README.md#put-your-own-3d-model-in) requires preserving the 66 bones, their names and the bind pose, then transferring skin weights. The 22-bone football GLB I tested is a separate export. Before committing to a rig, I would shoot three tests:

- **A squat in profile.** With a different leg length, does the heel lift or the knee pop at the bottom?
- **A close-up of the header.** Check contact against the new forehead surface and ball radius, then watch again at delivery frame rate.
- **A two-player chip.** Keep both characters in the same world space. Can the defender get a foot there before the ball goes over it?

Those shots test contact with the ground, with a prop and with another actor. For an animator, the value of Booca is being able to narrow a problem down to something as specific as sample 74. Only then can you tell whether to change the rig, adjust the ball path or simply slide the whole shot by 1/60 of a second.

---

Motions, muscle data and images: [Booca All Sports](https://booca.org/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [three animated examples](https://github.com/marcohildebrandmh-ops/booca-all-sports/tree/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/gallery/img) and [angle screenshot](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/media/angles.jpg) are unmodified. Under the [project’s license terms](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/README.md#licence-in-one-minute), code is Apache 2.0; retain LICENSE and NOTICE when redistributing it. See [third-party credits](https://github.com/marcohildebrandmh-ops/booca-all-sports/blob/ba802ff80134aa35f25e3bfe1dfa1e1530120cfe/THIRD_PARTY.md) for capture data and other assets. The branding, promotional film and its music are excluded from these open licenses.
