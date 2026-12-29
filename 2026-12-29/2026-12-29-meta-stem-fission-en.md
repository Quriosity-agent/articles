# Meta Stem Fission: Why Small Runs Faster and “Other” Is Not a Backing Track

[中文](2026-12-29-meta-stem-fission.md) · [Original post by @ziyouzhixu](https://x.com/ziyouzhixu/status/2137815769723678750) · [Meta's reference implementation](https://github.com/facebookresearch/stem-fission/blob/68b464ecb92f6d6b60747e52a46279b77e401db5/README.md) · [Paper](https://arxiv.org/abs/2612.27694) · [Listening examples](https://stemfission.com/)

Split a song into four stems, line them up in an editor and mute the vocals. You hear the backing track. Drag in just `other.wav` and the drums and bass disappear too.

Stem Fission separates **vocals, drums, bass and other instruments**. For an instrumental, sum the last three in sync at unity gain. Don't normalize each file separately first. Two other claims in the post deserve the same attention to detail: the listening study and the reported 40× speedup do not establish that the small model matches studio vocals at 40 times the speed.

## Four files, two ways to make them

The [model definitions](https://github.com/facebookresearch/stem-fission/blob/68b464ecb92f6d6b60747e52a46279b77e401db5/stem_fission/models.py#L50-L108) give Large one shared encoder and separate estimators for vocals, drums and bass. The [output stage](https://github.com/facebookresearch/stem-fission/blob/68b464ecb92f6d6b60747e52a46279b77e401db5/stem_fission/pipeline.py#L121-L128) computes the fourth stem by subtraction:

```text
other   = mix − vocals − drums − bass
backing = other + drums + bass = mix − vocals
```

These equalities describe Large before export, up to floating-point error. If the vocal estimate picks up a guitar note, removing the vocals removes that note too. If it misses a breath, the breath remains in the backing. **The four stems can sum perfectly to the original even when individual sounds are in the wrong files.**

Small predicts all four stems jointly, so the residual identity above does not automatically hold. This changes what a command costs, too. Ask Large for vocals alone and it skips the drum and bass estimators. Small still computes four stems and returns only the one requested. Ask Large for just `other` and it needs all three estimators.

## What can a model learn from songs without stems?

![Figure 1: A frozen music encoder supplies features to the spectral separator](imgs/meta-stem-fission/model.png)

*Source: [Dunn et al., Figure 1](https://arxiv.org/html/2612.27694v1#S1.F1).*

A singer holding a vowel and a distorted guitar sustaining a note can occupy the same frequencies. A frequency filter alone would struggle to keep one and remove the other. The paper's large system examines the same passage along two paths:

- **The spectral path** retains detail from a 44.1 kHz stereo recording. It compares changes over time and across frequency bands, then estimates how much of the spectrum belongs to the target.
- **The music encoder**, PupuM2D-Huge, previously learned from about 100,000 hours of unlabeled music. The team freezes its weights and feeds features from eight frequency bands into nine points in the separator. That gives recordings without isolated tracks a role in separation training.

The separator still trained on roughly 17,000 songs with stems. Did pre-training help, or would another large network have done the job? [Table 4](https://arxiv.org/html/2612.27694v1#A1.T4) tests a smaller 46.7M vocal separation baseline. With the same seed and encoder size, vocal uSDR on MUSDB rose from 9.00 dB with a frozen random encoder to 9.96 dB with the pre-trained one. That measures separation error, not a percentage improvement in perceived sound quality.

## Three minutes, 837 calls versus 46

![Official model specifications as shown in the original X post](imgs/meta-stem-fission/post.jpg)

The [README](https://github.com/facebookresearch/stem-fission/blob/68b464ecb92f6d6b60747e52a46279b77e401db5/README.md) lists 1.8 GB of storage and 4 GB of BF16 GPU memory for Small, versus 4.1 GB and 7 GB for Large. The parameter counts differ by a factor of about 2.3. Why does the team report roughly 40× faster inference?

We counted the work for exactly 180 seconds of stereo audio with all four outputs, following the [chunking loop](https://github.com/facebookresearch/stem-fission/blob/68b464ecb92f6d6b60747e52a46279b77e401db5/stem_fission/pipeline.py#L144-L185) and the [separator's refinement logic](https://github.com/facebookresearch/stem-fission/blob/68b464ecb92f6d6b60747e52a46279b77e401db5/stem_fission/separator.py#L277-L296). Both models read eight seconds at a time. They advance by different amounts and do different work per window.

| Default setting | Large | Small |
|---|---:|---:|
| Quality | highest | medium |
| Window hop | 2 s | 4 s |
| Chunks including edge padding | 93 | 46 |
| Separators per chunk × estimates per separator | 3 × 3 | 1 × 1 |
| Total calls to `_estimate` | 837 | 46 |

Large refines each of three targets over three passes. Small produces all four together and reduces temporal resolution inside the network. These are **function counts, not stopwatch readings**. A call costs different amounts in the two models, and the count excludes the shared encoder and file I/O. Request only vocals and Large drops to 279 calls.

[Section 7 of the paper](https://arxiv.org/pdf/2612.27694#page=8) reports 26.4 seconds on a B300 and 71.8 seconds on an RTX PRO 6000 for a three-minute, four-stem job. It gives no paired Small timing on those cards. Cache the weights first, then time vocals-only and all-stem runs separately instead of dividing those times by 40.

## How does it compare with Logic Pro, Photon and Demucs?

The strongest comparison comes from three systems scored with the same code. [Table 1 of the paper](https://arxiv.org/html/2612.27694v1#S5.T1) uses 50 MUSDB18-HQ test songs with known source tracks. Chunk-wise signal-to-distortion ratio (cSDR, in dB) measures how closely a separated track matches its reference. Higher is better. When silent intervals are excluded separately for each stem, Stem Fission leads Logic Pro by **2.83 dB** and Photon by **3.15 dB** on the four-stem average. These differences do not translate to a percentage gain in perceived quality.

| System | Vocals | Drums | Bass | Other | Four-stem mean |
|---|---:|---:|---:|---:|---:|
| **Stem Fission** | 15.30 | 16.84 | 15.68 | 12.05 | 14.97 |
| Apple Logic Pro 13.0.1 | 12.25 | 13.49 | 12.27 | 10.56 | 12.14 |
| iZotope Photon (4 Stem Ultra) | 12.06 | 13.03 | 12.02 | 10.19 | 11.82 |
| BS-RoFormer L=12 | 12.72 | 12.91 | 13.32 | 9.01 | 11.99 |
| AudioShake | 13.50 | 12.10 | 11.90 | 9.20 | 11.68 |
| ACE Studio | 11.67 | 10.93 | 11.83 | 9.26 | 10.92 |
| Sparse HT Demucs (FT) | 9.37 | 10.83 | 10.47 | 6.41 | 9.27 |

The authors scored the first three systems with the same museval 0.4.1 code. When they selected valid intervals jointly across all four stems, the means changed to **14.48, 11.72 and 11.40 dB**, in the same order. For a vocal edit, the first column matters more than the average. With per-stem scoring, Stem Fission leads Logic Pro by 3.05 dB on vocals.

The remaining four rows give context. BS-RoFormer did not disclose its silence handling. AudioShake reported its own figures without specifying the metric. ACE Studio was evaluated from lossy Opus exports. Demucs used joint filtering. These seven rows do not represent a single controlled rerun.

## MVSEP's third-party leaderboard: Large or Small?

On December 29, 2026, we checked the [MVSEP Multisong vocal ranking](https://mvsep.com/quality_checker/multisong_leaderboard?sort=vocals) and the [non-ensemble list](https://mvsep.com/quality_checker/multisong_leaderboard?ensemble=0). The first four rows by vocal score were original stems and compressed copies. **Large · Highest** was the first separation model after those references. The selected entries below omit duplicate configurations and retain submission IDs. MVSEP reports SDR on a different dataset, so don't subtract these scores from the cSDR values above.

| Model and quality setting | Entry ID | Vocal SDR (dB) | Instrumental SDR (dB) |
|---|---:|---:|---:|
| **Stem Fission V1 Large · Highest** | 11617 | 13.1840 | 19.4911 |
| Stem Fission V1 Large · High | 11618 | 13.1065 | 19.4138 |
| Stem Fission V1 Large · Medium | 11619 | 12.7120 | 19.0193 |
| MVSEP Ensemble (2026-11-20) | 11330 | 12.4823 | 18.7900 |
| BS RoFormer 124 bands | 10197 | 12.3339 | 18.6414 |
| MVSEP SubRoFormer | 11329 | 12.2332 | 18.5409 |
| Stem Fission V1 Small · Highest | 11609 | 11.5818 | 17.8892 |
| Stem Fission V1 Small · Medium | 11611 | 11.5482 | 17.8557 |

Two choices matter at the edit desk:

- **Choose the model first.** Even at Medium, Large beats the listed MVSEP ensemble on both vocals and backing. Even at Highest, Small trails BS RoFormer 124 bands on both. The speed claim and the top score refer to different versions.
- **Then choose the quality setting.** Moving Large from High to Highest buys about 0.08 dB on each output. Moving from Small to Large at Highest buys about 1.60 dB on each. For a batch, try Large · High first. Compare the hardest phrase at Highest, listening for cymbals bleeding into consonants or a clipped vocal tail, before rerunning every file.

## What did the listeners hear?

![Figure 4: Distribution and mean of the vocal quality ratings](imgs/meta-stem-fission/scores.png)

In [Section 5.1 and Figure 4](https://arxiv.org/html/2612.27694v1#S5.F4), 11 listeners each heard three unlabeled versions of ten songs in random order. They rated ten-second clips for bleed, artifacts and naturalness, giving 110 ratings per system and 330 in total. They heard vocals only, not the backing tracks.

| Vocal source | Mean out of 5 stars | Share rated 4 or 5 stars |
|---|---:|---:|
| Stem Fission | 3.89 | 65% |
| Original isolated vocals | 3.86 | 62% |
| Demucs v4 (`htdemucs_ft`) | 2.85 | 32% |

Pair the ratings by listener and song. Against Demucs, Stem Fission scored **higher 70 times, tied 31 times and scored lower 9 times**. Against the original vocals, it scored **higher 30 times, tied 47 times and scored lower 33 times**. Its mean difference from the original was 0.03 stars, with a 95% confidence interval of −0.15 to +0.21. The difference was not statistically significant (p = 0.85).

On these short excerpts, listeners rated Stem Fission above Demucs and about as highly as the original vocals on average. They were not asked to identify the original. The study did not separately establish the same performance for Small, the dereverb model or film dialogue.

## Three passes at the edit desk

Start with a mono or stereo `mix.wav` you have permission to process. These examples follow the [CLI](https://github.com/facebookresearch/stem-fission/blob/68b464ecb92f6d6b60747e52a46279b77e401db5/stem_fission/cli.py) and keep the outputs in separate directories.

```sh
uv tool install --python 3.12 git+https://github.com/facebookresearch/stem-fission@68b464ecb92f6d6b60747e52a46279b77e401db5
stem-fission mix.wav --model v1-Small --output-dir preview
stem-fission mix.wav --model v1-Large --stems vocals --output-dir final
stem-fission final/mix/vocals.wav --model dereverb-v1-Large --output-dir dry
```

1. In `preview/mix/`, play drums, bass and other together. Find a vocal tail overlapping a cymbal and listen for intelligible words in the backing.
2. Solo `final/mix/vocals.wav`, then put it into the new mix. Check whether sibilants, breaths or phrase endings break up.
3. Only if you need a different sense of space, compare `dry/vocals/vocals.wav` with the previous vocal. The dereverb model expects isolated vocals and also writes `reverb.wav`. It makes no promise to turn a finished film into separate dialogue, music and effects deliverables.

[The MIT license covers code and weights](https://github.com/facebookresearch/stem-fission/blob/68b464ecb92f6d6b60747e52a46279b77e401db5/LICENSE), with an [additional MIT notice for PupuM2D](https://github.com/facebookresearch/stem-fission/blob/68b464ecb92f6d6b60747e52a46279b77e401db5/LICENSE_PupuM2D). That license does not grant distribution rights to an input song or recording. The [device selection code](https://github.com/facebookresearch/stem-fission/blob/68b464ecb92f6d6b60747e52a46279b77e401db5/stem_fission/pipeline.py#L74-L96) defaults to CUDA when available, otherwise CPU. The 4 GB BF16 figure tells you little about speed on a Mac.

*Scope: We checked the paper, MVSEP entries, [weight inventory](https://huggingface.co/facebook/stem-fission/tree/main) and code at 68b464e, and recalculated call counts. We did not run model inference, time the models or conduct a new listening test.*
