# Inside Nightglass Afterstrike: Two Events, One Frame, 21 Milliseconds Apart

[中文](2026-12-17-nightglass-afterstrike.md) · December 17, 2026 · Hands-on code review

Frame 42 appeared twice in the timing sheet for a game effect. One entry marked the first jet of water on a lake. The other marked the second toll of a bronze bell. In the column for seconds, the water led by half a frame.

That detail caught my attention more than the enormous bell hanging over the water. If the game stutters here, will it still know which event came first?

![Afterbell paused at 2.917 seconds with the bell at upper right and seven jets across the lake](imgs/nightglass-afterstrike/bell-front.jpg)

*The locally built offline viewer, paused at 2.917 seconds. The display rounds to two decimal places.*

[The linked repository](https://github.com/donghaozhang/nightglass-afterstrike) is a fork of [Kevin Ngo’s original project](https://github.com/kevintngo/nightglass-afterstrike). Both main branches pointed to [`f79f987`](https://github.com/donghaozhang/nightglass-afterstrike/commit/f79f9874764a84ff2ccf8a0191d762327a26aa7e) when I checked. The kit contains eleven Three.js and WebGL 2 attacks that aren’t tied to any particular character. Bring your own map, characters and combat rules, and take a single attack with you.

## Stop the clock and move the camera

I selected Afterbell, the fifth attack, paused it and dragged the camera around. In the first shot the bell hangs at the upper right, with the row of jets stretching toward it from the lower left. Now the bell is on the left and the nearest jets are on the right. Watch what happens to the reflection.

![Same instant after orbiting the camera, with the bell at upper left and a different view of its reflection](imgs/nightglass-afterstrike/bell-side.jpg)

Then I clicked **Isolate**. The distant rocks and much of the lake disappeared. The bell, jets and expanding ring of light remained. The playhead never moved.

![The isolated effect from the same angle, with the environment hidden](imgs/nightglass-afterstrike/bell-isolated.jpg)

How many images does it take to build something like this?

I counted **five JPEGs, 101 GLSL files and 54 JavaScript modules** under `source/` in this revision. The [build script](https://github.com/donghaozhang/nightglass-afterstrike/blob/f79f9874764a84ff2ccf8a0191d762327a26aa7e/tools/build.mjs#L22-L28) puts those five stills on the attack selection buttons along the bottom. The eleven animated previews live separately in the documentation. The bell and jets have geometry; code drives the water, particles and light. The shader file count covers both collections and their environments. It tells us little about the number of passes in one frame.

The author’s silent loops show the motion: [Afterbell](imgs/nightglass-afterstrike/afterbell.webp) and [Split Second](imgs/nightglass-afterstrike/split-second.webp). Both contain flashes and camera movement.

## What happened on frame 42?

Afterbell lasts 6.75 seconds. Two resonances, seven geysers, a plunge and a cleave give it eleven gameplay markers. Here are four records from the built `dist/contacts-iii.json`:

| Event | Seconds, rounded to six decimals | Frame at 24 fps | Exported frame |
| --- | ---: | ---: | ---: |
| First resonance | 0.541667 | 13 | 13 |
| First geyser | 1.729167 | 41.5 | 42 |
| Second resonance | 1.750000 | 42 | 42 |
| Plunge | 4.083333 | 98 | 98 |

The [exporter](https://github.com/donghaozhang/nightglass-afterstrike/blob/f79f9874764a84ff2ccf8a0191d762327a26aa7e/tools/export-markers.mjs) keeps the original seconds and rounds the frame number. The two events are 1/48 of a second apart, about 20.8 milliseconds. Frame numbers make handy editing cues but poor unique keys: one entry could overwrite the other.

That gap is between markers. The [jet animation](https://github.com/donghaozhang/nightglass-afterstrike/blob/f79f9874764a84ff2ccf8a0191d762327a26aa7e/source/iii/fx/afterbell.mjs#L142-L159) starts its rise 0.82 frames before its marker. The table alone can’t tell us the precise interval between the first visible spray and the sound reaching a listener.

I used the built module to advance playback to 1.70 seconds, cleared the callback log and simulated a single 60-millisecond update.

| Operation | Callbacks observed |
| --- | --- |
| Advance from 1.70 to 1.76 seconds | `geyser`, then `resonance` |
| Advance again to 1.77 seconds | No duplicates |
| Return to 1.70 and use `seek` to jump to 1.76 seconds | Neither fired |

[Two loops in the player](https://github.com/donghaozhang/nightglass-afterstrike/blob/f79f9874764a84ff2ccf8a0191d762327a26aa7e/source/iii/fx/player.mjs#L104-L132) explain it. During playback, the cursor dispatches every marker it crosses. When you scrub, the cursor simply moves past the new time. A slow update can catch up on notifications; an artist can scrub back and forth without repeatedly hitting the same target.

Both callbacks arrived in the same update. No extra frame appeared on screen. If an enemy moved out of range during those 60 milliseconds, the game still has to decide which instant to use for its collision check.

## Building a wave and a bell tone

The [water shader](https://github.com/donghaozhang/nightglass-afterstrike/blob/f79f9874764a84ff2ccf8a0191d762327a26aa7e/source/iii/fx/glsl/pond.glsl) starts with a question you can ask anywhere on the lake. How far is this point from the source, and how far has the wave traveled?

```text
signed distance from wavefront = distance from source - speed × elapsed time
```

Near zero, the ring is crossing that point. A cosine supplies the oscillation, and the amplitude decays over time. The first resonance travels at 6.22 scene units per second, the second at 4.73. They start in different places. Each jet adds smaller disturbances as it rises and falls.

The [bell synthesizer](https://github.com/donghaozhang/nightglass-afterstrike/blob/f79f9874764a84ff2ccf8a0191d762327a26aa7e/source/iii/fx/synth.mjs#L356-L450) layers frequencies instead. The first two strikes use 171 Hz and 153 Hz as their respective starting points. For each, the code builds a bank of 16 partials from frequency ratios. Each partial gets a slightly detuned pair of tones panned to different positions. High frequencies fade faster; the low ones linger. The build can export the result as a 48 kHz stereo WAV.

I like being able to change the wave speed without redrawing seven jets, or retune the bell without touching the lake. Move the second toll half a second earlier, though, and you’ll need to check the [contact positions and timing](https://github.com/donghaozhang/nightglass-afterstrike/blob/f79f9874764a84ff2ccf8a0191d762327a26aa7e/source/iii/fx/afterbell.mjs), the [audio cues](https://github.com/donghaozhang/nightglass-afterstrike/blob/f79f9874764a84ff2ccf8a0191d762327a26aa7e/source/iii/fx/catalog.mjs) and the start of the wave in the shader. Editing one number won’t automatically update the others.

## What the game still has to do

The original six attacks share a courtyard and expose 21 markers. The next five have five settings and another 69 markers. There’s a coordinate trap here. [Collection II’s onStrike](https://github.com/donghaozhang/nightglass-afterstrike/blob/f79f9874764a84ff2ccf8a0191d762327a26aa7e/docs/Integration.md) reports positions in the parent’s space. [Collection III’s onHit](https://github.com/donghaozhang/nightglass-afterstrike/blob/f79f9874764a84ff2ccf8a0191d762327a26aa7e/docs/Afterstrike-III.md) reports world coordinates. Read the exported JSON directly and you get attack-local positions.

If only the bell hitting the lake should deal damage, handle just `plunge`. To knock enemies back as the first ripple reaches them, track an expanding ring and decide whether it can hit the same target twice. **Ninety markers give the game ninety occasions to make a decision.** The game owns collision detection, damage and the rules for resolving each hit.

The [integration guide](https://github.com/donghaozhang/nightglass-afterstrike/blob/f79f9874764a84ff2ccf8a0191d762327a26aa7e/docs/Afterstrike-III.md#one-effect) draws another important boundary. A blade can lift sections of the bridge in the showcase. Importing the attack won’t cut through the bridge on your map. The host scene also has to supply the reflections, camera work and bloom. To judge how much of the look you’re getting, start with the third screenshot and work back to the first.

I ran `npm test` on Node.js 22.22.3. Both collections passed their build, event, geometry and audio checks. I also opened the offline viewer in a browser to test pausing, orbiting and hiding the environment. I didn’t benchmark mobile devices or test multiplayer synchronization.

To reproduce the camera test, run `npm ci` and `npm run build` in the repository root. Open `dist/index.html`, select III, press `5`, pause with Space, drag to orbit and press `I` to hide the environment.

You can stop a picture on frame 42. The game needs to know what happened on the way there. The next time I evaluate a reusable effects pack, I’ll look for the timing sheet first.

*Screenshots from the local build. Animated previews from the project documentation. Project by Kevin Ngo; [original MIT license](imgs/nightglass-afterstrike/LICENSE).*
