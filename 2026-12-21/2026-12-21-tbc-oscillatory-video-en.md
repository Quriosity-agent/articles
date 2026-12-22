---
source: https://www.tbc.co/post/biological-oscillatory-dynamics-maintain-quality-in-few-step-video-generation
date: 2026-12-21
---

# Five Seconds for a Dime: How TBC Keeps H3 Moving in Four Steps Instead of 50

[中文](2026-12-21-tbc-oscillatory-video.md) · December 21, 2026 · The Biological Computing Co. · [Resonance over rank](https://www.tbc.co/post/biological-oscillatory-dynamics-maintain-quality-in-few-step-video-generation)

A bus is supposed to pull away to the left, revealing the storefront behind it. If it glides smoothly to the right, the shot is useless. If it stays parked, the frames will look wonderfully consistent.

Keep two questions in mind when reading [TBC’s technical report](https://www.tbc.co/post/biological-oscillatory-dynamics-maintain-quality-in-few-step-video-generation): did the bus move, and did it move the right way? In the authors’ chosen same-seed comparison in Figure 12, the oscillatory adapter sends the bus left and LoRA sends it right. Judging by that pair alone, you might expect a landslide. In a separate human evaluation on MiniMax H3, the oscillatory student won about 55% of comparisons against a LoRA student running the same four steps.

Meanwhile, TBC reports a **14× speedup**. Both numbers can be true. They have different baselines.

## Five seconds of footage in four seconds

![TBC Figure 9: trainable adapters on a frozen backbone let the student approximate a 50-step teacher in four steps](imgs/tbc-oscillatory-video/distillation.webp)

*Source: [TBC, Figure 9](https://cdn.prod.website-files.com/6a5e313cdc30c3120fae4fd5/6b28b6972e2b42d4c0967f5c_6b28b5e1b3a274cc9b343409_oscillatory-blog-few-step-distillation-v2.webp). A step updates the compressed representation of the clip, not one output frame.*

The stock MiniMax H3 pipeline starts with noise and runs the large model repeatedly to refine a compressed representation into pictures and sound. TBC’s mischief 2 keeps that backbone. It freezes the base weights and uses [DMD2 distillation](https://arxiv.org/abs/2405.14867) to train additional modules so the student can take larger steps. Simply setting the stock sampler to four steps is a separate experiment with much worse results.

TBC reports the following generation times on the same warm server with **8 H100 GPUs**. The output is a 5-second, 768 × 1344 video with stereo audio.

| Input | Stock H3, 50 steps | mischief 2, 4 steps | Speedup from reported times |
|---|---:|---:|---:|
| Text | 57.4 seconds | 4.0 seconds | 14.35× |
| Image and text | 61.6 seconds | 4.4 seconds | 14.00× |

Going from 50 steps to 4 eliminates 92% of the denoising rounds. Kernels and serving optimizations also affect the final time. The clock starts when a request reaches the model, excluding queueing and downloads. The reference pipeline even got its text encoding done before the timer started. The comparison measures the whole system against the default pipeline. It doesn’t measure a speed advantage over four-step LoRA.

## What does the oscillator add?

[LoRA](https://arxiv.org/abs/2106.09685) learns weight updates using two smaller matrices. TBC’s baseline uses rank-16 LoRA on the attention projections. The backbone can already attend to other frames. The oscillatory adapter adds a path that explicitly carries state from one moment to the next.

![TBC Figure 10: each latent frame passes through a projection and readout while grid state moves forward in time](imgs/tbc-oscillatory-video/adapter.webp)

*Source: [TBC, Figure 10](https://cdn.prod.website-files.com/6a5e313cdc30c3120fae4fd5/6b28b6972e2b42d4c0967f58_6b28b5e1d585ea1e830c269a_oscillatory-blog-adapter-design-v2.webp). Read down for the correction to a frame, across for the information retained for the next one.*

Picture a grid of springs fixed in place. Each remembers its displacement and velocity. Every slice of compressed video pushes the grid. Neighboring springs affect each other, and earlier motion influences the response to the next push. A spring’s velocity is an internal variable, not the speed of the bus.

Each Transformer block gets an adapter. It projects the current latent frame’s visual features into a driving signal, takes two small updates starting from the previous frame’s state, then reads out displacement. It projects that result back to the original dimensions and adds it to the visual features. **The two internal updates process video time. The four denoising passes traverse noise levels.** Multiplying the counts to get eight backbone passes would mix up the two axes.

## What came from the dish?

![TBC Figure 5: stimulating at two rhythms together produces additional responses at 5 and 9 Hz](imgs/tbc-oscillatory-video/mixing.webp)

*Source: [TBC, Figure 5](https://cdn.prod.website-files.com/6a5e313cdc30c3120fae4fd5/6b28736ff0b80db6e807be2c_6b2871dab2d54ebb113dff5b_oscillatory-blog-fig05-mixing-across-meas.webp). Look for the green dots in the two columns on the right.*

The researchers stimulated networks of cultured rat cortical neurons at 7 Hz and 2 Hz. When both rhythms were present, they observed responses at 5 Hz and 9 Hz, the difference and sum of the inputs. That’s evidence of nonlinear mixing. No living cells sit beside the GPUs during video inference.

[Coupled oscillatory recurrent networks](https://arxiv.org/abs/2010.00951) predate this experiment. TBC attributes the arrangement of the oscillators and initial values for their coupling to the culture measurements. Training determines the remaining parameters. To isolate what the biological measurements bought, I’d want a fresh training run with the same architecture and budget but conventional initialization. The next experiment answers a different question.

## Switch off the dynamics

The students learned from different material. Wan distillation used 200,000 video-caption pairs. H3 distillation used only 37,060 text prompts, with no additional images or videos, even though evaluation used image-to-video generation. The pretrained H3 teacher still supplied supervision. That can save the work of assembling a distillation dataset of clips. It doesn’t show that text alone can train a video model from scratch.

The authors tested both backbones on 1,044 paired image and text prompts from PAI-Bench. The table shows the proportion of clips flagged as nearly static. The last two columns use the same trained adapter weights, switching temporal memory and neighbor coupling off or on at inference.

| Backbone | Stock, full steps | Stock cut to 4 steps | 4-step LoRA | 4 steps, dynamics off | 4 steps, full adapter |
|---|---:|---:|---:|---:|---:|
| Wan 2.2 A14B, 40 steps | 19% | 73% | 13% | 17% | 11% |
| MiniMax H3, 50 steps | 41% | 54% | 23% | 35% | 22% |

![TBC Figure 11: Wan with the full adapter, the same weights without dynamics, and LoRA](imgs/tbc-oscillatory-video/wan.webp)

*Source: [TBC, Figure 11](https://cdn.prod.website-files.com/6a5e313cdc30c3120fae4fd5/6b28afe3f94672d36c29ff8f_6b28af2c4388b0509eb9262f_oscillatory-blog-fig11-wan-teacher-gap-scores-v2.webp). Solid blue is the full adapter, open blue disables dynamics, and gray is LoRA.*

On Wan, the dramatic drop is from 73% to 11%. Yet LoRA gets to 13%, and the frame-by-frame path alone restores much of the visual quality. Comparing only against the stock model with steps removed would give the oscillators credit for the work of distillation.

![TBC Figure 17: several H3 quality scores fall behind LoRA when dynamics are disabled](imgs/tbc-oscillatory-video/h3.webp)

*Source: [TBC, Figure 17](https://cdn.prod.website-files.com/6a5e313cdc30c3120fae4fd5/6b28afe3f94672d36c29ff8c_6b28af2c4388b0509eb9263d_oscillatory-blog-fig17-h3-teacher-gap-scores-v2.webp). The 100% line marks the full-step teacher’s score on each metric, not viewer satisfaction.*

On H3, turning off dynamics raises the static rate from 22% to 35% and puts several quality scores behind LoRA. Turn them back on and the static rate beats LoRA by just 1 percentage point. **The dynamics matter a lot to this adapter. The advantage a user gets by switching from LoRA is much smaller.** The trainable parameter count for the H3 student does fall from 83.1 million with LoRA to 17.2 million. The full H3 backbone still runs.

Some points cross 100%. Suppose a scorer gives the stock four-step run 60 points, the full teacher 80 and the student 84. The student recovered (84−60) ÷ (80−60) = 120% of the gap. A scorer might reward crisper edges more than viewers do. The authors report that people still preferred the full-step teacher.

The H3 student comparison covered 90 cases, two seeds and 20 votes per case per seed, for 3,600 judgments. The oscillatory version won about 55% against LoRA, with a 95% confidence interval of 50.2% to 59.6%. That’s a modest edge. Back to the bus: the static rate can’t tell you whether it went the right way, and a preference vote can’t tell you whether a shot is usable.

## What does an accepted shot cost?

[The mischief 2 listing on fal](https://fal.ai/models/tbc/mischief/mischief-2/image-to-video) quotes $0.02 per second at 768p, with or without audio. A 5-second generation costs $0.10. If 2 out of 10 clips make the cut, generation costs $0.50 per accepted shot before anyone bills for review. The 55% preference figure can’t stand in for that acceptance rate.

I’d run a blind test on three shots that tend to come back for revisions: a vehicle must exit left, a locked camera must never push in, and lettering on a package must stay intact throughout. Give both systems the same starting frames, prompts and retry budget. Record acceptance rates, review minutes and total spend. Finding out in four seconds that the bus went the wrong way is convenient. Sparing the editor nine more wrong-way buses is where I’d look for the next saving.
