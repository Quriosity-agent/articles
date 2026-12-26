---
source: https://x.com/octopusaia/status/2136402072514027602
date: 2026-12-25
---

# Before You Give Muse Six Music Tools, Check the File

[中文](2026-12-25-muse-audio-tools.md) · December 25, 2026 · [Original post](https://x.com/octopusaia/status/2136402072514027602)

“The music covers the line at 42 seconds. Can you dip the guitar and leave the rest alone?” My first request would be for the session file. With an isolated guitar track, a short automation curve might do it. With only a stereo master, installing six tools won’t guarantee access to that guitar.

![The six-tool shortlist from the post](imgs/muse-audio-tools/muse.jpg)

*Cover frame from the original post. This is a review of the six repositories, not a compatibility test on a particular Muse client.*

## Four interfaces and two audio processors

MCP is a protocol for an assistant to discover and call tools. It can deliver an edit to a workstation. It can’t conjure a missing track. Four projects on the list expose MCP interfaces. The other two are audio processing packages.

| Project | Good assignment | What else it needs |
| --- | --- | --- |
| [Producer Pal](https://github.com/adamjmurray/producer-pal) | Edit clips, tracks and arrangements in Ableton Live | Live 12.3 or later with Max for Live. |
| [Music21 MCP](https://github.com/SimonsonM/music21-mcp) | Analyze key, harmony and voice leading in symbolic scores such as MIDI and MusicXML | Transcription from audio is an optional extension. |
| [Basic Pitch](https://github.com/spotify/basic-pitch) | Estimate note events and pitch bends from recordings and export MIDI | It supports polyphony but works best on one instrument at a time. |
| [Demucs](https://github.com/facebookresearch/demucs) | Estimate stems from a finished recording | The common four sources are vocals, drums, bass and other. The original repository was archived in January 2025. |
| [REAPER MCP](https://github.com/TwelveTake-Studios/reaper-mcp) | Adjust levels, effects and automation by section in an existing session | Requires REAPER and a bridge running inside it. |
| [Audacity MCP Max](https://github.com/robworks-code/audacity-mcp-max) | Clean up a recording, edit a selection and export | Requires Audacity and its scripting pipe. |

## Three starting points

**A recording of your own humming.** Use Basic Pitch to draft editable notes. Listen for sustained notes chopped into fragments and slides mistaken for new notes before asking for a key analysis. The optional transcription feature in Music21 MCP already uses Basic Pitch. If you take that route, you don’t need a second transcription endpoint for the same job. Keep the recording: MIDI won’t preserve the sound of that breath.

**A finished mix you have permission to edit.** If the goal is to keep the vocal and turn down the accompaniment, audition Demucs. But if the piano and guitar both land in “other,” moving that fader changes both. Sum the estimates and compare them with the source. Check attacks, tails and leakage before proceeding. Ask for the original tracks first.

**A multitrack session.** Stay in the host that owns the project. Use Producer Pal for Live or the REAPER bridge for REAPER. One noisy voice recording may only need Audacity. A second AI integration is a poor reason to migrate an entire session.

![Section markers and rhythm guitar automation in REAPER](imgs/muse-audio-tools/reaper.png)

*Source: [REAPER MCP](https://github.com/TwelveTake-Studios/reaper-mcp). Its example takes rhythm guitars down 3 dB in verses and up 2 dB in choruses. The track, timing and size of each change are inspectable.*

## A four-second acceptance test

In a copy of the project, mark the dialogue from 42 to 46 seconds. Start read-only: ask the assistant to identify the guitar tracks, existing volume automation and edits in that range. Once confirmed, try a 3 dB dip confined to those four seconds, with short ramps inside both boundaries. Require a single undo to restore the original. Three decibels is an audition choice, not a mixing standard.

Export both versions with two seconds of handles on each side. Listen for intelligibility on a phone speaker and for a jump as the guitar returns on headphones. Finally, mute the dialogue and check that the piano, ambience and other tracks haven’t ducked too.

The first thing I want from a session assistant is an accurate description of what it can edit. **“There’s no isolated guitar here” is a better answer than six tools confidently moving the wrong fader.**
