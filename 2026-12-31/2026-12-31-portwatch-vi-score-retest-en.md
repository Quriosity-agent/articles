---
source: https://portwatch-vi.xyz/
date: 2026-12-31
snapshot: 2026-12-31T08:37:28.980Z
---

# PortWatch VI Revisited: How the Same GTA VI Numbers Scored 94.8 and 98.6

[中文](2026-12-31-portwatch-vi-score-retest.md) · December 31, 2026 · [PortWatch VI](https://portwatch-vi.xyz/) · [Our first test](../2026-12-13/2026-12-13-portwatch-vi-en.md)

I raised the score of PengVIn, a community GTA VI port, from **94.8 to 98.6** without changing the game, swapping a GPU or asking anyone to run the benchmark again. All I changed was the PortWatch VI scoring function.

That is why two screenshots taken 18 days apart cannot establish that the PC port advanced by 4.8 percentage points. On [December 13](../2026-12-13/sources/portwatch-vi/lab-snapshot.json), vodka led with 93.8 and ray tracing off. Today PengVIn leads with ray tracing on. The scoring rules changed along with the winner.

![PortWatch VI puts PengVIn at 98.6%. The furthest milestone is Playable, with 1,640 testers and nine ranked builds.](imgs/portwatch-vi-score-retest/overall.png)

*PortWatch VI tracks unofficial efforts to port or emulate GTA VI on PC. The headline shows the highest qualifying community score, not the developer’s progress on an official PC release. I checked the [December 31 snapshot at 08:37 UTC](sources/portwatch-vi-score-retest/lab-snapshot.json), tried the filters on the live site and ran both scoring functions. I did not run the game.*

## One set of inputs, two scores

First I ran the archived vodka numbers through the [old function](https://github.com/4lwayz/portwatch-vi/blob/2b6902b9cc61077f0736109d11716fbbd572b22f/assets/js/lab-engine.js#L74-L138) and reproduced the original 93.8. Then I gave that function and the [one the website loads today](https://portwatch-vi.xyz/assets/js/lab-engine.js?v=4d6343b3) identical PengVIn inputs: Playable, 39.3 fps, 96% graphical fidelity, 13.2 GB of VRAM and 10 GB of system memory.

| Component | Old formula | New formula |
| --- | ---: | ---: |
| From launch to player control | 30 | 30 |
| Frame rate | 28 | 35 |
| Graphical fidelity | 28 × 0.96 = 26.88 | 35 × 0.96 = 33.60 |
| Video and system memory | 14 × 0.706 = 9.884 | Not scored |
| **Displayed total** | **94.8** | **98.6** |

The key is the 13.2 GB of VRAM. The old scale awarded 60% of the VRAM component at 12 GB and 30% at 16 GB. Interpolating gives 51% at 13.2 GB. System memory earned full marks at 10 GB. Weight the two 60:40 and you get 0.6 × 0.51 + 0.4 × 1 = 0.706. On December 29, the site split those 14 points equally between frame rate and fidelity. **Your card can still run short of memory. The leaderboard no longer deducts points for it.**

The 3.8-point difference isolates the scoring change. The 94.8 is a calculation on today’s inputs, not a historical PengVIn result. Subtracting 3.8 from the 4.8-point headline gain would not give us a point of engineering progress. The builds, ray tracing settings and samples all changed.

I also tried a few hypothetical inputs in the new `labScore`. At 96% fidelity, **30, 39.3 and 60 fps all scored 98.6**. The base frame-rate component fills at 30 fps. Bonus points start only above 60. At 70 fps and 90% fidelity, the function returned **107 points** with the milestone still set to `playable`. A bonus can take the number over 100 without making up the missing fidelity for the milestone. Neither tells us whether the story can be finished.

## Why does selecting NVIDIA still show 286 testers?

The row of GPU buttons above the [Series X leaderboard](https://portwatch-vi.xyz/#race) matters more to someone trying to predict performance. I selected NVIDIA. The PengVIn card showed 286 testers, 39.3 fps and 98.6 points. All three numbers were identical to the unfiltered result.

![NVIDIA is selected, but the PengVIn card still shows 286 testers, 39.3 fps and 96% fidelity.](imgs/portwatch-vi-score-retest/NVIDIA.png)

I switched to AMD. The card changed to 265 testers, 40 fps and 99 points.

![Selecting AMD changes the card to 265 testers, 40 fps and 97% fidelity.](imgs/portwatch-vi-score-retest/AMD.png)

The two brands appear to be just 0.7 fps apart. The catch is that one card represents the whole sample. Only the other represents a brand-specific group.

The [page code](https://portwatch-vi.xyz/assets/js/app.js?v=4d6343b3) asks two separate questions. First, `labRunsOn` decides whether to show a build under the selected label. Then `filteredView` looks for a score from that subset. With both a GPU brand and an operating system selected, it tries the combination, the brand alone, the system alone and finally the overall result. Pick only NVIDIA and the card keeps the overall numbers if a complete NVIDIA score is unavailable.

The [public feed](https://portwatch-vi.xyz/data/community.json) has 29 NVIDIA and 274 AMD performance reports under PengVIn’s `byVendor`. Yet `filters` has only AMD, Windows, Linux and two AMD combinations. No NVIDIA. Under the [aggregation rules](https://portwatch-vi.xyz/assets/js/lab-engine.js?v=4d6343b3), a hardware label needs less evidence than a separate score covering both performance and fidelity. The published aggregates do not identify which specific requirement the NVIDIA subset missed.

Three different frame rates help explain the confusion:

- **39.3 fps** is the median of the frame rates players reported on their own PCs. The new formula uses it for the overall score.
- **38.2 fps** is the site’s estimate for a reference PC, published as `refFps`. The old system scored this kind of estimate. Both numbers clear 30, so substituting 38.2 in the old formula still gives 94.8.
- **28.7 fps** is `byVendor.NVIDIA.fps`, a weighted, hardware-adjusted figure used to assess brand support. It is not the raw median of the NVIDIA players’ results either.

**Two clicks cannot tell you which of two similarly priced GPUs is faster.** That comparison needs the same build, scene, CPU and graphics settings.

## Why a 99 misses the leaderboard

In the same feed, WingVIn scores 99 with 33.3 fps and 97% fidelity. It has **18 testers and 19 reports**. The main board requires 25 testers, measurements for all scoring components and no pending review for an unusual burst of new accounts. The headline is the highest score that qualifies. Former leader vodka is now marked `retired`; treating `vodka-continued` as another point on the same time series would be a mistake.

The sitewide report count fell from 9,001 to 2,577. The current rules count valid reports from the last 14 days, and results with ray tracing off stopped qualifying on December 16. Our snapshots are 18 days apart. Every report from the first snapshot had aged out by the second. The aggregates cannot separate the effect of rule changes from changes in participation.

## The board without rankings

Switch to Series S and the scores disappear. PengVIn shows 33 fps alongside a count of two testers. Comparing those two people with the 286 on Series X would hardly establish that lowering the resolution slows the game down.

![The unranked Series S view shows PengVIn at 33 fps from just two testers.](imgs/portwatch-vi-score-retest/series-s.png)

The more promising development is the [site’s December 31 announcement](https://portwatch-vi.xyz/data/pinned.json). The team says it has moved report submission to VIrage, while noting that some builds may not fully support it yet. That does not tell us that every older report in the two-week window used the new procedure.

Under the [VIrage 1.1.0 test specification](https://github.com/VIrage-bench/VIrage/blob/v1.1.0/docs/portwatch.md), Series X upscales 1440p to 4K with both ray-traced shadow settings on Ultra. Series S upscales 720p to 1080p with both on Low. Both disable frame generation and motion blur. A reference route has seven passes, each run once to warm up and once to measure. Reports can record average fps, 1% lows and 99th-percentile frame time.

My favorite detail is how the specification handles failure. If the first six passes qualify but the final **220 km/h** pass fails, the first six can be verified individually and kept. The seventh must still be marked as a failure.

Imagine walking through town smoothly and then freezing every time you drive across a bridge at speed. What you want to know is whether the next build can cross that same bridge at the same speed. **That failed pass is worth following more closely than the jump from 98.6 to 99.**
