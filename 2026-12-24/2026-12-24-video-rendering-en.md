---
date: 2026-12-24
source: https://github.com/dmtrKovalenko/fframes/tree/5a062f9a5ff783ef30f8a47344eb3b45b4df9754
---

# Where Video Rendering Loses Time: A 30× Benchmark and a 97 ms 4K Join

[中文](2026-12-24-video-rendering.md) · 2026-12-24 · [Reproduction script](sources/video-rendering/compare.mjs) · [Raw timings](sources/video-rendering/results.json)

A director sends three notes on a one-minute film:

1. Join the two halves of the interview.
2. Put a station logo in the top right and leave it there throughout.
3. Fix a typo in the subtitle at 00:42.

The first edit changes the entire timeline but may require drawing no frames at all. The second adds one small image but may require encoding every frame again. The third changes one character. The work it triggers depends on what the editor kept from the previous export.

In [my earlier look at the fframes benchmark](../2026-12-23/2026-12-23-fframes-render-en.md), I recalculated the author's numbers. Updating 99,000 circles and 1,000 digits per frame, its GPU path beat two Remotion export pipelines by roughly 29 to 32 times. For the first edit above, I have a more basic question: **why start a graphics engine at all?**

## A test with nothing to draw

I used FFmpeg 8.1 on an M4 Pro to generate two five-second H.264 test clips. The second was flipped horizontally to make the join obvious. Both were silent, 30 fps and encoded with identical settings. I used one concatenation list to make a ten-second MP4, changing only the output path through the encoder.

| Output method | Median at 720p | Median at 4K | Last 4K file |
|---|---:|---:|---:|
| Video stream copy | 34.6 ms | **97.0 ms** | 41.27 MB |
| libx264, veryfast, CRF 18 | 257.4 ms | 1,687.9 ms | 36.77 MB |
| VideoToolbox, software fallback off, 6 Mbps target | 800.1 ms | 5,055.2 ms | 7.60 MB |

Each path got a warm-up followed by three timed runs with a rotating starting order. The clock covered FFmpeg startup through process exit, including file I/O and muxing. It excluded source generation and verification. Every final output decoded to 300 frames. At both resolutions **all 300 decoded frame hashes in the stream copy matched the two inputs in sequence**. That check says nothing about audio, timestamp correctness or byte-for-byte identity of the containers.

It would be tempting to declare software encoding three times faster than hardware. One encoder targeted quality, the other bitrate. Their 4K files differed nearly fivefold in size, and startup counts on a short job. This was neither a matched-quality encoder contest nor a local run of fframes. What we can say is that **both encoders did work the join did not require**.

