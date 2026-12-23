---
source: https://github.com/facebookresearch/DeFormer
revision: 479901744958475bca09d0c1e52ae088752fb056
date: 2026-12-23
---

# Inside DeFormer: Why a Vocals-Only Export Still Computes 12 Stems

[中文](2026-12-23-deformer-inference.md) · December 23, 2026 · [facebookresearch/DeFormer](https://github.com/facebookresearch/DeFormer) · [4799017](https://github.com/facebookresearch/DeFormer/tree/479901744958475bca09d0c1e52ae088752fb056)

Suppose you need the vocals from an hour-long music program. Add `--stems vocals` to the command and the output directory shrinks from twelve files to one. Can you now run the job on a machine with much less RAM?

**Don’t count on it with this release.** DeFormer computes and assembles all twelve stems for the entire recording before it picks out the vocals. Skipping eleven files saves disk space, but by then the program has already made some of its largest memory allocations.

[Our earlier article](../2026-12-21/2026-12-21-deformer-music-stems-en.md) looked at the quality of the guitar, piano and vocal estimates. This time we traced the path from the command line to the WAV writer and ran a small experiment to see how much work the network actually does.

## Nine seconds, two exports

We synthesized a nine-second stereo signal at 48 kHz, with a 220 Hz tone on the left and a 330 Hz tone on the right. We ran the official command-line entry point twice on CPU with the same weights, requesting all stems and then just vocals. A hook recorded the shape of each network output. We then read both vocal WAVs back and compared them sample by sample.

| Observation | Default export | With `--stems vocals` |
|---|---:|---:|
| Network forward calls | 4 | 4 |
| Stems returned per call | 12 | 12 |
| Samples per channel per stem per call | 176,400 | 176,400 |
| WAV files on disk | 12 | 1 |
| Samples per channel in the vocal file | 432,000 | 432,000 |

Both copies of `vocals.wav` were stereo at 48 kHz. The maximum absolute difference between corresponding samples was **zero**.

We used a **small, randomly initialized DeFormer** with the original four-second window, twelve outputs and full audio I/O path. It can tell us when selection happens. It cannot produce a meaningful vocal performance. We didn’t download trained checkpoints or use this test to estimate the speed, sound quality or peak memory of S or M.

## Why three windows cover the same second

The [model configuration](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/configs/model/deformer_m.yaml) calls for 44.1 kHz stereo with 176,400 samples per channel, exactly four seconds. The input is first resampled from 48 kHz to 44.1 kHz. At the default 50% overlap, the first three windows start at 0, 2 and 4 seconds.

Starting the fourth at 6 seconds would take it to 10, beyond the end of the file. The [window scheduler](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/deformer/inference.py#L90-L121) moves it back to 5 seconds so it ends exactly at 9. Between seconds 5 and 6, windows B, C and D all estimate the same audio.

![Four windows cover nine seconds. Three overlap between seconds five and six. The lower chart shows their normalized shares.](imgs/deformer-inference/window-weights.png)

*The upper chart uses start times returned by the official scheduler. The lower chart plots the weighting formula from the source. Color represents each window’s share, not loudness.*

Consider a guitar note that trails off near the end of B but closer to the middle of C. A hard cut would switch estimates abruptly. Adding them outright would give the overlapping section extra gain. DeFormer uses a Hann window to give the middle more influence, with a floor of 0.01 at the edges. It then divides each weighted sum by **the total weight actually contributed at that sample**.

Even the beginning and end, where only one window contributes, escape an unintended fade. This normalization protects against gain changes introduced by stitching. It can’t guarantee that the network hears the guitar tail the same way in every window.

## Where selection happens

Three functions settle the question:

1. [The network’s forward method](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/deformer/model/deformer.py#L161-L185) encodes the mix once, splits it into twelve latent streams and folds them into the batch dimension for a shared decoder. **One forward pass yields twelve stems. It doesn’t run the network twelve times.**
2. [separate_tensor](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/deformer/inference.py#L100-L121) allocates a song-length array on the CPU for all twelve stems. Each batch comes back to the CPU, gets added at the appropriate offsets, and contributes to the final normalized result.
3. [separate](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/deformer/inference.py#L123-L149) consults the requested names only after it receives that complete result. For a vocals-only export, it converts just the vocals back to 48 kHz, trims them to the input length and passes them to the [command-line writer](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/deformer/cli.py#L22-L46).

Selecting one stem therefore saves the return resampling and file writes for the other eleven. A 44.1 kHz input has no return resampling to save. Reducing network computation would require an earlier change.

## How big is one array for an hour of music?

Under the default float32 settings, the accumulation buffer alone needs:

`12 stems × 2 channels × 44,100 samples/s × 3,600 s × 4 bytes = 15,240,960,000 bytes`

That’s **14.19 GiB**. For a three-minute song the same array takes about 0.71 GiB. These are calculated sizes of one CPU array, not readings of GPU memory or peak process usage. The normalization expression also produces a result of the same size, on top of the input, model weights and temporary tensors.

That’s why reducing `--batch-size` to 1 may still leave a long recording in trouble. The setting controls how many windows enter the network together, and 1 is already the default. It has no effect on the length of the accumulation buffer.

My first change would be to **select stems after each forward pass but before accumulating the song**. The network would still predict twelve stems, but only the vocal track would need a full-length buffer. That one array could shrink from 14.19 GiB to about 1.18 GiB. A further optimization would write out samples as soon as no later window could touch them. Because the last window can shift backward, the safe boundary is the next actual start time, not a fixed two-second advance. Neither change is implemented in this revision.

## Reproduce the check

Place [probe.py](sources/deformer-inference/probe.py) in the root of a fresh DeFormer clone. From that directory, in an isolated Python 3.12 environment, run:

```bash
git checkout 479901744958475bca09d0c1e52ae088752fb056
python -m pip install -e . pytest matplotlib
python -m pytest -q tests/test_inference.py
python probe.py --plot window-weights.png
```

All six [upstream inference tests](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/tests/test_inference.py) passed locally. Five cases use a stand-in that copies the input to check overlap-add. One checks a checkpoint export and reload. Our probe adds a real network forward pass, CLI stem selection, sample-rate conversion in both directions and a comparison of files read back from disk.

To separate actual music, follow the [model card](https://huggingface.co/facebook/DeFormer) to obtain trained weights. With `deformer_m.pt` in the working directory:

```bash
deformer-separate --ckpt deformer_m.pt cue.wav --stems vocals -o separated
```

The result goes to `separated/cue/vocals.wav`. Use separate output directories for identically named inputs from different folders, since the CLI builds its output path from the file stem. Both code and weights specify [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/); check permission separately for commercial use.

For a song, use the flag to keep your export tidy. For a concert, size the full-length buffers before you start. The command looks almost identical, but the limiting resource changes.
