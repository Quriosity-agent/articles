---
source: https://x.com/JamesDa55049936/status/2138417351460864376
video: https://x.com/0xcarrera/status/2138022361802702867
physics: https://rapier.rs/docs/user_guides/javascript/rigid_bodies/
bundler: https://github.com/richardtallent/vite-plugin-singlefile
date: 2026-12-30
---

# Building a Jet Ski Game with AI: 20 GitHub Repos and One Runaway Hull

[中文](2026-12-30-ai-game-repos-jet-ski.md) · December 30, 2026 · [Lu Yao’s list](https://x.com/JamesDa55049936/status/2138417351460864376) · [Carrera’s original video](https://x.com/0xcarrera/status/2138022361802702867)

Before asking an AI to draw an ocean for a jet ski race, try a simpler assignment. Use a one-kilogram ball for the hull. Gravity pulls down with 9.81 newtons. Push up with the same force. Leave the throttle alone. Where should the ball be a second later?

I ran three versions in a browser. Twice, the ball stayed put. The other time it was heading straight up at **289.39 meters per second**.

All three used Rapier. The difference came down to one verb: the programmer thought the function would **set** the force for this frame. It **added** the force to what was already there.

[Lu Yao’s roundup](https://x.com/JamesDa55049936/status/2138417351460864376) recommends 20 GitHub projects to help Claude Code or Codex build games from existing components. It ends with a brief for a jet ski race: Three.js, Rapier, Postprocessing and ZzFX, with waves, drifting, collisions, opponents and a clock. It’s a good way to find out exactly how much work that list saves.

![Carrera’s seven layers: engine, world, physics, light, controls, sound and friends](imgs/ai-game-repos-jet-ski/layers.jpg)

*Frame from [Carrera’s December 29 video](https://x.com/0xcarrera/status/2138022361802702867), about 1.9 seconds in. Neither post links to a complete jet ski project. I built the small physics and packaging tests below. The flying ball is from my experiment, not a bug I spotted in the video.*

## Where did 289.39 come from?

The [Rapier rigid-body guide](https://rapier.rs/docs/user_guides/javascript/rigid_bodies/) says an applied force persists across simulation steps until cleared. I ran 60 fixed steps in one second, applying the force through the center of the ball. No drag, no other bodies to collide with.

| How the force is applied | Upward force at step 60 | Vertical speed after one second |
| --- | ---: | ---: |
| Add it once at the start | 9.81 N | 0 m/s |
| Add it every step, keeping the previous force | 588.60 N | 289.39 m/s |
| Clear the old force and add it again each step | 9.81 N | 0 m/s |

In the second run, the first step balances perfectly. The second step has two upward forces and only one downward pull from gravity. By the last step, the net upward force is 59 times the ball’s weight. Add the changes in velocity and you get `9.81 × (0 + 1 + … + 59) / 60 = 289.395` m/s. The browser returned `289.3949279785156`. **You can predict the speed of the runaway hull before rendering a frame.**

Applying a force once passes the still-water test. Out on a wave, buoyancy needs to change with immersion. I’d clear the previous forces and torques in one place, let buoyancy, propulsion and drag each add their contribution, then step the world. If the engine clears the forces again after the buoyancy calculation, it wipes out the very force keeping the hull afloat.

## Waves on screen, flat water under the hull

A crest reaches the bow half a second before it reaches the stern. You expect the nose to lift, then the hull to slap back down. If a shader moves the surface vertices while the physics engine assumes a flat plane, even perfect reflections in the distance won’t save that close-up.

I’d build the first pass around three things you can check separately:

1. **Get one wave right.** Start with a sine wave. Give the renderer and the simulation the same amplitude, wavelength, direction, speed and simulation clock to evaluate the surface height `h(x, z, t)`. Pause and draw four lines from the hull. Each tip should meet the visible surface.
2. **Let the bow lift first.** Put a sample point on each side of the bow and stern. Push only at submerged points, increasing lift with depth and damping the bounce using vertical speed relative to the surface. Applying each force at its own point with `addForceAtPoint` lets the craft pitch and roll. This is an arcade approximation, not a model of a planing hull.
3. **Wait for contact before making a splash.** Cut the spray in midair. Use relative speed at reentry to drive the sound and the burst of water. Turn off the particles and watch the hull. You should still be able to tell when it landed.

That puts **Three.js and Rapier** first on my list. On the first lap I want to know whether easing off the throttle will let me carve a tight turn around the second buoy. The glow on the boost and the sound of the landing can wait.

## Pick from the 20 repos by the question at hand

![All 20 repositories in Carrera’s video at about 23.2 seconds](imgs/ai-game-repos-jet-ski/list.jpg)

*The roundup at about 23.2 seconds. I’ve regrouped the projects below. For example, the video files Babylon.js under physics, but it can run the whole game.*

| Question | Projects from the post | What I’d use them for |
| --- | --- | --- |
| Who draws the frame? | [Three.js](https://github.com/mrdoob/three.js), [Babylon.js](https://github.com/BabylonJS/Babylon.js), [PlayCanvas](https://github.com/playcanvas/engine), [LittleJS](https://github.com/KilledByAPixel/LittleJS) | Pick a primary framework. I’d try LittleJS for an overhead slalom and Three.js for this particular wave surface and chase camera. |
| How do small games fit so much in? | [Q1K3](https://github.com/phoboslab/q1k3) | Read the source of a tiny first-person shooter. It’s a finished game, not another engine to install. |
| Where do the course and shore come from? | [WaveFunctionCollapse](https://github.com/mxgmn/WaveFunctionCollapse), [Procedural Terrains](https://github.com/ZyFou/ProceduralTerrains), [EZ-Tree](https://github.com/dgreenheck/ez-tree), [Spark](https://github.com/sparkjsdev/spark) | Tile constraints, terrain, trees and Gaussian splats, respectively. The original WFC project is in C#. Valid neighboring tiles don’t guarantee a navigable course. Spark can render a pier; you still need collision geometry to hit it. |
| How do I steer, see and crash? | [Rapier](https://github.com/dimforge/rapier), [camera-controls](https://github.com/yomotsu/camera-controls), [nipplejs](https://github.com/yoannmoinet/nipplejs) | Rigid bodies and contacts, camera transitions and a touch joystick. Turn radius, camera lag and steering return need playtesting. |
| How do I dress up the sea and boost? | [LYGIA](https://github.com/patriciogonzalezvivo/lygia), [Postprocessing](https://github.com/pmndrs/postprocessing), [00GameDevs VFX](https://github.com/00vchannel/00GameDevs-VFX-Library), [WebGL Fluid Simulation](https://github.com/PavelDoGreat/WebGL-Fluid-Simulation) | Shader functions, image effects, ready-made Three.js effects and a fluid demo solve different problems. A convincing plume tells you nothing about the force on the hull. |
| How do players know they’ve finished? | [ZzFX](https://github.com/KilledByAPixel/ZzFX), [Anime.js](https://github.com/juliangarnier/anime) | Trigger a sound and a timer animation from the same valid crossing. Don’t let the end of the animation decide the race time. |
| Send a file or race a friend? | [vite-plugin-singlefile](https://github.com/richardtallent/vite-plugin-singlefile), [Trystero](https://github.com/dmotz/trystero) | One handles packaging, the other connects browsers. For a solo time trial I’d start with the first. |

One cost is easy to overlook. [LYGIA’s public license](https://github.com/patriciogonzalezvivo/lygia/blob/main/LICENSE.md) allows free noncommercial use and gives a company one shared 30-day commercial trial. For a commercial release, check the [project’s other licensing options](https://github.com/patriciogonzalezvivo/lygia#license) while choosing shaders. Inlining code in HTML doesn’t change its terms.

## The single-file test: take only the HTML

I used the first image in this article: 720 pixels wide, 83,735 bytes. All the page had to do was display the picture and calculate the three velocities. Both builds used [vite-plugin-singlefile](https://github.com/richardtallent/vite-plugin-singlefile) and [Rapier’s compatibility package](https://rapier.rs/docs/user_guides/javascript/getting_started_js/), which embeds WebAssembly in JavaScript.

I opened each build in its output folder, then copied just its `index.html` to an empty directory. In both locations I used offline Chromium 143 over `file://` and read the image’s natural width and the simulation results.

| Image source | Uncompressed HTML bytes | Width in build folder | Width after moving HTML alone | Physics |
| --- | ---: | ---: | ---: | --- |
| Relative path to a file copied from `public` | 2,236,861 | 720 | 0 | Passed |
| Imported with [`?inline`](https://vite.dev/guide/assets#explicit-inline-handling) | 2,348,532 | 720 | 720 | Passed |

The first build reported `ERR_FILE_NOT_FOUND` yet printed all three velocities correctly. The second cost **111,671 extra bytes** in the HTML and kept the image. These are sizes for a physics test page, not for an entire game. If that image had been a track texture, a tester might not have found the problem until level two.

<details>
<summary>Reproduce both tests with two files and a JPEG</summary>

I used Node.js 22.22.3. Start in an empty folder with [layers.jpg](imgs/ai-game-repos-jet-ski/layers.jpg) and the two files below. Run the commands and move each HTML file out on its own. The numbers on the page correspond to applying the force once, accumulating it and resetting it each step. Byte counts can vary with the build environment.

```sh
npm install -D vite@7.3.1 vite-plugin-singlefile@2.3.0 @dimforge/rapier3d-compat@0.19.3
mkdir -p public
cp layers.jpg public/layers.jpg
npx vite build --mode loose
npx vite build --mode packed
```

`vite.config.mjs`

```js
import { viteSingleFile } from "vite-plugin-singlefile";

export default ({ mode }) => ({
  plugins: [viteSingleFile()],
  publicDir: mode === "loose" ? "public" : false,
  build: { outDir: "dist-" + mode }
});
```

`index.html`

```html
<!doctype html>
<meta charset="utf-8">
<title>Rapier: one second</title>
<pre></pre>
<img alt="Layers" width="240">
<script type="module">
import R from "@dimforge/rapier3d-compat";
import picture from "./layers.jpg?inline";
document.querySelector("img").src =
  import.meta.env.MODE === "loose" ? "./layers.jpg" : picture;

function speed(mode) {
  const world = new R.World({ x: 0, y: -9.81, z: 0 });
  world.timestep = 1 / 60;
  const b = world.createRigidBody(R.RigidBodyDesc.dynamic());
  world.createCollider(R.ColliderDesc.ball(0.1).setMass(1), b);
  for (let i = 0; i < 60; i++) {
    if (mode === "reset") {
      b.resetForces(true);
      b.resetTorques(true);
    }
    if (i === 0 || mode !== "once")
      b.addForceAtPoint({ x: 0, y: 9.81, z: 0 }, b.translation(), true);
    world.step();
  }
  const v = b.linvel().y;
  world.free();
  return v;
}
R.init().then(() => {
  const results = ["once", "repeat", "reset"].map(speed);
  document.querySelector("pre").textContent = JSON.stringify(results);
});
</script>
```

</details>

[Salmon Run](../2026-12-19/2026-12-19-salmon-run-webgpu-en.md) made a useful trade-off: the playable river, textures and sound travel in the file; the demo film stays online. “You can play offline” is a more precise promise than “every button works offline.”

Multiplayer raises a different question. [Trystero](https://github.com/dmotz/trystero#readme) can use public signaling services to introduce two browsers. Suppose one machine says it crossed the line first and the other never saw it round the last buoy. Who decides? If the goal is simply to challenge a friend, I’d send a timestamped recording of my path and let them race a translucent ghost of my best lap.

## The first prompt I’d give the agent

> Build a three-buoy jet ski time trial in Three.js and Rapier. Use blockout geometry. Skip opponents, leaderboards and postprocessing. Run physics at 60 fixed steps per second and show the four water samples under the hull. Record throttle and steering for one turn. Replay by physics step at 30 and 60 rendered frames per second. Report gate times, path divergence and collision counts. Skipping the second buoy must invalidate the lap. Finally, copy only the HTML into an empty directory, open it offline, finish a lap and report missing assets.

I’d watch that turn twice. First with the debug lines on, to check that the bow lifts as the crest arrives. Then I’d switch them off and hand the keyboard to a friend. If they clip the second buoy and immediately restart because they want to lift off the throttle a little earlier, it’s time to give them a beautiful ocean.