[FFmpeg stream copy](https://ffmpeg.org/ffmpeg.html#Streamcopy) hands compressed packets to the muxer. Its [concat demuxer](https://ffmpeg.org/ffmpeg-formats.html#concat-1) expects compatible streams, codecs and time bases. Two MP4 extensions tell you very little. For real interviews, check the audio tracks, timestamps at the join and lip sync. An arbitrary cut may not land where decoding can start independently.

## What can you draw just once?

The station logo itself. Burn it into the picture and the background changes beneath its translucent edges on every frame. Caching the logo saves text layout, outline drawing, shadows and rasterization. A conventional full-frame export still composites and encodes 1,800 frames.

The [fframes Skia renderer](https://github.com/dmtrKovalenko/fframes/blob/5a062f9a5ff783ef30f8a47344eb3b45b4df9754/fframes-skia-renderer/src/render/mod.rs#L368) offers two useful examples. It can record drawing commands for a stable group and replay them on later frames. For eligible filtered groups it can retain the rendered image itself. The first approach still draws the group. The second spends texture memory to avoid repeating an expensive filter.

Slide the logo across the screen and the same transparent image can move with it. Change its typeface and the text needs laying out again. Replace the shadow with a blur of the footage behind the logo and the original cache boundary no longer works. **Reuse depends on what the renderer had to read to make those pixels.**

## What is the GPU waiting for?

An 8-bit RGBA frame at 3840 × 2160 occupies about 33.2 MB. At 30 fps a single pass touches about 995 MB per second. Tightly packed 8-bit I420 brings that to about 373 MB per second. These are payload estimates, not measured bus traffic. Even on a unified-memory machine it takes time to wait for the GPU, convert formats and copy bytes into another buffer.

On a supported path, [fframes on macOS](https://github.com/dmtrKovalenko/fframes/blob/5a062f9a5ff783ef30f8a47344eb3b45b4df9754/fframes-skia-renderer/src/frame_export/videotoolbox.rs#L324) lets Skia draw through Metal into a pixel buffer that VideoToolbox can accept. That avoids an application-level readback and handoff. Drawing must still finish before the encoder reads the buffer, and the color matrix must be correct. Switching an FFmpeg encoder name to a hardware option does not create this path.

Several tools often compared as rivals actually have different jobs:

| Tool | Role |
|---|---|
| Rust | Express scenes, schedule work and manage buffer lifetimes |
| Skia and Metal | Skia supplies drawing operations; Metal can execute them on Apple GPUs |
| FFmpeg | Read and write containers, copy packets, decode, filter or encode as needed |
| VideoToolbox | Access platform media codecs on Apple devices |
| [WebCodecs](https://developer.mozilla.org/en-US/docs/Web/API/WebCodecs_API) | Submit frames and receive encoded chunks in a browser; MP4 still needs a muxer |

## More threads, same bottleneck

Imagine scene preparation takes 4 ms, drawing 9 ms and encoding 6 ms. Serial execution costs 19 ms per frame. With independent stages the first frame still takes about 19 ms, but a full pipeline could ideally deliver a frame every 9 ms. Cut encoding from 6 ms to 2 ms and drawing still sets the pace. These are illustrative numbers, not measurements from the experiment.

The [fframes scheduler](https://github.com/dmtrKovalenko/fframes/blob/5a062f9a5ff783ef30f8a47344eb3b45b4df9754/fframes-skia-renderer/src/skia_pipeline.rs#L111) puts bounded queues between stages. If the encoder falls behind, producers pause instead of stockpiling hundreds of 4K frames. With source footage it also tries to keep consecutive frames together. A worker stealing one frame in the middle of a shot might have to decode from an earlier keyframe just to get there.

## What an AI editor should deliver with a typo fix

Suppose the subtitle runs from 00:42 up to, but not including, 00:44 at 30 fps. Record the edit as one text change on the subtitle layer, frames 1260 through 1319. Here is the execution plan I would want, not a feature list for any existing product.

```mermaid
flowchart TD
    A["Edit request"] --> B{"Do the output pixels change?"}
    B -->|"No"| C{"Compatible streams and cuts?"}
    C -->|"Yes"| D["Copy packets and remux"]
    C -->|"No"| E["Convert incompatible parts or transcode as needed"]
    B -->|"Yes"| F["Trace affected layers and time ranges"]
    F --> G["Reuse unchanged layers and redraw affected regions"]
    G --> H{"Compatible independent segments available?"}
    H -->|"Yes"| I["Re-encode affected segments and reuse the rest"]
    H -->|"No"| J["Reuse drawing work and encode in full if needed"]
```

For preview, start with the affected area of those 60 frames. A wider replacement character means clearing the old bounds and checking line breaks. Entrance animation or a trailing effect may extend the time range. For delivery, an existing interframe-compressed stream may depend on frames outside that interval. Sixty changed pictures do not guarantee a sixty-frame encode. Reference frames, segment boundaries and output settings decide.

I would ask the editor to attach a short record to every export: **which frames changed, which layers were reused, which segments were encoded again, and why**. When one typo triggers a full rebuild, the team can then tell a codec constraint from an invalidated cache or an assistant rewriting the timeline.

To reproduce the experiment, use Node.js and FFmpeg with libx264. In the [script directory](sources/video-rendering/), run `node compare.mjs 1280x720` and `node compare.mjs 3840x2160`. The script uses synthetic test patterns only and adds the hardware case on Macs whose FFmpeg build lists the VideoToolbox encoder.
