---
source: https://x.com/OpenAI/status/2135014448427565210
canonical: https://openai.com/index/voyager/
date: 2026-12-21
---

# OpenAI Voyager and GPT-Ada: One Hour for a Quest, Two Weeks for a Game Prototype

[中文](2026-12-21-openai-voyager-gpt-ada.md) · December 21, 2026 · [OpenAI on X](https://x.com/OpenAI/status/2135014448427565210) · [Voyager](https://openai.com/index/voyager/)

By the time the hour started, the island existed. The character could move through it. The creators had placed characters on a 3D map, written dialogue and traced the route between challenges. An hour after handing that plan to GPT-Ada, the team could play through the quest.

How long did it take to build the island, the character and the tool that let a writer lay out the story on a map? [OpenAI’s game development account](https://openai.com/index/next-generation-game-development/) gives a second figure: about two weeks for a small team working with filmmakers to build the CRITTERZ prototype. **That hour falls inside those two weeks.** For a producer, the first number tells you whether you might try another version tonight. The second helps you plan for a first playable world. Neither includes the work the filmmakers had already put into the source material.

## What can you try today?

[OpenAI Voyager](https://openai.com/index/voyager/), announced on December 21, 2026, is a partnership program for selected companies and research organizations. GPT-Ada is the first model offered through it. Some partners will operate models directly. In other cases, OpenAI researchers will run experiments for them. The announcement names Codex, the API and partner platforms as access routes, with permissions tied to the project.

Downloading a game, calling the model and getting the editable game project are three separate things. At launch, the [game development page](https://openai.com/index/next-generation-game-development/) offered a roughly 1.8 GB research preview of CRITTERZ for Mac and Windows. Organizations with a project can [register interest](https://openai.com/form/voyager/). The [GPT-Ada system card addendum](https://deploymentsafety.openai.com/gpt-ada) covers evaluation and deployment considerations. It doesn’t announce a rollout to all subscribers.

## What happens when a player goes off script?

A film adaptation runs into trouble the first time a player does something the director never filmed. Say the player jumps into a pond. When the character climbs out, how does she shake herself dry?

The team gave GPT-Ada film clips and 2D concept art. According to the production account, the model picked up Skye’s timing from existing shots and used it to animate her in a new situation. Here’s how I’d judge the result: hide her face. Can you still tell who she is from the rhythm of the landing, the pause and the shake?

![The CRITTERZ character workbench with a motion preview, character and animation controls, and a timeline](imgs/openai-voyager-gpt-ada/character-studio.jpg)

*Source: [OpenAI’s game development account](https://openai.com/index/next-generation-game-development/). The team built Character Studio with Codex during production.*

I’d spend more time with the editor in that picture. Artists could adjust the brows, lids and mouth independently. A separate map editor put quest design in the hands of the creators. A director can say, “Keep the smile, just narrow her eyes a little.” A writer can say, “Move that line until after she enters the cave.” Give each note a control or an event to act on, and nobody has to describe everything that went right in the first take all over again.

The second prototype, Bite Size Town, takes the same question inside a solid object. A player can bite into a wooden duck. The freshly exposed surfaces need wood grain. The team reports that GPT-Ada worked from design references to make 16 large chunks and 37 smaller fragments. With the team refining how it fractured, the asset took about four hours to model, texture, set up for destruction and animate.

Two jobs happen at different times. During production the model prepared fragment shapes, interior textures and collision geometry, then grouped the smaller pieces into chunks. At runtime Unreal Engine’s Chaos physics system determines how those pieces separate and move. [Epic’s documentation](https://dev.epicgames.com/documentation/en-us/unreal-engine/cluster-geometry-collections-user-guide-in-unreal-engine) explains the hierarchy. Once the prop is built, the game doesn’t need to generate a fresh video of wood splitting every time the player takes a bite.

## Stop the rain. Does the car still hit the same bump?

![The rally cockpit in wireframe, showing the geometry of the wheel, wiper, road and driver](imgs/openai-voyager-gpt-ada/rally-mesh.webp)

![The rendered view from the same position, with sky reflected on the wet road and the dashboard in shadow](imgs/openai-voyager-gpt-ada/rally-final.webp)

*Both images come from the [Voyager demonstration](https://openai.com/index/voyager/). OpenAI credits this Blender scene to a Voyager candidate model without identifying it as GPT-Ada.*

The comparison reminded me of [our piece on 3D blockouts and shot continuity](../2026-12-18/2026-12-18-ai-video-blockout-en.md). A blockout can tell the camera where the road is. To get convincing camera shake inside the cockpit, it helps to know which tire hit a pothole first.

OpenAI says the simulation sampled the road under each tire 480 times a second. Suspension travel affected the driver in the seat and the camera on its mount. The 480 figure measures physics sampling, not video frame rate. The windshield droplets also contributed to the rain soundtrack, giving picture and sound a common source of events.

I’d ask for a revision. Lock the car’s speed, path, road surface and camera position, then stop the incoming rain. Streaks can stay on the glass. The patter should fade. The instant the wheel hits the pothole shouldn’t drift. Now move the camera to the passenger side and check whether the bump still lines up. That’s a test I’d request, not a result the wireframe and render establish on their own.

## Four different kinds of speed

Here’s how I read four more figures from the [launch experiments](https://openai.com/index/voyager/). These are reported results, not independent replications.

| Headline | What was measured | What it leaves open |
|---|---|---|
| 5.0× | Mean estimated throughput of passing RISC-V designs relative to a reference core, using simulated instructions per cycle and estimated clock speed | This was not measured on fabricated silicon. The average excludes failed designs. |
| Over 30% | A team of GPT-Ada agents improved inference throughput for GPT-6.3 Astra in Codex at comparable latency | Serving more traffic doesn’t imply an individual user waits proportionally less. |
| Two days | One engineer coordinated roughly 70 concurrent agents building a JavaScript engine, using over 3,000 cumulative agent-hours | A short calendar schedule can still consume substantial compute. |
| 58 seconds | The edited vase retrieval video draws on about 73 minutes across four sessions, including connection interruptions | Neither the clip length nor the entire recording window is a factory cycle time. |

There’s a footnote on the JavaScript engine chart. At about 45.5 hours the pass rate stood at 98%. The final 100% includes work by several models, and the denominator is the engineer’s selection of 99,162 tests. The public [jillclimb repository](https://github.com/openai/jillclimb) still describes the project as experimental. Passing a test suite, using an engine internally and replacing an existing production runtime each require different evidence.

![A two-armed robot retrieves a green vase from a 3D printer](imgs/openai-voyager-gpt-ada/robot-vase.webp)

*Source: [Voyager robotics experiment](https://openai.com/index/voyager/). After noticing the vase tilt, the robot used the camera on its free wrist to get a side view and guide the correction.*

## A production test for a small team

If a studio had the budget for one trial, I’d start two teams with identical licensed assets and the same playable quest. Give them a late director’s note: move a line until after a jump, change dusk to a rainy night and keep the landing animation intact. One team uses its regular tools, the other gets model assistance. The next day, swap projects and ask for one more change.

I’d record **time from note to playable build, total cost including review and compute, and how many previously approved details broke after the handoff.** A fast first pass can leave the next person with the rework. When someone who missed the first session can open the project the next morning, drag the line half a second later and leave the jump and lighting intact, I’ll put that hour on the next film’s schedule.
