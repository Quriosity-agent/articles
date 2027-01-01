---
source: https://x.com/777iiikk/status/2138550260549194184
project: https://github.com/facebookresearch/DeFormer
revision: 479901744958475bca09d0c1e52ae088752fb056
checkpoint: https://huggingface.co/facebook/DeFormer/blob/5e8783ca563f997dc697bc10c0241a1e42d63ee7/deformer_s.pt
paper: https://arxiv.org/abs/2612.27220
date: 2026-12-31
---

# DeFormer-S on a Mac: Twelve Stems, but No Mute Button for the Lead Singer

[中文](2026-12-31-deformer-s-vocals.md) · December 31, 2026 · [Post by @777iiikk](https://x.com/777iiikk/status/2138550260549194184) · [Official repository](https://github.com/facebookresearch/DeFormer) · [Paper](https://arxiv.org/abs/2612.27220)

On the last line of the chorus the lead singer cuts off, and the backing singers sustain the final vowel for another two beats. You're making a backing track for a live vocalist. You want the original lead gone but those last two beats intact. After Meta's DeFormer gives you twelve stems, which one do you mute?

**There isn't one.** Mute `vocals` and the backing singers are in the group you're asking to remove. Upgrading to the larger M model still won't give you a lead-vocal fader.

I downloaded the official DeFormer-S checkpoint, ran it on a Mac and put four files through the project's data loader. The most revealing number was **zero**. The maximum sample difference between the loader's vocal target and the sum of two test signals was exactly zero.

## Why combine recordings that were already separate?

Look at [rows 24 and 25 in the MoisesDB mapping](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/assets/moisesdb/moisesdb_k12_map.csv#L24-L25). They belong to the same song. One recording is tagged `background_vocals`, the other `lead_male_singer`. They have distinct track IDs, yet both end in the same column value: `vocals`.

I grouped all 2,585 rows by song ID. Of 240 IDs, 239 had vocal entries and 127 had both a lead and a backing-vocal label. The bars below count mapping rows. A song can contribute several. I didn't download the songs, and two parts appearing in the same song doesn't establish that they overlap in time.

![179 male lead, 69 female lead 128 backing-vocal and 2 other records all map to vocals](imgs/deformer-s-vocals/vocals.png)

*All 378 entries share one target: 376 lead or backing entries plus two in the catch-all category for vocoder, beatboxing and similar sounds. These counts describe the MoisesDB mapping, not the entire pretraining collection.*

A single fader for all singing is convenient when you want dialogue to come through a score. Replacing the lead while retaining the responses in the chorus calls for a different grouping. DeFormer spends its extra faders on distinctions like acoustic versus electric guitar, piano versus other keys, and strings. The voices still share a channel. In a typical four-stem setup, the fourth group, “other,” isn't the full backing track either: drums and bass have separate outputs.

The [model card](https://huggingface.co/facebook/DeFormer) reports MoisesDB vocal cSDR scores of 9.17 dB for S and 9.64 dB for M. The reference here is **all the singing together**. If the reference contains a clear backing harmony, preserving it in the vocal estimate is exactly what the metric rewards. A lead-removal task needs a different reference.

## Reverse the filename and the recording disappears

To keep musical style, performance and listening judgments out of the test, I made four independent noise signals, each four seconds long, stored as 44.1 kHz stereo float WAV files. I put them in one directory and ran the project's [filename parser and audio scanner](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/scripts/prepare_stems.py#L35-L60).

| Filename | Import result |
|---|---|
| `vocals_lead.wav` | Assigned to `vocals` |
| `vocals_backing.wav` | Also assigned to `vocals` |
| `lead_vocals.wav` | Skipped |
| `backing_vocals.wav` | Skipped |

The parser looks for an exact known category or one followed by an underscore at the start of the filename. You can use the suffix to label a take. It doesn't create a new output category.

I disabled augmentation and retrieved the example from the [training dataset reader](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/deformer/data/datasets.py#L152-L166). It read both accepted files, but only one of the twelve targets was marked present. The decisive operation is `targets[k] += wav`. Waveforms with the same index get added together. Comparing that target to the sum of the two original test signals gave a maximum absolute error of **0**.

This is where “fine-tune on your own data” can cost you a week. A team could carefully label separate lead and backing takes, then import them under the first two filenames. Both files would still be on disk, but the distinction they worked to preserve would be gone from the training target.

## Rename the third stem, then add a thirteenth

I tried two shortcuts. The first one worked perfectly, which is exactly what makes it misleading.

**Keep twelve outputs and change the name.** I changed the third name from `vocals` to `lead_vocals`, rebuilt the network, strictly loaded the official S checkpoint and passed in the same signal. The maximum sample difference between the new “lead” and the original vocal output was **0**. The [export code](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/deformer/inference.py#L139-L149) looks up a name, gets an index and retrieves that waveform. The model never receives the name as a natural-language instruction. The noise test checks whether renaming changes the output, not how well the model separates singing.

**Keep the instruments and add a backing track.** I left the lead label in third place and appended `backing_vocals`. The network constructed successfully. Its parameter count rose from 46,009,488 to 46,297,244, an increase of 287,756 or about **0.63%**. Loading the original weights revealed two problems:

- Five tensors in the [De-Mix module](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/deformer/model/blocks.py#L97-L115) retained their names but changed shape. One projection used to produce twelve groups of 512 values per position. Now it needs thirteen. The matrix grows from `6144 × 512` to `6656 × 512`, leaving the old one 512 rows short.
- The [final readout](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/deformer/model/blocks.py#L128-L146) needs a new convolution for each of three frequency bands. Each has a weight and a bias. All six entries are missing from the old checkpoint.

Setting `strict=False` still produced five size errors. That option can tolerate missing keys. It can't decide how to populate a larger matrix from a smaller one. The [training code](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/deformer/train/trainer.py#L99-L108) also loads existing weights directly. Reusing the model would require choosing which weights to copy, which rows to extend and how to initialize the new readout, then training with separate targets. I tested loading, not training a thirteenth stem.

## How long did 46M parameters take on a Mac?

I used an Apple M4 Pro with 48 GiB of memory, Python 3.12.12 and PyTorch 2.16.0, with **four CPU compute threads** and no GPU. With weights already loaded, I timed in-memory windowing, inference and weighted output assembly. Disk I/O and resampling were excluded. The input was the sum of the two accepted test signals.

| One four-second window | Elapsed time |
|---|---:|
| Warm-up | 86.19 s |
| Three measured runs | 74.61, 77.32, 74.09 s |
| Median | **74.61 s** |

Each forward call did return twelve stereo waveforms, with 176,400 samples per channel per stem. That's the scope of “all at once.” With [four-second windows and the default 50% overlap](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/deformer/inference.py#L90-L121), a three-minute song still requires 89 windows. Other work was running on the machine, and I lowered the process priority during the test. This checks whether the model runs locally, not the fastest possible M4 Pro performance. It says nothing about GPU speed.

Parameter count misses a substantial cost. The [S configuration](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/configs/model/deformer_s.yaml#L7-L23) and [downsampling formula](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/deformer/model/deformer.py#L77-L90) give 186 frequency positions and 175 time positions after encoding four seconds. Each of the twelve streams has 512 values per position. On this float32 CPU path, just one such feature tensor takes:

`12 × 186 × 175 × 512 × 4 bytes ≈ 763 MiB`

That excludes attention, decoding and other temporary results. The checkpoint itself is about 176 MiB. I sampled the Python process 50 times during part of this run. The highest resident memory reading in that interval was **25.17 GiB**. That's an observed RSS value, not a precise peak, a VRAM requirement or a minimum system specification.

For scrubbing and repeated previews, I'd separate once in the background and cache the waveforms. A fader adjustment then becomes a normal mixing operation, without another wait for inference.

## Start with a listening test, not a training run

I'd first find a short passage I had permission to use and access to as separate studio tracks. I'd mark three moments: a solo line, a line where the lead and backing voices overlap, and the two beats where the backing voices continue alone. Those moments should determine whether another model is worth training.

| Passage | Desired result | Easy mistake to miss |
|---|---|---|
| Solo lead | No original singer left in the backing track | Consonants or sibilants leak through |
| Both groups singing | Harmonies survive as the lead drops out | Both get quieter, giving the illusion of clean removal |
| Lead stops first | Backing voices finish the line | The tail gets cut off too |

I'd start with two stages. Use DeFormer to extract all the singing, then ask a specialist model to find the lead within that group. Subtract the estimated lead from the original mix and check what happened to the harmony. If the second stage misses a lead phrase, the singer leaks through. If it mistakes a backing part for the lead, the subtraction takes that part away. This is a proposed test, not a listening result from this run.

For training, the first requirement would be **time-aligned, separate references for lead and backing vocals**. The importer, targets and scoring code must all preserve that split. The project's [custom data configuration](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/configs/data/stems.yaml) and [second-stage training example](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/configs/experiment/deformer_s_adv.yaml) are distinct starting points. The latter defaults to MoisesDB and the best checkpoint from stage one. Pointing it at a different folder won't add an output. I'd also hold out singers, not just songs, to see whether the model has memorized a few voices.

If you already have the original session for this song, mute the lead in the session. The reason to collect paired recordings is to preserve those last two beats on the *next* song, the one whose session you don't have.

## Reproduce the checks

[Audit script](sources/deformer-s-vocals/audit.py) · [Results and tensor shapes](sources/deformer-s-vocals/results.json) · [Process memory samples](sources/deformer-s-vocals/rss.json) · [Plot script](sources/deformer-s-vocals/plot.py)

Put the audit script at the root of [the tested revision](https://github.com/facebookresearch/DeFormer/tree/479901744958475bca09d0c1e52ae088752fb056). Use Python 3.12, the repository's inference dependencies and OmegaConf. Obtain `deformer_s.pt` following the model card. The script checks the [published SHA-256](https://huggingface.co/facebook/DeFormer/blob/5e8783ca563f997dc697bc10c0241a1e42d63ee7/checksums.sha256) first. Expect substantial CPU and memory use. It creates its own test signals in a temporary directory.

```bash
python audit.py /path/to/deformer_s.pt
```

Related: [Quality across the twelve families](../2026-12-21/2026-12-21-deformer-music-stems-en.md) · [Why a single-stem export still computes all twelve](../2026-12-23/2026-12-23-deformer-inference-en.md).

The [code](https://github.com/facebookresearch/DeFormer/blob/479901744958475bca09d0c1e52ae088752fb056/LICENSE) and weights carry [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). This was a noncommercial technical evaluation. Check authorization separately for commercial use and for the rights to the recording and underlying song.
