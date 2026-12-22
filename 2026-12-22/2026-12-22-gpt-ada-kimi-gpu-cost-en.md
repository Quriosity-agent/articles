---
source: https://mp.weixin.qq.com/s/kkgnWBaDNYXjL2pythmn7Q
date: 2026-12-22
---

# Did GPT-Ada Really Save Kimi $72 Million? A Closer Look at NVIDIA’s Software Moat

[中文](2026-12-22-gpt-ada-kimi-gpu-cost.md) · December 22, 2026 · QbitAI · 梦晨 · [微信原文 / WeChat](https://mp.weixin.qq.com/s/kkgnWBaDNYXjL2pythmn7Q)

If I were buying GPUs, my first question after reading QbitAI’s story would be: “Which of the two software stacks did GPT-Ada get to tune?”

One chart supports two apparently conflicting observations. OpenAI says that on Kimi, a GPT-Ada-tuned AMD MI355X system beat the best external public implementation on NVIDIA GB300 in tokens per dollar. Yet near 203 tokens per second per user, **when GPT-Ada tuned both platforms, GB300 delivered about 2.66 times as many tokens per dollar as MI355X.**

As for the $72 million in the headline, [OpenAI’s account](https://openai.com/index/voyager/#kernel-efficiency) describes a hypothetical hardware budget. The benchmark ran Moonshot AI’s Kimi K3.1-Pro. The public materials show neither a purchase order from Moonshot nor confirmation that it deployed this stack. **Supplying the model used in a benchmark doesn’t make you the buyer in the cost illustration.**

## From $100 million to $28 million

![Five Kimi K3.1-Pro efficiency curves plotting per-user speed against estimated tokens per dollar of ownership cost](imgs/gpt-ada-kimi-gpu-cost/02-kimi-cost.png)

*Source: [QbitAI’s WeChat article](https://mp.weixin.qq.com/s/kkgnWBaDNYXjL2pythmn7Q) reproducing OpenAI’s Voyager chart, which credits SemiAnalysis. I extracted [all 39 plotted points as CSV](sources/gpt-ada-kimi-gpu-cost/agentx-kimi.csv) from the [interactive chart](https://openai.com/index/voyager/#kernel-efficiency). I checked the arithmetic, not the performance on a local GPU cluster.*

Start with the horizontal axis. [AgentX](https://inferencex.semianalysis.com/blog/agentic-benchmark-agent-benchmark-guide) derives P90 interactivity from the interval between successive output tokens. It measures how quickly the answer streams once it starts, distinct from the wait for the first token. The vertical axis estimates how many tokens a dollar of hardware ownership cost buys. Higher is better.

Why does one system get a whole curve? Give the same GPUs more simultaneous coding requests and the server can form larger batches. It may deliver more tokens per second in aggregate while each person waits longer between tokens. Pick the streaming speed your product requires, then read vertically across the curves.

The chart marks gains of 3.6× for GB300 and 2.1× for MI355X. Take the first multiplier, hold traffic and target speed fixed, and let each dollar buy 3.6 times the output:

- New budget: $100 million ÷ 3.6 ≈ $27.78 million.
- Difference: roughly $72.22 million. Round the new budget to $28 million and the headline becomes $72 million.

That reconstructs the scale of the claim. OpenAI presents $28 million as a low-end scenario. Move along the curve and the multiplier changes. If the GPUs are already installed, the near-term benefit is more likely to be serving additional requests or postponing expansion than recovering cash already spent.

## Change the comparison and the leader changes

Here are selected points from the five curves. Each pair uses nearby speeds without interpolation. The last column gives estimated output in millions of tokens.

| Software and hardware | P90 speed (tokens/s/user) | Million tokens per dollar |
|---|---:|---:|
| GPT-Ada tuning, GB300 NVL72 | 203.0 | 89.60 |
| GPT-Ada tuning, MI355X | 202.8 | 33.67 |
| NVIDIA public implementation, Vera Rubin NVL72 | 269.7 | 70.70 |
| GPT-Ada tuning, GB300 NVL72 | 278.0 | 59.50 |
| NVIDIA public implementation, Vera Rubin NVL72 | 386.3 | 16.10 |
| GPT-Ada tuning, GB300 NVL72 | 390.7 | 31.10 |

The first pair is the revealing one. Using unrounded values, 89,600,000 ÷ 33,667,200 ≈ 2.66. Both implementations got GPT-Ada’s attention and GB300 still leads near this speed. The test platforms were a 72-GPU GB300 NVL72 rack and an 8-GPU MI355X server. The ratio describes deployment economics, not the relative speed of individual chips.

In the next two pairs the lead changes hands. Near 270 tokens per second, the public Rubin implementation offers more output per dollar. Near 390, the tuned GB300 delivers about 1.93 times as much. OpenAI puts the GB300 advantage above 300 tokens per second per user. The nearby samples illustrate the reversal without identifying the exact crossing point.

![OpenAI says it is training its next models to write kernels for MI455X and Vera Rubin](imgs/gpt-ada-kimi-gpu-cost/03-next-kernels.png)

*Source: QbitAI’s excerpt from the [Voyager announcement](https://openai.com/index/voyager/). Where will Rubin’s curve land after comparable tuning?*

## How can software get more out of the same GPU?

The work happened at two levels. A GPU kernel is a program that executes part of the computation on the device. Imagine one operation writing an intermediate result to device memory and the next reading it straight back. When the operations can be fused, the round trip may disappear. Then there’s scheduling across GPUs. While one device is waiting for data from another, is there independent work ready to run?

Those are examples of [common GPU optimization techniques](https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/index.html). OpenAI confirms that agents ran parallel experiments, rewrote kernels and changed multi-GPU scheduling. Its announcement doesn’t itemize the savings from each change. It also reports a throughput improvement of over 30% at comparable latency for GPT-6.3 Astra in Codex. That was a different service. You can’t multiply it into Kimi’s 3.6× figure.

![Estimated RISC-V throughput relative to the reference core for designs by GPT-Ada and two Astra models](imgs/gpt-ada-kimi-gpu-cost/05-risc-v.png)

*Source: [OpenAI’s chip design experiment](https://openai.com/index/voyager/) via QbitAI. Different chart, different units.*

The same story mentions a 5× improvement. That figure concerns a 64-bit out-of-order RISC-V CPU core designed by GPT-Ada. For designs that passed, the team multiplied simulated instructions per cycle by estimated clock speed and compared average throughput with a reference core. Linux booted in simulation too. This is evidence about designing hardware, not another discount on today’s GPUs.

## Which cost should NVIDIA worry about?

I think the first cost likely to fall is **what a customer spends to give a second supplier a serious trial**. Even with a great quote on hardware, a small team might never have found the engineering time to retune its model. If agents can get that work done before procurement closes, the challenger can walk into negotiations with results on the buyer’s own workload.

The same tools can extend the economic life of NVIDIA racks already in service. For a team running GB300, tuning its current deployment may be a better first move than switching vendors. Both effects can coexist.

In [our earlier Voyager piece](../2026-12-21/2026-12-21-openai-voyager-gpt-ada-en.md), we asked whether another developer could pick up a game prototype the next morning. For GPUs, I’d wait for the next Kimi update. Give both platforms equal tuning time, engineering resources and compute budgets. Hold output quality, time to first token and streaming speed fixed. Record days to get back into production and total cost per thousand accepted tasks.

**One win earns another trial. If the alternative platform still ships on time and costs less after three model upgrades and a change of engineers, the buyer has gained a real choice.**
