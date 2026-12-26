---
source: https://x.com/rachelrifx/status/2136386470373921160
repo: https://github.com/openai/openai-live-esp32
revision: 896ef5d21182e5b22920ac910c87a799fdb1c92f
date: 2026-12-25
---

# Can a 30-Yuan ESP32 Power a Voice Companion? Check What It Sends on Standby

[中文](2026-12-25-openai-live-esp32.md) · December 25, 2026 · [Rachel’s post](https://x.com/rachelrifx/status/2136386470373921160) · [Project repository](https://github.com/openai/openai-live-esp32/blob/896ef5d21182e5b22920ac910c87a799fdb1c92f/README.md)

Your new desk companion has just told you whether to expect rain tomorrow. Half a minute later it goes quiet. A colleague walks over to discuss something private. **Is the board still sending audio over the network?**

In the standard Waveshare example, with the session connected and the mic unmuted, **yes**. Inference has gone on standby. The microphone stream is still open. That distinction deserves attention before anyone puts a talking toy on a shared desk.

![Rachel’s screenshot of the project README and its experimental status notice](imgs/openai-live-esp32/post.png)

*Source: [Rachel’s post](https://x.com/rachelrifx/status/2136386470373921160). The repository is under OpenAI’s GitHub organization. The first paragraph also identifies it as an experimental proof of concept with no official support or stability guarantee.*

## What does 30 yuan buy?

The board price in the post isn’t a bill of materials for a finished device. The repository supplies reusable networking and audio code, plus applications wired to particular devices. Buying the same chip doesn’t make those applications portable without further work.

The [hardware validation log](https://github.com/openai/openai-live-esp32/blob/896ef5d21182e5b22920ac910c87a799fdb1c92f/docs/waveshare-validation.md) names the Waveshare ESP32-S3-Touch-AMOLED-1.8 V2, with 16 MB of flash, 8 MB of external RAM, a microphone and a speaker. The round 1.75-inch Waveshare example has microphones but needs an external speaker. The screenless Sonatino example uses a headset with a mic.

For an ESP32-S3 already in a drawer, I’d check the board revision, memory, audio devices and drivers. A display is optional. A bare board and a USB cable may still leave you with no way to hear the answer.

## Where does the weather question go?

The [Waveshare application](https://github.com/openai/openai-live-esp32/blob/896ef5d21182e5b22920ac910c87a799fdb1c92f/examples/waveshare/LiveVoice.cpp#L263-L282) gives the SDK callbacks to read the microphone and write to the speaker. It also enables web search for delegated tasks. Follow a single question through the system:

1. **The board captures audio.** The callbacks exchange 24 kHz, 16-bit mono PCM. At two bytes per sample, one direction carries 48,000 bytes per second. That’s the local uncompressed rate, not the Wi-Fi traffic.
2. **The adapter sends it.** Opus compresses the audio for WebRTC. A separate data channel carries session events, including transcripts. The project targets the Live API, whose signaling and event contract differ from the similarly named Realtime API.
3. **The cloud handles conversation.** The voice model can delegate a request for fresh information to a backend model. Search is available in this example. It needn’t run on every turn.
4. **The board plays the answer.** Incoming audio has to arrive, be decoded and wait its turn at the speaker. The model starting to speak and the listener hearing it are distinct events.

<img src="imgs/openai-live-esp32/conversation.png" width="260" alt="Example transcript interface"> <img src="imgs/openai-live-esp32/usage.png" width="260" alt="Usage example showing 75 voice seconds and zero backend tokens">

*Two separate UI examples from the repository. The model names on the usage screen illustrate the display, not necessarily the current defaults.*

**Seventy-five voice seconds and zero backend tokens** can both be correct. The [repository](https://github.com/openai/openai-live-esp32/blob/896ef5d21182e5b22920ac910c87a799fdb1c92f/README.md) records voice use in seconds. Backend tokens come from delegated tasks. A zero in that field doesn’t establish that the call was free or that inference ran on the chip. If the connection breaks, the last snapshot may also miss usage still in flight.

## How responsive is it?

The easiest mistake in reading the team’s [October 7 device log](https://github.com/openai/openai-live-esp32/blob/896ef5d21182e5b22920ac910c87a799fdb1c92f/docs/waveshare-validation.md#L48-L106) is to treat every timing as the delay from a person finishing a sentence to the assistant answering.

| Measurement | What the clock actually measured |
| --- | --- |
| 3.736 seconds | Initial startup to session start in this run |
| 4.175 seconds | Same startup to first playback, a difference of 439 ms |
| 2.448 to 2.539 seconds | Time to session start on four subsequent connections after graceful stops |
| 827 ms | One observed gap between incoming audio packets during the first call |

A 439 ms reply sounds quick. Neither timestamp records the end of a person’s speech. In that run, the team reported no observed speech transcript and no human listening assessment. The 827 ms gap isn’t an average, and the device counters can’t locate the delay at the server. A separate demo video can show what the interaction looks like, but it can’t supply the missing timestamps.

I’d measure three things in the same room: button press to first sound, end of speech to reply during an active call, and time to silence when someone interrupts the assistant. Run the last test on speakerphone. The example lacks acoustic echo cancellation, so the microphone has to contend with the device’s own speaker.

## What should the device say when it goes quiet?

The sample sets a 30-second timeout without transcript activity and lets speech wake inference. The [standby notes](https://github.com/openai/openai-live-esp32/blob/896ef5d21182e5b22920ac910c87a799fdb1c92f/README.md) say that microphone audio keeps streaming. That describes transmission. It says nothing by itself about how long audio is retained.

I’d display three distinct states: streaming, muted and disconnected. Unplug the router and check whether the device mistakes a lost connection for a model still thinking. Add a physical switch that cuts microphone capture so the person standing beside the desk doesn’t need to understand WebRTC to know when it’s safe to talk.

One more issue before giving the device away: [the example stores the project key and Wi-Fi profiles in flash](https://github.com/openai/openai-live-esp32/blob/896ef5d21182e5b22920ac910c87a799fdb1c92f/SECURITY.md). A working prototype doesn’t make the same firmware image suitable for a hundred customers.

The SDK saves a builder much of the work of connecting a microphone, a network session and a speaker for the first time. Before putting one on somebody else’s desk, I’d want a good answer to what happens thirty seconds after it stops talking.
