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

The first pair is the revealing one. Using unrounded values, 89,600,000 ÷ 33,667,200 ≈ 2.66. Invert the ratio: at these two nearby points, the estimated ownership cost of generating the same number of tokens on GB300 is about **37.6%** of the cost on MI355X. Users see words appear at almost exactly the same speed. The difference is what the provider pays to deliver them.

In the next two pairs the lead changes hands. Near 270 tokens per second, the public Rubin implementation offers more output per dollar. Near 390, the tuned GB300 delivers about 1.93 times as much. OpenAI puts the GB300 advantage above 300 tokens per second per user. The nearby samples illustrate the reversal without identifying the exact crossing point.

![OpenAI says it is training its next models to write kernels for MI455X and Vera Rubin](imgs/gpt-ada-kimi-gpu-cost/03-next-kernels.png)

*Source: QbitAI’s excerpt from the [Voyager announcement](https://openai.com/index/voyager/). Where will Rubin’s curve land after comparable tuning?*

## How can software get more out of the same GPU?

The work happened at two levels. A GPU kernel is a program that executes part of the computation on the device. Imagine one operation writing an intermediate result to device memory and the next reading it straight back. When the operations can be fused, the round trip may disappear. Then there’s scheduling across GPUs. While one device is waiting for data from another, is there independent work ready to run?

Those are examples of [common GPU optimization techniques](https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/index.html). OpenAI confirms that agents ran parallel experiments, rewrote kernels and changed multi-GPU scheduling. Its announcement doesn’t itemize the savings from each change. It also reports a throughput improvement of over 30% at comparable latency for GPT-6.3 Astra in Codex. That was a different service. You can’t multiply it into Kimi’s 3.6× figure.

![Estimated RISC-V throughput relative to the reference core for designs by GPT-Ada and two Astra models](imgs/gpt-ada-kimi-gpu-cost/05-risc-v.png)

*Source: [OpenAI’s chip design experiment](https://openai.com/index/voyager/) via QbitAI. Different chart, different units.*

The same story mentions a 5× improvement. That figure concerns a 64-bit out-of-order RISC-V CPU core designed by GPT-Ada. For designs that passed, the team multiplied simulated instructions per cycle by estimated clock speed and compared average throughput with a reference core. Linux booted in simulation too. This is evidence about designing hardware, not another discount on today’s GPUs.

## If AI can write kernels, what’s left of the CUDA moat?

Imagine moving an inference service to AMD. On Monday, an agent ports the slowest kernel and even gets it to run faster in isolation. On Tuesday, a handful of unusually long requests arrive. Suddenly other users wait a long time for their first token. Which GPU is running out of memory? Which requests got batched together? Is the rest of the system waiting for one slow device?

Much of CUDA’s accumulated advantage shows up on Tuesday. Engineers can call [cuBLAS](https://docs.nvidia.com/cuda/cublas/) for matrix operations and [NCCL](https://developer.nvidia.com/nccl) to exchange and combine data across GPUs. Teams also have tests that reproduce past failures, known combinations of driver and framework versions, and practiced ways to roll back a bad release. AMD has its own [RCCL communication library](https://rocm.docs.amd.com/projects/rccl/en/latest/). What takes time on a new platform is establishing that the pieces work together under different loads and will keep working after the next upgrade.

**AI makes it cheaper to rewrite code. It also gives a team with mature tools more chances to improve its existing stack.** Using the same model on both platforms doesn’t imply equal starting points, equal tuning budgets or that either system reached its hardware limits.

## How can the same AI leave a 2.66× gap?

Break tokens per dollar into **total system tokens per second divided by ownership cost per second**, averaged over the same period. Even if individual users see around 203 tokens per second, the two deployments can serve different numbers of people at once, require different amounts of equipment and assign different costs to that equipment.

Consider a mixture-of-experts model spread across GPUs. A layer sends inputs to different experts and gathers the results. If a few experts receive most of the traffic, or some data has to travel further, the GPUs that finish early may have to wait. An agent can change where experts sit, reduce data movement or overlap transfers with other computation. Work that must wait for data to arrive still depends on the physical links.

It helps to separate the CUDA software stack from the interconnect. [GB300 NVL72](https://www.nvidia.com/en-us/data-center/gb300-nvl72/) uses NVLink and NVSwitch to connect 72 GPUs in a single high-speed domain. The [MI355X platform](https://www.amd.com/en/products/accelerators/instinct/mi350/mi355x/platform.html) in this comparison has 8 GPUs per server with Infinity Fabric inside the node. Servers can also be networked together. For a workload that exchanges a lot of data across devices, the reach of the fast links affects how the scheduler can place work. If the workload already runs efficiently within one server, a larger rack may buy little.

Here’s a **hypothetical example**. Two systems process the same batch. Count only communication delays that can’t overlap with computation.

| Time per batch | System A | System B |
|---|---:|---:|
| Original compute time | 100 ms | 100 ms |
| Unavoidable communication wait | 10 ms | 50 ms |
| Total before tuning | 110 ms | 150 ms |
| Total after a 10× compute speedup with unchanged waits | 20 ms | 60 ms |

Both systems get faster, yet A’s speed advantage grows from about 1.36× to 3×. B used to spend a third of its time waiting for data. Now it spends five-sixths. That’s where I’d look for the next improvement.

**The example shows how a timing gap can widen. It doesn’t explain the observed 2.66× cost ratio.** Isolating the interconnect’s contribution would require concurrency figures, memory bandwidth utilization, communication traces, tuning budgets and cost assumptions for both systems. The published curves can’t tell us that NVLink alone is worth 2.66× or that CUDA accounts for the entire difference.

## Does the 2.66× gap survive MI455X and Vera Rubin?

The two systems behind that 2.66× figure were a 72-GPU rack and an 8-GPU server. In the next procurement round, both vendors can offer a high-speed fabric connecting 72 GPUs. **I wouldn’t carry the old multiplier into a quote for the new generation.**

| Published specification | AMD Helios with MI455X | NVIDIA Vera Rubin NVL72 |
|---|---:|---:|
| GPUs on the rack’s high-speed fabric | 72 | 72 |
| HBM4 per GPU | 432 GB | 288 GB |
| Peak memory bandwidth per GPU | 23.3 TB/s | 19.2 TB/s |
| HBM4 per rack, calculated across 72 GPUs | About 31.1 TB | About 20.7 TB |
| Scale-up interconnect | UALink over Ethernet (UALoE) | Sixth-generation NVLink |
| Peak aggregate scale-up bandwidth | 260 TB/s | 216 TB/s |

Sources: [MI455X specifications](https://www.amd.com/en/products/accelerators/instinct/mi400/mi455x.html), [AMD Helios](https://www.amd.com/en/products/rackscale-solutions/helios.html) and [NVIDIA Vera Rubin NVL72](https://www.nvidia.com/en-us/data-center/vera-rubin-nvl72/). The AMD column uses the 432 GB MI455X. Helios also supports MI450X, which doesn’t have that capacity.

The extra 144 GB per GPU is what catches my eye. Suppose one inference replica needs 300 GB including weights, cache and runtime overhead. It fits on one MI455X. On a single Rubin GPU, the team would need to reduce the footprint, offload some data or split the replica across devices. Avoiding that split could eliminate some communication. But if the replica fits on either GPU, or neither can meet the latency target alone, 50% more memory doesn’t translate directly into 50% more throughput. Peak fabric bandwidth tells us just as little about how long the slowest GPU waits under congestion.

Two published results might look like pieces of a head-to-head test. They answer different questions:

- [AMD’s own test](https://newsroom.amd.com/news/amd-advances-instinct-mi400-series-ai-scientific-computing/) put MI455X at 21,333 tokens per second per GPU on DeepSeek-R1 in an MLPerf Inference Offline configuration. AMD reported up to 30% more throughput than Rubin’s published MLPerf v6.1 result. Offline throughput doesn’t measure tokens per dollar for an interactive service.
- [The vLLM team’s Kimi K3.1 Pro test](https://vllm-project.github.io/2026/12/10/kimi-k31-pro-vera-rubin.html) reported up to 8.08× the per-GPU throughput on Rubin versus GB300 at 238 tokens per second per user. Both ran Dynamo and vLLM. The comparison was between NVIDIA generations, with no MI455X in the test.

[When OpenAI announced Voyager](https://openai.com/index/voyager/), it said it was training its next models to write kernels for both new platforms. At the time of writing, I couldn’t find a public comparison with equivalent AI tuning, the same Kimi traffic and a common cost model.

## How close could the two get with AI tuning?

Start with the break-even price. Hold the model, output quality, time to first token and streaming speed fixed. Set Rubin’s throughput meeting those targets and its total cost of ownership over the same period to 100 each. If Helios delivers 90 at a cost of 90, the two tie on output per dollar. At a cost of 75, **90 ÷ 75 = 1.20. Helios trails by 10% on throughput but leads by 20% on value.** At equal cost, it still trails by 10%. These are illustrative prices, not reported discounts.

Here are my scenarios for the next three to five years, assuming continued AI optimization on both sides and competitive AMD deployment costs. Each row sets NVIDIA’s useful output per dollar for that workload to 100. For inference I count output that meets the service targets. For training I count progress toward the same quality target. The ranges are my judgments, not measurements or statistical confidence intervals. Averaging them won’t give you a market share forecast.

| Workload | AMD value per dollar (NVIDIA = 100) | What could move the result |
|---|---:|---|
| General LLM inference | 90–120 | Batching, equipment prices and utilization |
| Very long contexts | 100–135 | Whether the KV cache stays in GPU memory during generation |
| Large mixture-of-experts inference | 80–120 | Expert load balance and congestion between GPUs |
| Ultra-low-latency inference | 75–110 | Small-batch efficiency and tail latency at peak demand |
| Large distributed training runs | 65–95 | Gradient synchronization, cross-rack traffic and utilization |
| Frontier training at the largest scales | 55–90 | Failures on long runs, checkpointing and recovery costs |

General inference is where I’d bet on a close contest, anywhere from AMD trailing by about 10% to leading by about 20%. I have much less confidence in the numbers at the largest training scales.

## Will training and inference markets diverge over the next three to five years?

**Inference is likely to split by workload.** A provider can send a small share of long-context requests to AMD, keep latency-sensitive traffic on NVIDIA and adjust the mix once the bills come in. At sufficient volume, businesses with stable models and predictable traffic can also consider custom chips. Buyers gain bargaining power even if no supplier wins every workload.

**I expect frontier training to stay concentrated on a few established platforms, with NVIDIA retaining an advantage.** An inference service can send the next independent request to another machine. In synchronous training, many devices may have to wait for the slowest participant to finish a step. A fast fabric inside a 72-GPU rack doesn’t guarantee weeks of steady progress across many racks. I’d raise my estimates in the last two rows if AMD repeatedly reached the same training target at lower cost, including interruptions and recovery.

My bet is that NVIDIA’s advantage will depend less on how many people know CUDA and more on how efficiently the whole installation runs over time. As porting and tuning get cheaper, buyers can pay closer attention to whether HBM feeds the processors fast enough, whether the links keep up, how much work the rack sustains within its power and cooling limits, and how many requests suffer when one device fails. Software still ties those pieces together. More of its value may lie in scheduling and operating the whole system.

That forecast has limits. If future models run efficiently on smaller nodes and exchange far less data, or rivals deliver equally reliable links at lower total cost, large racks will have a harder time commanding the same premium.

I think the first cost likely to fall is **what a customer spends to give a second supplier a serious trial**. Even with a great quote on hardware, a small team might never have found the engineering time to retune its model. If agents can get that work done before procurement closes, the challenger can walk into negotiations with results on the buyer’s own workload.

The same tools can extend the economic life of NVIDIA racks already in service. For a team running GB300, tuning its current deployment may be a better first move than switching vendors. Both effects can coexist.

In [our earlier Voyager piece](../2026-12-21/2026-12-21-openai-voyager-gpt-ada-en.md), we asked whether another developer could pick up a game prototype the next morning. For GPUs, I’d wait for the next Kimi update. Give both platforms equal tuning time, engineering resources and compute budgets. Hold output quality, time to first token and streaming speed fixed. Record days to get back into production and total cost per thousand accepted tasks.

**One win earns another trial. If the alternative platform still ships on time and costs less after three model upgrades and a change of engineers, the buyer has gained a real choice.**
