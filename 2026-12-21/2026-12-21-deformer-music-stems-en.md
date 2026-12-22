---
source: https://x.com/Gorden_Sun/status/2135017459476320705
canonical: https://huggingface.co/facebook/DeFormer
paper: https://arxiv.org/pdf/2612.27220
date: 2026-12-21
---

# DeFormer Splits a Song Into 12 Stems. How Close Are They to the Studio Tracks?

[中文](2026-12-21-deformer-music-stems.md) · December 21, 2026 · [Gorden Sun / X](https://x.com/Gorden_Sun/status/2135017459476320705)

An actor drops her voice for the most important line in a scene. An acoustic guitar strums a chord right over it. Pull down the whole music cue and the drums and bass lose their punch. With only a stereo mix on hand, could you turn down just that strum by 3 dB?

That’s the job I’d give Meta’s DeFormer. A conventional four-stem separator gives you drums, bass, vocals and a catch-all track called “other.” For a picture editor, that last track often contains several things that need different volume settings.

## Four seconds of acoustic guitar

Find **Example f0fd** on the [official listening page](https://facebookresearch.github.io/DeFormer/#/examples), or open the three clips directly: [stereo mix](https://facebookresearch.github.io/DeFormer/audio/example_f0fdf9b7_mixture.mp3) · [reference guitar](https://facebookresearch.github.io/DeFormer/audio/example_f0fdf9b7_ac_guitar_ref.mp3) · [DeFormer estimate](https://facebookresearch.github.io/DeFormer/audio/example_f0fdf9b7_ac_guitar_ours.mp3).

Start with the reference. Follow the attack and decay of a note, then switch to the estimate. Do you hear a voice or a drum in the gaps? Does the note disappear while the string should still be ringing? The player keeps your place when you switch models. The DeFormer sample comes from the paper checkpoint **before** adversarial fine-tuning, so it won’t tell you how the newer DeFormer-M sounds.

## Twelve instrument families, however many takes went into the mix

The [official repository](https://github.com/facebookresearch/DeFormer) lists twelve outputs: drums, bass, vocals, piano, acoustic guitar, electric guitar, wind instruments, pitched percussion, other keys, sitar, effects and strings.

That list tells you which edits are possible. An acoustic guitar and an electric guitar get separate faders. A rhythm electric panned left and a lead electric panned right both end up in `e_guitar`. Lead and backing singers share `vocals`. A song with no sitar still gets a sitar output slot, but there’s no performance to recover.

![Figure 2: Active hours per instrument family and number of stem types per song](imgs/deformer-music-stems/source-distribution.png)

*Source: [Or Tal and Yossi Adi’s paper](https://arxiv.org/pdf/2612.27220), Figure 2. The left chart uses a logarithmic scale. The right counts the families present in each song.*

The researchers assembled 15,289 songs and split them by artist, reserving 13,741 for training. Across the collection, 49% of songs had just four or five stem types. None had ten. Drums accounted for 635 hours of audible material, sitar for 14. Pick a song at random and then pick four seconds at random, and the model will rarely encounter a sitar.

The authors reversed the sampling order. First, pick one of the twelve families with equal probability. Find four seconds where it’s playing and mix in everything else active in that song at that moment. Ten percent of the time, the training pipeline also fills vacant slots with excerpts from other songs.

Even **people with access to the source recordings disagreed about what to call them**. Three professional producers independently labeled the stems and reached unanimous agreement on only 56.4% of examples. Keeping labels endorsed by at least two producers let the team retain 94.0%. A single recording might already contain both sitar and percussion.

## Why the outputs interact before you hear them

When a piano and an acoustic guitar play the same note, several harmonics can land on top of one another. A frequency cut takes something out of both instruments. A separator has other clues to work with, including what happened just before the attack and which overtones decay together.

![Figure 3: Encoder, cross-stem De-Mix attention, Fusion and shared decoder](imgs/deformer-music-stems/architecture.png)

*Source: Figure 3 of the same paper. Start at De-Mix at the bottom left. T and F on the right stand for time and frequency.*

DeFormer converts four seconds of 44.1 kHz stereo audio into a spectrogram and compresses it into a set of features. **De-Mix** splits those features into twelve streams. Each has its own weights but can draw on the other streams through attention along time and frequency. **Fusion** lets each stream retrieve relevant detail from the encoder. The streams share most of the decoder, with a separate final output layer for each. One pass produces all stems for a window. Overlapping windows are blended to cover a full song.

Table 2 of the paper puts the design choices in perspective. Scaling SCNet from 53 million to 348 million parameters took the internal test mean from 5.12 to 5.20 dB. Changing the loss brought it to 5.33. Swapping in Fusion took it to 5.67, then adding De-Mix brought it to 6.63 with about 156 million parameters. The experiment measures whole module replacements. It can’t assign the gain to any single attention operation.

## Choose the model for the fader you need

The [model card](https://huggingface.co/facebook/DeFormer) lists four checkpoints: the original paper model and its adversarially fine-tuned counterpart, both at 155.8 million parameters, plus two revised configurations, S and M. These are the team’s results on the public MoisesDB dataset, not an independent rerun. MoisesDB has no sitar, so its overall mean covers eleven categories.

| cSDR in dB, higher is better | S (46.0M) | M (152.5M) |
|---|---:|---:|
| Mean across 11 families | 4.93 | 5.29 |
| Excluding vocals, drums and bass | 2.52 | 2.84 |
| Bass | 12.95 | 13.55 |
| Vocals | 9.17 | 9.64 |
| Acoustic guitar | 4.10 | 4.45 |
| Electric guitar | 4.07 | 4.94 |
| Piano | 2.90 | 3.11 |
| Effects | 0.72 | 0.66 |
| Pitched percussion | 0.52 | 0.33 |

Chunk-level signal-to-distortion ratio compares an estimate with its reference. The evaluation uses one-second frames, takes the median for each family and averages across families. The result is neither a listener rating nor a percentage of the original recording recovered.

I’d start with the second row. Take away vocals, drums and bass, and M averages **2.84 dB**. That’s the figure closest to what you get when you unpack “other.” M scores higher on both guitars. S edges ahead on effects and pitched percussion, though those two small margins alone don’t establish a consistent advantage.

## Keep the stereo mix. Change one chord.

For that quiet line of dialogue, I’d keep the original mix. With the guitar estimate aligned to it, I’d flip the estimate’s polarity, set its amplitude to **about 29%** of its original value and fade it in and out around the strum.

A 3 dB reduction leaves about 71% of the amplitude. Subtracting 29% of the estimate gets you there if the estimate is accurate. If a little snare leaked into the guitar stem, the edit subtracts only 29% of that leakage. Trying to erase the guitar altogether would subtract all of it. The two edits demand very different degrees of separation.

I’d switch between the original, a version with the whole cue ducked and one with just the guitar dipped. Is the line clearer? Does the beat still land? Does the stereo image shift when the edit kicks in? **If the audience catches the line without noticing the music change, the separator has earned its place.** Whether that guitar could carry an exposed intro is a different audition.

One practical constraint: the [code license](https://github.com/facebookresearch/DeFormer/blob/main/LICENSE) and model weights both specify [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). This is a noncommercial evaluation scenario. For commercial work, confirm permission for the code and weights separately from rights to the composition and recording.
