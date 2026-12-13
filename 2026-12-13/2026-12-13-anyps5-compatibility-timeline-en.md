# AnyPS5: How Far Away Is Broad PS5 Compatibility on PC?

**From December 2026, I'd allow 6–18 months for more selected games to work reliably on documented setups, and 2–5 years for a useful layer covering a substantially broader set of offline games. There is no credible date for every PS5 game and app to work on both Windows and Linux. Some may never match the original experience.** These are conditional engineering estimates, not maintainer targets or projections from commit counts.

## Why did the percentage fall?

[Our October audit](../2026-10-01/2026-10-01-anyps5-native-relinker-progress-metrics-audit-en.md) recorded 2,573 out of 3,034 library functions on October 9. On December 13 the [official progress feed](https://boykopovar.github.io/AnyPS5/progress.json) showed 20,578 out of 40,085, or 51.34%, and [v0.1.6](https://github.com/boykopovar/AnyPS5/releases/tag/v0.1.6) was published. The denominator grew by more than an order of magnitude. The drop from 84.81% does not establish a compatibility regression, and the larger count is no basis for estimating completion dates.

The [counting rules](https://github.com/boykopovar/AnyPS5/blob/main/docs/dev/PROGRESS.md) classify functions and recognizable stubs in source, not their behavior across retail games. Likewise, the old 1,166 out of 1,166 GPU figure counted opcode names. Newer shader reporting distinguishes instruction forms, decoding and the presence of translation cases. Recognizing an instruction doesn't prove correct rendering, much less a game that can be finished.

## Even a small game doesn't have one compatibility status

A [Dreaming Sarah discussion](https://github.com/boykopovar/AnyPS5/discussions/3003) records stable 60 fps gameplay on Windows and a separate report of playability on Linux with AMD graphics. [Another Windows report on an RX 6700 XT](https://github.com/boykopovar/AnyPS5/discussions/3018) got only as far as the first frame before crashing. The builds and drivers differ, so this is not an OS comparison. It does show why a useful compatibility entry specifies the game version, AnyPS5 build, OS, GPU and driver.

[Animal Well reports](https://github.com/boykopovar/AnyPS5/discussions/966) document early rooms on Windows and entry into the first room on Linux. A few minutes of gameplay tells us more than a menu screenshot, but leaves save recovery, later levels and regressions untested. These are community reports, not fresh v0.1.6 tests performed for this article.

## How is it different from an emulator?

[The AnyPS5 relinker](https://github.com/boykopovar/AnyPS5/blob/main/docs/dev/ARCHITECTURE.md) rewrites the executable and its imports **before launch**, producing a Linux ELF or a Windows PE. The host loader then brings the game and compatibility libraries into the process. A typical emulator loads the game itself and provides a guest environment at runtime. Since the PS5 and most PCs share x86-64, some PS5 emulators also execute much of the game's CPU code directly. That's not unique to AnyPS5. Both approaches still have to reproduce PS5 system interfaces and map GPU work to something the PC can execute.

Moving conversion and linking ahead of launch can remove some work from runtime. It doesn't automatically shorten texture uploads, shader compilation or GPU waits. If the GPU is holding up the frame, less CPU overhead may not improve frame rate. A general speed claim needs a comparison on the same machine, game, scene and graphics settings.

## AAA games have to clear two hurdles

**Getting into a level is different from playing it smoothly.** An [early Astro Bot bring-up report](https://github.com/boykopovar/AnyPS5/issues/351) lists memory mapping, thread synchronization and system interfaces among the things that needed work before the first draw calls. Once a level loads, the GPU brings its own problems: when to upload a texture, when to free an old resource and when to submit the next draw. Too little synchronization can corrupt the picture or crash the game. Too much means each frame spends time waiting.

In one [Windows Astro Bot report](https://github.com/boykopovar/AnyPS5/issues/18020), the first level fell from about 3 fps to 0.7 fps as the device-local memory heap filled. Changing the upload staging settings held it at about 3.3 fps. That's a community diagnosis of one build and setup, not a benchmark of the latest release. It shows why covering the tracked GPU instructions doesn't settle resource management or frame pacing. I'd assess AAA compatibility with complex levels, frame times during scene transitions and the ability to quit and resume a save, not a first-frame screenshot.

## Can a Mac mini run it? Start with the two repositories

| Project | What it provides on Mac |
| --- | --- |
| [boykopovar/AnyPS5](https://github.com/boykopovar/AnyPS5) | The relinker-only build can run on Apple silicon. [Upstream v0.1.6](https://github.com/boykopovar/AnyPS5/releases/tag/v0.1.6) ships game runtime libraries for Windows and Linux. Running the converter on a Mac isn't the same as playing the result there. |
| [AnyTogether/AnyPS5-ARM](https://github.com/AnyTogether/AnyPS5-ARM) | A community fork that builds on the relinker, system libraries and graphics code, adding Mach-O support and macOS graphics adaptations. [v0.2.43-arm](https://github.com/AnyTogether/AnyPS5-ARM/releases/tag/v0.2.43-arm) includes a Mac package. The documented path runs the game's x86-64 code through Rosetta 2 and maps Vulkan to Metal through MoltenVK. The fork's name doesn't mean the game itself runs as native arm64 code. |

An Apple silicon Mac mini is worth trying on a title-by-title basis. The [fork's guide](https://github.com/AnyTogether/AnyPS5-ARM/blob/main/docs/user/GUIDE.md) reports around 60 fps in Dreaming Sarah and around 1 fps in gameplay in Stray on an M3 Pro MacBook Pro. The [public M4 Mac mini report](https://github.com/boykopovar/AnyPS5/issues/1) covers graphics tests, not a completed game. I didn't test your machine, so those frame rates don't transfer to it. The fork can pick up upstream fixes to saves or audio, while MoltenVK and Apple GPU issues still need Mac-specific work. **Upstream supplies the foundation; the community fork is the path to test for actual Mac gameplay.**

## What timeline would I plan around?

| Goal | My estimate | Evidence I'd look for |
| --- | --- | --- |
| More selected offline titles on documented PC setups | 6–18 months | Reproducible on stock releases with working input, audio and save/load, without ad hoc patches |
| Useful offline compatibility across multiple engines, including some complex games | 2–5 years, possibly longer | A fixed test set completes key campaigns on Windows and Linux with regression records across driver updates |
| The entire PS5 catalog, including online, accessory and platform features | No credible ETA | Local function coverage cannot restore external servers, account services, specialized peripherals or delisted content |

The first two ranges assume sustained maintenance, improving graphics and system behavior, and enough people to test both hosts. They aren't statistical forecasts, and “broader” does not mean half the catalog. I'd revise them when a fixed list shows more games finishing on both platforms and staying that way in the next release, not when a dashboard rises a few points.

AnyPS5 can let the host execute much of the game's x86-64 CPU code directly, without emulating an entire CPU. What remains is the behavior that code expects from system libraries, GPU rendering and timing. One shared fix can unblock several games; one unusual scene can hold up an individual title. For a game you actually want to play, its [bring-up thread](https://github.com/boykopovar/AnyPS5/discussions/categories/game-bring-up) and exact test setup are more useful than a date for “all PS5 support.”
