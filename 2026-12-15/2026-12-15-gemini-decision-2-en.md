# Gemini Decision 2: Why Make 2,330 Decisions to Count 10 Red Cars?

[中文](2026-12-15-gemini-decision-2.md) · [Google DeepMind announcement](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-decision-2/) · [Decisions API documentation](https://docs.cloud.google.com/gemini/platform/models/capabilities/decisions) · December 15, 2026

Freeze Google's highway demo at 9.7 seconds. Two counters in the lower left read 10 and 2,330. One counts red cars that crossed a line. The other counts decisions. The gap between them is where much of the engineering lives: **a car can appear in dozens of frames and still cross the line only once.**

![The counting line and two counters in Google's highway demo](imgs/gemini-decision-2/cars.jpg)

*Frame from Google's [highway demo](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_videos/highway_red_car_fullframe_1080p30_endcard.mp4). Watch the lane signals at lower right alongside the total.*

## From observations to events

Google describes ten parallel binary checks. At ten decisions per group, 2,330 decisions make 233 groups in 9.7 seconds, about 24 groups per second. That fits the 24 FPS label. It tells us about throughput. It doesn't establish one network request per frame, and dividing elapsed time by 2,330 won't give us request latency.

Here's one way to build such a counter. Ask whether a red car overlaps the line in each lane. If the answer stays positive for five frames, increment the count on entry and wait until the line clears before counting again. Two red cars driving bumper to bumper might never leave a gap. Now the application needs some way to tell them apart. This is a proposed implementation; Google hasn't published the full tracking and deduplication logic.

**The model scores what it sees. The application remembers what happened last.** Google Cloud describes the API as stateless. For a continuity check, either submit the relevant shots together or carry forward observations from the previous shot.

## Three questions about the same footage

The model, `gemini-decision-2`, runs on the `decisions` endpoint. It scores options in a single pass over the input without writing a response token by token. Google Cloud's preview documentation allows 1 to 1,000 questions per shared input. Imagine reviewing a car chase:

| Type | Question | What to read |
|---|---|---|
| `noul` | Is a red car visible? | The probability of yes. A value of 0.03 means confidence is 0.97, in **no**. |
| `choice` | Is the camera inside the car, outside it, or is the view inconclusive? | The winning label and the distribution. Leave room for an obstructed view. |
| `score` | Does the car look stationary, slow or fast? | The expected value of zero-based levels and the probability of each level. |

Consider two distributions: `[0, 1, 0]` and `[0.5, 0, 0.5]`. Both score 1. The first votes decisively for slow. The second gives slow no weight at all. Saving just the mean hides precisely the shot an editor might want to revisit.

![Google's table of decision and multimodal benchmarks](imgs/gemini-decision-2/table.webp)

*Source: Google. The Decision Index went from 66 to 79. Video-MME without subtitles went from 79.7% to 84.0%. The former is an index score; the latter measures accuracy on a specific video test.*

## The saving comes from reading the clip once

Suppose a clip costs 10,000 input tokens and each of 20 questions costs 50. Separate requests consume 201,000 tokens; one batch consumes 11,000. At the announced $0.10 per million input tokens, that's **$0.0201 versus $0.0011**. This illustration ignores overhead, caching and retries. It isn't the bill for the highway demo. Questions and rubrics still count as input even with no output charge.

Google reports 120 to 170 milliseconds of end-to-end API latency. That is no guarantee for a particular long video. Measure upload time, queuing and slow requests too. Parallel work can lift throughput without bringing the result for a particular frame back any sooner.

I'd pilot this on a rough cut with human annotations, deliberately including glare, occlusion and tailgating. Compare flagged time ranges against the log. Count missed cars, duplicate crossings and minutes of footage the editor still has to watch. **If the deliverable is an event list, grade events.** Even perfect recognition of the same license plate five times leaves the application with a counting problem.
