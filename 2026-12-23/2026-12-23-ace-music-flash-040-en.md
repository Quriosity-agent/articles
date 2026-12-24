---
source: https://x.com/theta_ecosystem/status/2135715589482004777
date: 2026-12-23
---

# ACE Music Flash 0.4.0: How to Revise a Cue Without Losing the First 42 Seconds

[中文](2026-12-23-ace-music-flash-040.md) · 2026-12-23 · [Original post](https://x.com/theta_ecosystem/status/2135715589482004777)

At 00:42 a door shuts and the trailer cuts to black. Every drum hit leading up to it already matches a cut. The director has one note: “The second half is too busy. Give the dialogue some room.”

Ten new songs would make more work. What I want is a button that keeps those first 42 seconds.

On December 23, musician @theta_ecosystem highlighted [ACE Music V1 Flash 0.4.0](https://github.com/ACE-Music/ACE-Music-V1-Flash/releases/tag/v0.4.0). The [manual for that release](https://github.com/ACE-Music/ACE-Music-V1-Flash/blob/v0.4.0/docs/APP.md) makes an important distinction. You can change the next song, the rest of this song, or one instrument at a particular moment. Each calls for a different tool.

## Spin changes the next song

![The Spin player with a listening history, current mix and a list of ingredients](imgs/ace-music-flash-040/spin-page.jpg)

While one track plays, Spin prepares its successor. Change the style, add an instrument or move the tempo control and the audio you hear stays intact. The app starts preparing a replacement for the next slot. Skip before it is ready and the current track keeps playing until the new one can take over.

That makes Spin a useful listening room, but a poor way to follow an actor's timing live. A producer can ask for the same direction with different instrumentation and keep auditioning ideas. Nobody gets to change the beat that just went by.

The listening history has a cost. The manual estimates 50 to 150 MB per song, so keeping 100 takes could occupy 5 to 15 GB. Set a retention policy before a long session.

## Diagnose the problem after 00:42

If the **structure** is wrong, open Regenerate from a point under Current song and set the cut to 42 seconds. The app retains the opening and writes another ending as a new library entry. You can switch between takes without losing the original. This existing editing feature is a better match for the trailer than the new Spin mode.

If the edit works but the **bass is too loud**, replacing the second half risks undoing the cut. Separate the stems in Studio, lower the bass and compare the mix with the original. For a dip under just one line of dialogue, take the stems into an editor or DAW and automate the volume over those few seconds.

![Studio shows stems on a common timeline and the bass part in a piano roll](imgs/ace-music-flash-040/studio-page.png)

If the issue is **a few notes**, Studio can transcribe an isolated part to MIDI for editing and export. When you switch to MIDI you hear an instrument performing that transcription. The player's touch, slides and room sound do not automatically come along. Solo the separated part first, then listen in context. Bleed from another instrument and a mistranscribed note need different fixes.

## Which parts stay local?

| Job | Path in 0.4.0 | Budget for |
|---|---|---|
| Songs and continuous listening | Local Flash model | Downloads, GPU memory and stored takes |
| Stems and transcription | Additional Studio models | Model storage, separation and review time |
| Audio visualization | 41 reactive themes with MP4 export | Rendering and encoding, no extra video model |
| Generated footage | Local FastWan 2.2 or LTX-2.3, or an external service with your key | GPU capacity or provider charges |

Those 41 themes are not 41 filmed scenes. A graphic that pulses with the bass can follow the beat automatically. A person entering a room, closing the door and looking back needs separate footage. Both export to MP4, but their production budgets have little in common.

The [tagged architecture notes](https://github.com/ACE-Music/ACE-Music-V1-Flash/tree/v0.4.0) reveal a coincidence. Flash's 2B language model reuses eight of its 24 layers twice by default, for 32 layer visits per token. [GLM-5.4, released the same day](2026-12-23-glm-5-4-loop-en.md), uses a similar idea. The 2B figure excludes the audio diffusion model and decoder. It says nothing about the memory required for local video generation.

**Could it replace a subscription?** Give an editor half an hour with a locked cut. Ask for a new ending that preserves the opening, a dialogue-friendly mix and a recall of the original. Check for a missed beat at 00:42, bleed in the mix and a project that reopens reliably. This is an acceptance test based on the documentation, not a listening test I ran. Delivering those three versions predictably would earn the app a place in production.
