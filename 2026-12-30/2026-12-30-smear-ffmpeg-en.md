---
source: https://x.com/Lovislexus/status/2138341850373357757
original_post: https://x.com/alecharmon/status/2138082357391638889
project: https://github.com/alecharmon/smear
release: https://github.com/alecharmon/smear/releases/tag/v0.1.0
date: 2026-12-30
---

# Is smear 14.3× Faster Than FFmpeg? Two WebM-to-MP4 Commands, Two Different Answers

[中文](2026-12-30-smear-ffmpeg.md) · December 30, 2026 · [The post that prompted this test](https://x.com/Lovislexus/status/2138341850373357757) · [Alec Harmon’s launch demo](https://x.com/alecharmon/status/2138082357391638889) · [smear on GitHub](https://github.com/alecharmon/smear)

I asked smear to turn the same six-second WebM into an MP4 twice. One job took **5.450 milliseconds**. The other took **174.232 milliseconds**, and the log told me my existing copy of FFmpeg had done the work.

Both files played. Both ended in .mp4. Only the second would pass a delivery spec that required H.264 video and AAC audio.

That distinction matters when reading the headline figure of 14.3×. Written in Blood, smear accepts familiar FFmpeg arguments. It handles supported jobs itself and can hand the entire command back to FFmpeg for other combinations. **Timing a command named smear doesn't necessarily tell you how fast smear's own code runs.**

![Cover of Alec Harmon’s launch video](imgs/smear-ffmpeg/original.jpg)

*Image: Alec Harmon’s launch video. The tests below used a synthetic clip, not footage from the demo.*

## Two ways to make an MP4

The project's [fixture builder](https://github.com/alecharmon/smear/blob/v0.1.0/dropin/tools/format_matrix.py#L101-L113) creates a short WebM with VP9 video and Opus audio. In the [format matrix](https://github.com/alecharmon/smear/blob/v0.1.0/dropin/tools/format_matrix.py#L65-L77), two cells in the same row can produce an MP4. Here are the corresponding commands I ran on a Mac:

```bash
SMEAR_SAY=1 smear -y -i short.webm -c copy new.mp4
SMEAR_SAY=1 smear -y -i short.webm -c:v libx264 -crf 23 -preset fast -c:a aac -b:a 128k delivery.mp4
```

The first is a [stream copy](https://ffmpeg.org/ffmpeg.html#Streamcopy). The program takes compressed packets out of one container and writes them into another, organizing timing information and indexes along the way. It never needs to reconstruct each frame and decide which details to discard. The MP4 still contains VP9 and Opus. The second command explicitly asks for H.264 and AAC. That requires decoding and encoding.

Compare the Linux numbers in Harmon's demo with the project's [published recipes](https://github.com/alecharmon/smear/blob/v0.1.0/dropin/tools/everyday.txt#L49-L62). The same list covers several very different jobs.

| Task in the demo | Reported speedup | Corresponding operation in the repository |
|---|---:|---|
| WebM to MP4 | 14.3× | Copy both compressed streams |
| MOV to MKV | 13.4× | Change containers, preserve codecs |
| Trimming | 13× | [Seek and copy](https://github.com/alecharmon/smear/blob/v0.1.0/dropin/tools/everyday.txt#L10-L12), with cut points constrained by keyframes |
| MOV to ProRes | 9× | Encode video with a ProRes encoder |
| MP4 to HLS | 6.5× | Copy streams, write segments and a playlist |
| MP4 to VP9 | 6.4× | Encode video with a VP9 encoder |

I couldn't match each of the six reported ratios to a raw Linux timing log. What I could verify was how the repository constructs those jobs. Calling 14.3× an H.264 encoding speedup would be wrong. So would dismissing all six results as shortcuts that skip encoding. The ProRes and VP9 claims deserve separate checks of execution path, bitrate, image quality and file size.

## On this Mac, reusing a filename changed the program

I tested the [macOS arm64 build of smear v0.1.0](https://github.com/alecharmon/smear/releases/tag/v0.1.0) against FFmpeg 8.1 on an Apple M4 Pro. The source was a moving 640 × 360 test pattern at 30 fps with silent 48 kHz stereo audio. The longer file repeated the short one ten times without re-encoding. Each tool got one warm-up per case. I alternated their order and measured median wall time, including process launch.

| Job | Runs per tool | FFmpeg command | smear command | What ran |
|---|---:|---:|---:|---|
| Remux, 6 seconds | 11 | 24.172 ms | 5.450 ms | smear, 4.44× faster |
| Remux, about 60 seconds | 11 | 31.925 ms | 9.276 ms | smear, 3.44× faster |
| H.264 + AAC, 6 seconds | 7 | 183.440 ms | 174.232 ms | FFmpeg on both sides |

The last job's log said the audio also required FFmpeg. There was a roughly nine-millisecond difference between medians, but no comparison between two independent encoders. This result doesn't imply that every H.264 request falls back.

The first attempt at benchmarking stopped with an assertion error. During warm-up, the output file didn't exist and the log read `done by smear: remuxed`. The first timed iteration reused the filename. Now the log read `ffmpeg does it`. Even with `-y`, smear's [output checks](https://github.com/alecharmon/smear/blob/v0.1.0/dropin/place.blood#L49-L64) can hand an overwrite to FFmpeg. The diagnostic grouped owner, group and special attributes together. It didn't identify which check fired here.

I switched to fresh files for every timed run and repeated the overwrite separately, off the clock. The fallback happened again. **An editor that always writes to the same preview path could get a different engine for the first export than for every subsequent revision.**

## Is 18.722 milliseconds worth switching for?

A faster file with a missing audio track wouldn't count. I decoded the final output of every tool and case from start to finish in FFmpeg. Then I used ffprobe to hash the payload of each compressed packet, comparing the sequence within each track. Both short remuxes preserved all **180 video packets and 301 audio packets** in order. Both tracks in the longer remuxes matched too.

The two short MP4s were 731,078 and 730,037 bytes. Their containers can differ while carrying identical compressed content. This check doesn't certify subtitles, color metadata, sync across an entire timeline or playback on a customer's hardware.

The number I'd budget around is **24.172 − 5.450 = 18.722 milliseconds**. At that difference, a thousand similar short jobs run serially would save about 19 seconds. At hundreds of thousands of clips a day, an ingest service has a good reason to investigate. For a two-hour export that spends only 5% of its time remuxing, even a genuine 14.3× speedup in that step would save about 5 minutes and 35 seconds if everything else stayed constant. Compositing, grading and burning in subtitles still take time.

This is the same decision we faced when [joining two video clips](../2026-12-24/2026-12-24-video-rendering-en.md). I'd try smear on ingest and preview segmentation first, count how often it actually completes the work itself, then measure time saved across the queue. I'd keep the existing delivery pipeline for jobs where a client checks the codecs.

## Reproduce the test

[Benchmark script](sources/smear-ffmpeg/compare.mjs) · [Per-run timings, execution logs and output checks](sources/smear-ffmpeg/results.json)

With Node.js 22+, ffprobe and an FFmpeg build supporting the codecs above, run the script from an empty scratch directory:

```bash
SMEAR=/absolute/path/to/smear node compare.mjs
```

The script creates its own fixtures and keeps the inputs, outputs and `results.json` in a new `smear-test-*` directory. Read `route` and the separate `untimedOverwriteRoute` before looking at `median`. A different source file or filesystem might change which program you're timing.
