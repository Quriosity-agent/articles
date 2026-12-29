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

## What did the listeners hear?

![Figure 4: Distribution and mean of the vocal quality ratings](imgs/meta-stem-fission/scores.png)

In [Section 5.1 and Figure 4](https://arxiv.org/html/2612.27694v1#S5.F4), 11 listeners rated three unlabeled versions of ten songs, ten seconds apiece. The 330 ratings considered bleed, artifacts and naturalness. Out of five stars, Stem Fission averaged 3.89, isolated original vocals 3.86 and Demucs 2.85.

The first two means differed by 0.03 stars, with a 95% confidence interval from −0.15 to +0.21. The listeners rated quality. They were not asked to identify the original. The result supports comparable average ratings for those vocal excerpts. It does not establish the same result for Small, the dereverb model or dialogue taken from a film.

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

*Scope: We checked the paper, [weight inventory](https://huggingface.co/facebook/stem-fission/tree/main) and code at 68b464e, and recalculated call counts. We did not run model inference, time the models or conduct a new listening test.*
