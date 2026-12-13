# PortWatch VI Says 93.8%. How Close Is GTA VI to a Full PC Playthrough?

[PortWatch VI](https://portwatch-vi.xyz/) asks whether GTA VI runs on PC yet. Its answer is **“Mostly.”** A few lines below, a progress bar reads **93.8%**.

Are the last few missions holding things up? The math gives a surprisingly precise answer. **In this snapshot, every missing point comes from the graphics score. Finishing the story isn't in the formula.**

![PortWatch VI's headline shows vodka in the lead with ray tracing off at 93.8%, Playable as the furthest milestone and nine ranked builds.](imgs/portwatch-vi/pw-overall.png)

*Captured December 13, 2026. The site showed 4,919 testers and nine ranked builds. I checked the page, its public data and the scoring code. I didn't run the game.*

## Whose progress is this?

PortWatch VI is a fan-run tracker of community attempts to get a reportedly leaked Xbox Series build of GTA VI running on PC through emulation, recompilation or porting. It has no window into Rockstar's development schedule. [Rockstar's platform page](https://support.rockstargames.com/articles/4QfG4FmZCf5W1gS8jy4UVT/grand-theft-auto-vi-platform-editions-and-versions) lists PS5 and Xbox Series X|S.

Some teams try to supply system services a console program expects. Others translate code into a form that can run in a different environment. Players can compare the results without having to judge the engineering approach: Does the city appear? Can you move? Do buildings cast shadows? Will it fit in your graphics card's memory?

The tricky label is **Overall Progress**. The [homepage logic](https://github.com/4lwayz/portwatch-vi/blob/2b6902b9cc61077f0736109d11716fbbd572b22f/assets/js/app.js#L507-L554) takes each build's higher-scoring eligible ray-tracing mode, sorts the builds and puts the winner's score at the top. It's neither an average across the nine builds nor the percentage of players who got the game to run. The winner in this snapshot was `vodka` with ray tracing off.

## Controlling a character gets you to 30

Under the [site's rules](https://portwatch-vi.xyz/#method), the executable starts running at 6 points. The first frame brings it to 12, a responsive menu to 18 and a rendered game world to 24. Move a character around with a working HUD or pause menu and the build reaches **Playable**, worth 30 points.

The remaining 70 points cover three things. The site normalizes community results to a reference PC in the RTX 4070 and Ryzen 7 7700X class, targeting 1440p upscaled to 4K without frame generation. It isn't a lab full of identical PCs.

| Category | Points | Scoring rule |
|---|---:|---|
| Frame rate | 28 | Full credit at 30 fps. Extra frames earn nothing. |
| Visual fidelity | 28 | Testers judge the picture against Xbox Series X. Below 20 fps the score also falls in proportion to frame rate. |
| Memory use | 14 | VRAM supplies 60% of this mark and system RAM 40%. At or below 8 GB and 16 GB respectively, both get full credit. |

## Why does a better picture earn a lower score?

I switched the leaderboard between the two ray-tracing modes for the same build. Here's the result with ray tracing off:

![With RT off, vodka scores 93.8 at 33.1 fps with 78% fidelity, 8 GB VRAM and 11 GB RAM.](imgs/portwatch-vi/pw-off.png)

Under the [published formula](https://github.com/4lwayz/portwatch-vi/blob/2b6902b9cc61077f0736109d11716fbbd572b22f/assets/js/lab-engine.js#L73-L138), 33.1 fps earns all 28 frame-rate points. Memory earns all 14. The picture gets 28 × 0.78 = 21.84 points. The total is **30 + 28 + 21.84 + 14 = 93.84**, displayed as 93.8. The missing 6.16 points are exactly the unearned 22% of the graphics category.

Switch ray tracing on and fidelity climbs to 88%:

![With RT on, vodka scores 91.4 at 27.1 fps with 88% fidelity, 11 GB VRAM and 12 GB RAM.](imgs/portwatch-vi/pw-on.png)

The picture gains 2.8 points. But 27.1 fps costs about 2.71 points, and the jump to 11 GB of VRAM costs another 2.52. That leaves **30 + 25.29 + 24.64 + 11.48 = 91.41**, displayed as 91.4. Someone with plenty of VRAM who cares about reflections might prefer the lower-ranked mode.

There were 292 reports with ray tracing off and 272 with it on. Those samples explain the ranking. They don't establish that switching on ray tracing will cost exactly six frames per second on your PC.

## What would count as a playthrough?

Start with the sample. A mode needs [at least 25 testers and measurements for all required categories](https://github.com/4lwayz/portwatch-vi/blob/2b6902b9cc61077f0736109d11716fbbd572b22f/assets/js/lab-engine.js#L730-L790) to rank. Of the 292 reports with ray tracing off, the site lists 280 from NVIDIA users and just five from AMD users. It flags 31 of the 292 as having supporting evidence. For an AMD owner, the headline count of 4,919 testers is a poor guide to how much relevant evidence exists.

Look again at the small **0.15/h** on the first card. That's the pooled crash rate per hour. It doesn't directly enter the score. Imagine a build that always hangs at the end of one mission's cutscene. As long as the test sessions miss that scene, the bar could still look excellent.

I'd read 93.8% as a report card for graphics and performance. For a playthrough claim I'd want uninterrupted footage through mission completion, a successful save and reload, and independent reproduction on another PC running the same build. [A second tracker](https://gta6pconline.com/) separates the community scores from its own six-stage verification scale. That distinction explains how one site can say Playable while another still wants more evidence.

*Data: Compare the [selected fields from December 13 at 05:52 UTC](sources/portwatch-vi/lab-snapshot.json) with the [live community feed](https://portwatch-vi.xyz/data/community.json). The snapshot contains site aggregates, not individual test logs.*
