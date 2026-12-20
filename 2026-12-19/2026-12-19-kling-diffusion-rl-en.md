---
source: https://x.com/vanzllll/status/2134368859146846409
canonical: https://vanzll.github.io/blog/diffusion-rl/
paper: https://arxiv.org/abs/2612.26994v2
date: 2026-12-19
---

# Kling’s Diffusion RL Experiments: Why Training Step 1 Helped Steps 2 Through 8

[中文](2026-12-19-kling-diffusion-rl.md) · December 19, 2026 · [Zhenglin Wan’s post](https://x.com/vanzllll/status/2134368859146846409) · [Team blog](https://vanzll.github.io/blog/diffusion-rl/) · [Paper, v2](https://arxiv.org/pdf/2612.26994v2)

Imagine asking an image model to paint lettering on a storefront. It takes ten denoising steps to make the image. You train a small set of extra parameters exclusively at step one. At test time, you switch them off at that very step and enable them only at steps two through eight. Can the model still spell the name of the store?

The storefront is an illustration. The Kling team ran the switching experiment on text rendering, using optical character recognition (OCR) to score the result. **Enabling the adapter only where it trained yielded a reward of 0.296. Enabling it at seven positions where it never trained yielded 0.877.**

That finding raises a practical question for video teams. A costly part of post-training is generating batches of candidates, scoring finished clips, and updating the model at many points along each generation path. Picking just a few positions could save a lot of backpropagation. How do you know which ones to pick?

## What did step one learn?

A step here is a round of denoising applied to the image or clip, not a video frame. LoRA adds a small set of trainable parameters to the base model. The same network runs at different noise levels, taking the current level as an input. A single adapter can therefore affect many steps.

The researchers took gradients only at step one. After 120 rollout rounds, they evaluated on 64 fixed prompts. Each test still ran all ten steps. Only the adapter switches changed.

| LoRA enabled at inference | OCR reward |
|---|---:|
| Nowhere, the baseline | 0.064 |
| Step 1 only | 0.296 |
| Steps 2 through 8 only | 0.877 |
| All ten steps | About 0.926 |

![LoRA switches at inference after training exclusively at step one or step eight](imgs/kling-diffusion-rl/gate.png)

*Blog Figure 4. Bars show gains over the baseline. The all-on score is estimated as 0.064 + 0.862. OCR reward is not the fraction of images with perfect spelling.*

Steps two through eight delivered about 94% of the full gain (0.813 divided by 0.862). The experiment shows that shared parameters can deliver benefits at positions that supplied no gradients. Seven calls also outnumber one. It does not establish that **each** of those later calls matters more than the first.

The reverse experiment makes for a better comparison. Train only at the low-noise eighth step, then enable the adapter at steps one through seven. The score reaches just 0.386. Both tests switched on seven untrained positions. Where the gradients came from made a substantial difference.

## How much credit does the last step deserve?

An actor opens a door. The camera swings behind her. The key in her right hand needs to stay in her right hand. Suppose the door, her pose and the key are already in place by the end of denoising. The last step polishes a reflection on the metal. Does a high score for the shot mean that last step learned spatial continuity?

Methods such as Flow-GRPO compare several finished samples for the same prompt and reinforce actions along higher-scoring trajectories. Late in denoising, an action may simply have inherited a good picture. **The quality of the result and the improvement attributable to one action are different quantities.** Reinforcement learning calls this the credit assignment problem.

Flow-GRPO-Fast concentrates updates at high noise. For video, the authors suggest starting with normalized noise times between 0.95 and 1. In their experiments, the wrong window could leave rewards almost flat. They also advise testing medium or low noise when a scorer responds to fine details, such as the last stroke of a letter or the edge of an eyelid. The key and eyelid are examples of possible production tests, not reported benchmarks.

## How can a model get worse by copying itself?

DiffusionNFT takes a different route. It generates samples, adds fresh noise to the results, then uses scores to guide denoising regression. In a control experiment, the team removed all differences in reward. There was no reason to prefer one sample to another. Yet the measured training OCR reward fell from about 0.125 to almost zero in five updates.

![Training OCR collapses without reward preferences; diagrams show the discrepancy between noising and generation](imgs/kling-diffusion-rl/reflow.png)

*Blog Figure 7. The left panel tracks training reward, distinct from the held-out evaluation below.*

Adding noise is the crucial detail. Mixing a finished image with fresh noise along a straight line does not retrace the path that produced it. At an intermediate state, the regression target can point one way while the original model points another. Even if every sample receives the same score, mean squared error can still push the model to change its path. The authors call this the consistency force.

NFT uses positive and negative branches to offset that effect. Together, the branches weight each sample’s contribution by a factor of $2r-1$, where $r$ is a transformed score. Move the center from 0.50 to 0.51 and the factor increases by 0.02. Without additional clipping, the shift adds no information about relative quality, yet it changes the common push.

| SD3.5-Medium, other settings fixed | Center 0.49 | Center 0.50 | Center 0.51 |
|---|---:|---:|---:|
| Initial OCR | 0.1286 | 0.1286 | 0.1286 |
| OCR at round 240 | 0.0732 | 0.9758 | 0.0000 |

Blog Table 1 used 1,018 held-out prompts and 40 generation steps. This recipe was extraordinarily sensitive to centering. The table cannot tell us that a shift of 0.01 will break every model.

I would turn the control experiment into a debugging test. Remove reward differences first and watch for damage to existing capabilities. Then measure the magnitude and direction of the aggregate parameter gradients from the reward objective and the KL penalty that limits drift. Similar loss values can hide a contest in which one gradient overwhelms the other.

## How much cheaper is video training?

The hybrid approach, DiffusionART, uses the covariance between scores and model outputs across samples for a prompt to estimate a direction of improvement. It removes the consistency term before gradient aggregation, at the cost of an approximation: the relationship across the group may differ from the one at a particular intermediate state. The Flash variant then selects a few high-noise positions for updates.

![Visual and motion training rewards for full ART and Flash on HunyuanVideo](imgs/kling-diffusion-rl/flash.png)

*Blog Figure 10. The horizontal axis counts training steps. Flash still trails full ART on motion reward late in the right-hand plot.*

On HunyuanVideo 13B, both methods generate complete 16-step trajectories. Flash updates at only two positions. **The eightfold reduction is in sample–timestep pairs processed per update.** The paper’s introduction separately mentions a 25-fold training-stage speedup. Appendix F.1 does not supply an end-to-end timing for that figure. These are not interchangeable measurements.

Consider a hypothetical round that spends 60 minutes generating and scoring clips and 40 minutes updating weights. Even if the update falls to five minutes, the round still takes 65 minutes. That saves 35% of the time, a speedup of about 1.54×. Customer latency and the price per second of generated footage require separate measurements.

## Why score a door slam twice?

Appendix F.2 describes joint audio and video training on **MiniMax-H3**. The authors shared their work around the launch of Kling 4.5 Preview. That timing does not establish that the following settings run in Kling’s production model.

| Operation | Reported settings |
|---|---|
| Generate candidates | 32 prompts, eight clips each, 256 clips total. 864 × 480, 24 fps, 124 frames, ten denoising steps. |
| Select positions | Pick two of the first four video steps and two of the first three audio steps independently. |
| Score | VideoAlign and HPSv3 for video; AudioBox and CLAP for audio; DeSync and ImageBind for both. |
| Update | Standardize each metric across the eight clips per prompt. Estimate and freeze guidance using all eight, then update twice on disjoint groups of four. |

![Six raw reward curves from a single joint audio and video training run](imgs/kling-diffusion-rl/av.png)

*Supplementary Figure 2 from the blog. The metrics use different scales and are shown before within-prompt normalization.*

A door shuts convincingly. The impact sounds crisp. But the sound arrives half a second early. Each track might pass on its own, yet a viewer would notice immediately. Shared rewards give both tracks a stake in that half-second error. Whether the model actually learned the timing needs an independent screening test.

[When we looked at Kling 4.5 footage](../2026-12-14/2026-12-14-kling-45-preview-en.md), I wanted to know how many seconds of a long take an editor could keep. I would bring that question back to training. Give full and sparse updates equal GPU hours. Use unseen scripts and blind reviewers. Count hand swaps, measure the door slam’s offset in frames, and record the seconds that make the cut. **The number I would pay for is additional usable footage per GPU hour.**

---

Figures from [Zhenglin Wan and the Kling team’s December 16 blog](https://vanzll.github.io/blog/diffusion-rl/) ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), unmodified). The [paper](https://arxiv.org/abs/2612.26994) first appeared on December 16; this article uses the December 17 revision. Original post attachments: [title page](imgs/kling-diffusion-rl/paper.jpg) · [18 insights in English](imgs/kling-diffusion-rl/insights-en.jpg) · [Chinese, part 1](imgs/kling-diffusion-rl/insights-zh-1.jpg) · [part 2](imgs/kling-diffusion-rl/insights-zh-2.jpg).
