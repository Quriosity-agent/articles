# Talos Engine: How Can an AI Agent Prove It Fixed a Game Bug?

[中文](2026-12-15-talos-engine.md) · [Sean Pinnock’s announcement](https://x.com/SeanPinnock/status/2132888284900606079) · [Talos Engine](https://talosengine.ai/) · December 15, 2026 (UTC)

Mei walks along a gallery, turns and heads down the steps. About nine seconds in, the camera swings toward a distant palace. The team had two questions. Could you still distinguish the roofs from the cliffs during the turn? When Mei stopped, did the train of her robe pass through its lining?

The first question calls for a camera. For the second, the camera gets in the way.

![Mei turns toward the palace, descends the steps and comes to rest in Cloudcourt](imgs/talos-engine/cloudcourt.jpg)

*Frames from the [Cloudcourt replay](https://talosengine.ai/guides/cloudcourt-playtesting/) at roughly 6, 10, 14 and 18 seconds: before the turn, after it, on the stairs and at rest.*

## One walk, two tests

The Talos team kept the route and garden layout fixed while adjusting the framing and the mist between the peaks. After each edit they could compare matching frames before, during and after the turn, then watch the move at normal speed. Three good compositions can still hide a camera jump between them.

For the costume, the team exported the robe and lining geometry and tested edges of each layer against triangles in the other. I summed the eight routes in the [Build 92 CSV](https://talosengine.ai/fieldwork/cloudcourt-routes.csv): **21,020 sampled poses**, including 7,999 on the longest route, `round`.

The spreadsheet has just three columns: build, route and sample count. The [team reports](https://talosengine.ai/guides/cloudcourt-playtesting/) zero crossings between layers. You can’t verify that result from the CSV alone. The test excludes coplanar contact and intersections within a single layer. The hem can still stretch during a jog. **A clean lining and convincing cloth motion require different evidence.**

## Why build an engine around an agent?

In [his announcement](https://x.com/SeanPinnock/status/2132888284900606079), Sean Pinnock asks why an AI assistant can show changes to a Three.js scene almost immediately, yet often needs a person to open a level in a large editor and play up to the point of failure.

Talos has a Rust core and supports TypeScript gameplay scripts. [The editor connects to Codex, Claude Code and Cursor over MCP](https://talosengine.ai/ai/). Scripts, scenes and shaders can change while the game runs. Pinnock calls the layer that lets agents inspect the engine’s internal state Argus.

![Running scene, object list and agent activity in the Talos editor](imgs/talos-engine/tools.webp)

*[Official editor view](https://talosengine.ai/ai/). An agent’s edit history and the state of the running scene are separate things to check.*

Imagine a player closing their inventory, pressing space and falling into a gap. From the screenshot alone, an agent might increase jump velocity. Three checks would narrow the problem down first:

1. **Input.** Did the spacebar event make it past the menu to the character controller? If not, changing gravity won’t help.
2. **Simulation.** On the tick that received the command, was the character still grounded? Did vertical velocity change?
3. **Outcome.** Replay the inputs after the fix, check the landing position, then capture takeoff and landing to verify that the animation agrees.

[Deterministic simulation](https://talosengine.ai/determinism/) means the same build, starting state and inputs should reproduce the same result. After a fix, the point is to see whether the behavior changes as intended. Keep the build, too: the [known issues page](https://talosengine.ai/known-issues/) says 0.8.3 can’t play recordings from 0.8.2.

In our [open-source MOBA test](2026-12-15-open-source-moba-en.md), ten bots finished two matches on exactly the same tick, 22,763. That project used TypeScript. Reproducibility is hardly exclusive to Rust. What makes Talos interesting is giving one agent access to input handling, physics, frame profiles and screenshots.

## What got two to three times faster?

![A yellow car flies off an elevated track toward a train](imgs/talos-engine/jump.jpg)

*At 40.5 seconds in the [launch reel](https://x.com/SeanPinnock/status/2132888284900606079), you can see the jump. You can’t tell how long an agent spent tuning the landing.*

Pinnock reports agents completing tasks two to three times as fast while consuming one-third to one-half as many tokens. That’s **development time**, not frame rate. The [team’s comparison](https://talosengine.ai/why/) names Unity and Unreal, with the same model, prompt and constraints for tasks including a 3D platformer and a kart racer. Three.js was the inspiration for the workflow.

In one run, the team says four agents sharing a Unity editor caused 131 reloads and disconnects, costing over ten minutes. Talos can run multiple instances without drawing frames, so each agent can test independently. That’s a plausible source of savings. The comparison page doesn’t publish per-run inputs, failures and token bills, so I wouldn’t apply that multiplier to another project.

## Who pays for 5,000 connections?

![Color-coded formations of robots following prescribed paths](imgs/talos-engine/formation.webp)

*Replay from the [multiplayer experiment](https://talosengine.ai/multiplayer/). The robots followed prearranged paths with no character-to-character collisions.*

The relay forwards player inputs. Each full client advances the whole world locally. In a development-branch test, 9,000 inputs per second used about one-third of one CPU core and 94 MB of RAM **at the relay**. Each full client still had to simulate 5,000 characters 30 times per second. The team measured 13 to 20 milliseconds per simulation tick.

Only two or three machines ran full clients. Scripts drove most seats. The team used office and private networks and rendered the footage afterward from recorded inputs. This is evidence for a lightweight relay. It doesn’t establish that 5,000 people can fight on the same crowded bridge over the public internet. Even perfect agreement on positions says little about how quickly players see their controls take effect.

## Worth trying now?

The [platform comparison](https://talosengine.ai/showdown/) lists a Windows 10/11 editor, Windows and Linux game exports, and a WebGPU preview. There’s no native editor for a Mac mini yet. The [invitation beta](https://talosengine.ai/licensing/) is free, but the engine source isn’t public.

I checked the reel, official replay, CSV and documentation. I didn’t install Talos or reproduce the benchmarks. Before switching engines, I’d take a bug the team struggles to reproduce and start the clock when the player’s report arrives. Stop when the agent hands back the failing inputs, a before-and-after comparison and a repeatable test. Count how often a human had to open the editor along the way. That tells me more about the value of Talos than the size of the crowd in a trailer.
