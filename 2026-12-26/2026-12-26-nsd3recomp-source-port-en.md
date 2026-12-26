---
date: 2026-12-26
type: article
---

# Inside NSD3Recomp: 34,812 Matching Functions, but Where Is the Game?

[中文](2026-12-26-nsd3recomp-source-port.md) · December 26, 2026 · [Project](https://github.com/loremipsum1077/NSD3Recomp) · [Version examined: v0.4.80](https://github.com/loremipsum1077/NSD3Recomp/tree/v0.4.80)

Imagine casting a lightning spell in *Diablo III* on a Mac mini. A monster loses health. The controller vibrates. No lightning appears. Has the port succeeded?

This is a hypothetical scene, not a bug I encountered. But the [Metal renderer](https://github.com/loremipsum1077/NSD3Recomp/blob/v0.4.80/src/gfx/metal/nvn_metal.mm#L15-L19) contains a real provision for something like it. When a shader has no translation, the renderer skips the draw, increments a counter and carries on. The calculation that decides how much damage the monster takes can be exactly right while the program that paints the bolt on screen is missing.

Three questions often get folded into a single percentage here. **How much game logic has been recovered? How much of the new platform works? And what does a player actually get to download?**

## Three downloads, three different inventories

I checked out the default `dev` branch of NSD3Recomp. Commit `2786a530` also carried the release tag `v0.4.80`. Of 824 tracked files, 310 were under `src/`, 205 under `tools/` and 154 under `patches/`. Look through the checkout and you’ll find windows, saves, audio, graphics, networking and plenty of patches. You won’t find the complete original combat system there.

| Download | What it supplies | What’s still missing |
|---|---|---|
| [NSD3Recomp source](https://github.com/loremipsum1077/NSD3Recomp/tree/v0.4.80) | Platform services, graphics and audio implementations, patches and build tools | The companion decompilation, build inputs and game assets |
| [NSDiablo3Decomp source](https://github.com/loremipsum1077/NSDiablo3Decomp/tree/624c42dd014cb44936dc5c04e66f253b1cbf7524) | C/C++ recovered from the Switch edition, a function inventory and comparison tools | The desktop platform layer and data and assets from your own copy |
| [Mac ARM64 release](https://github.com/loremipsum1077/NSD3Recomp/releases/tag/v0.4.80) | The packaging script stages both source trees, supporting tools and launch scripts | A supported copy of the game and a local build environment. There is no prebuilt game inside. |

Two pieces of code explain the difference. [CMake](https://github.com/loremipsum1077/NSD3Recomp/blob/v0.4.80/CMakeLists.txt#L123-L139) looks for the 2.7.7 function inventory in a separate project and stops if it’s absent. The [Mac packager](https://github.com/loremipsum1077/NSD3Recomp/blob/v0.4.80/tools/release/make_release_macos.py#L298-L307) archives the two repositories into `src/recomp` and `src/decomp` and records both revisions. That’s why cloning one repository leaves a developer short while a player using the release needn’t assemble the two source trees by hand.

There’s another guard in [the host entry point](https://github.com/loremipsum1077/NSD3Recomp/blob/v0.4.80/src/host/main.cpp#L344-L395). A missing or empty runtime asset directory causes an early return. Even with data present, a check build can print the path and exit successfully. Only the branch compiled with the game calls `nninitStartup()` and `nnMain()`. A terminal showing exit code zero doesn’t even establish that the title screen appeared.

## What matched 34,812 times?

The figure comes from [NSDiablo3Decomp’s inventory and acceptance rules](https://github.com/loremipsum1077/NSDiablo3Decomp/tree/624c42dd014cb44936dc5c04e66f253b1cbf7524#project-status). The team had an unusual advantage. Debug information shipped with the early 2.6.2 Switch cartridge preserved types, symbols and clues about which code belonged together. The 2.7.7 update shipped without that file, but the earlier version gave the team a map of the newer code.

The project reports that **all 34,812 functions counted for 2.7.7 meet its matching rules**, covering 11,994,984 bytes of original code. The denominator excludes 2,193 FMOD and SDK runtime functions. A function can also qualify when every instruction matches and only an unresolved reference remains.

That’s a substantial result at the level of individual functions. It doesn’t establish that the entire executable is byte-identical. Nor does it recover the developers’ comments, revision history, level assets or platform services. I checked the project’s definition of a match, not the original program against all 34,812 entries independently.

## Native on the Mac, translated on the GPU

The [architecture notes](https://github.com/loremipsum1077/NSD3Recomp/blob/v0.4.80/docs/ARCHITECTURE.md) draw the boundary between the game and the console interfaces it calls. A general-purpose emulator aims to support many programs for a particular machine. This port can target a single title, compile recovered C/C++ with the host compiler and implement the services that title needs.

Consider the lightning spell again.

- **Rules.** The recompiled game decides whether the spell hits and how much damage it does. The Mac CPU runs code compiled for the host.
- **Picture.** The Switch assets contain GPU machine code. An Apple GPU can’t consume those programs as supplied. The port translates and caches shaders. Metal can then build pipelines, bind textures and [submit draws](https://github.com/loremipsum1077/NSD3Recomp/blob/v0.4.80/src/gfx/metal/nvn_metal.mm#L3198-L3241). The [startup survey](https://github.com/loremipsum1077/NSD3Recomp/blob/v0.4.80/docs/SHADERS.md) counted 1,312 distinct programs just through the opening videos. New areas introduce more.
- **Sound.** The [audio layer](https://github.com/loremipsum1077/NSD3Recomp/blob/v0.4.80/src/audio/fmod_host.cpp#L1-L21) implements a software mixer for the 74 low-level FMOD calls the game uses. It has to account for the direction and distance of an explosion and how the room changes the reverberation.

That division of labor is the engineering achievement I find most interesting. A large body of rules stays above a familiar interface. Much of the new work happens below it. A different title can bring a different set of GPU instructions, file formats and system calls. This is a long way from a universal console-to-Mac converter.

## How can Switch logic use PS4 art?

The [v0.4.80 release notes](https://github.com/loremipsum1077/NSD3Recomp/releases/tag/v0.4.80) offer a particularly good illustration. Owners of both editions can keep a game set up from their Switch copy and add larger textures, 1080p cinematics with 5.1 sound and fonts from their PS4 copy. The existing game doesn’t need recompiling. The pack can come back out.

That differs from the PS4-only route, which arranges PS4 files into a layout the recovered game expects. Neither route asks a Mac to execute the PS4 CPU program directly. The rules that determine a piece of armor’s stats and the detail visible on its surface can travel separately. The removable art pack makes that distinction tangible.

## How far can you play?

| Evidence | What it supports |
|---|---|
| [Tests for this release](https://github.com/loremipsum1077/NSD3Recomp/releases/tag/v0.4.80) | The author built from source on Windows, loaded a hero and fought in Act V with both PS4 and Switch data. Fresh setup from the release download, macOS and the co-op modes were outside this test pass. |
| [Project-wide status](https://github.com/loremipsum1077/NSD3Recomp/blob/v0.4.80/README.md#status) | The team reports Adventure Mode, rifts, saves and sound working. It explicitly stops short of verifying every act ending, boss, Greater Rift and piece of DLC. |
| [Mac rendering targets](https://github.com/loremipsum1077/NSD3Recomp/blob/v0.4.80/CMakeLists.txt#L152-L178) and release assets | Apple silicon has a native target. Metal is the default, with an optional MoltenVK path for testing. The Mac download alone says nothing about this build on a particular machine. |

One crash fix in this release illustrates how far those distinctions extend. An effect with an invalid position could crash a ground lookup. The new code discards the effect and logs it. The author still doesn’t know where the bad coordinates came from. The player can keep fighting while the root cause remains open.

For a Mac mini, the [installation requirements](https://github.com/loremipsum1077/NSD3Recomp/blob/v0.4.80/docs/INSTALL.md) include Apple silicon, macOS 14 or later, Apple’s Command Line Tools and a supported Switch or PS4 copy of your own. A PC account alone doesn’t supply those inputs. This review covered public source and release records. I didn’t load game data, compile a playable build or measure frame rates.

**The linked repository alone is incomplete as a playable package. The port itself has credible evidence of progress well beyond a technical demo.** The next result I’d like to see is one Mac character crossing zones, finishing a boss fight, saving, quitting and returning intact after a version update. That record would tell me more than another decimal place on a progress bar.
