---
date: 2026-12-26
type: analysis
source: https://www.iea.org/reports/key-questions-on-energy-and-ai/executive-summary
---

# How Much of the World’s Electricity Trains AI? From a 0.2% Estimate to Recursive Self-Improvement

[中文](2026-12-26-ai-training-electricity.md) · December 26, 2026

Suppose one kilowatt-hour out of every 500 generated worldwide goes into training AI. If we gave training ten of those kilowatt-hours, could we build a model ten times as smart?

The multiplication in the middle is the easiest part. The **0.2% starting point is a scenario you can reproduce**, not a reading from a global meter that isolates training. At the other end, we have yet to agree on what “ten times as smart” would measure.

Following that kilowatt-hour does let us answer three narrower questions. How much electricity is there? Can we get it to the chips in time? And can today’s AI help the next generation learn the same skills on less power?

## Where 0.2% comes from

Start with 2025, a year for which we have full-year data. [Our World in Data’s electricity series](https://ourworldindata.org/grapher/electricity-mix?country=~OWID_WRL&metric=generation&source=total) puts global generation at roughly 31,800 TWh. One terawatt-hour is a billion kilowatt-hours. Using electricity generated as the denominator gives slightly different percentages from using electricity delivered to end users.

| 2025 category | Annual electricity | Share of global generation |
|---|---:|---:|
| World generation | ~31,800 TWh | 100% |
| All data centers | ~485 TWh | 1.53% |
| Of which: AI-focused facilities | ~155 TWh | 0.49% |
| Of which: other data centers | ~330 TWh | 1.04% |

The total comes from the [International Energy Agency (IEA)](https://www.iea.org/reports/key-questions-on-energy-and-ai/executive-summary). The split follows [Our World in Data’s reading of the IEA figures](https://ourworldindata.org/how-much-energy-do-data-centers-and-artificial-intelligence-use). These estimates classify facilities. AI-focused sites also power cooling and networking equipment, and conventional facilities can run AI workloads. Crucially, the electricity bill covers both training new models and using existing ones to answer requests.

Moving from those figures to training electricity in 2026 takes three assumptions:

1. **How much electricity does the world generate?** The [IEA’s mid-year outlook](https://www.iea.org/reports/electricity-mid-year-update-2026/executive-summary) forecast 3.6% growth in global electricity demand for 2026. Assume generation grows at a similar rate and round to 33,000 TWh.
2. **How much goes to AI?** The IEA base case puts data centers at about 950 TWh in 2030, with AI-focused facilities at about 465 TWh. A constant compound growth path from 155 in 2025 to 465 in 2030 gives roughly 193 TWh in year one. I use 195 TWh for easy division. This is my interpolation, not an IEA measurement for 2026.
3. **How much goes to training?** [Deloitte forecast](https://www.deloitte.com/us/en/insights/industry/technology/technology-media-and-telecom-predictions/2026/compute-power-ai.html) that inference would account for about two-thirds of AI compute in 2026. Assign the entire remaining third to training. Assume equal energy per unit of compute and allocate facility overhead in the same proportions.

That gives **195 ÷ 3 = 65 TWh, or 65 billion kWh. Divide 65 by 33,000 and the result is about 0.20%.**

Step three is the most fragile. Inference servers may wait for requests. Training chips may wait for data from other chips. Equal amounts of computation need not produce equal electricity bills. If training uses r times as much energy per unit of compute as inference, and compute splits 1 to 2, the training share of electricity is r / (r + 2).

![Holding the compute split constant, training accounts for 0.12%, 0.20% or 0.30% of global generation as the energy ratio moves from 0.5 to 2](imgs/ai-training-electricity/training-en.svg)

*Author’s calculations. Changing just the energy ratio moves training from 39 to 97.5 TWh. These three points are not confidence bounds. Actual consumption could fall outside them. Counting only final pretraining runs of frontier models would cover much less activity.*

## Why a campus can run short when the world has power

A 1 GW generating unit running at full output for all 8,760 hours of a year produces 8.76 TWh. The middle scenario puts global training at the annual equivalent of **7.4 such units running flat out**. That is an energy comparison, not a count of dedicated power stations.

Zoom in on a single site. [Epoch AI’s December 2026 estimates](https://epoch.ai/graphs/largest-ai-data-centers-by-power-capacity) put available IT power capacity at about 1,246 MW for Colossus 2 and 1,037 MW for the Anthropic–Amazon campus in New Carlisle. These figures describe the power that equipment can draw. They tell us neither the annual average load nor the split between training and inference.

A campus drawing an average of 1 GW for 100 days needs 2.4 TWh. A surplus of 2.4 TWh on another continent does nothing for this year’s run if the local substation comes online next year. Getting more chips to cooperate on one model also requires them to exchange data on time. **Powering ten thousand independent jobs worldwide and making one training run ten times faster are different engineering problems.**

## What ten times the electricity buys

Hold global generation at 33,000 TWh and keep chip, facility and software efficiency fixed. Start at 65 TWh.

| Training share of global generation | Annual training electricity | Compute budget relative to today’s scenario |
|---|---:|---:|
| ~0.2% | 65 TWh | 1× |
| 1% | 330 TWh | ~5× |
| 2% | 660 TWh | ~10× |
| 5% | 1,650 TWh | ~25× |
| 10% | 3,300 TWh | ~51× |

Here is a useful reality check. **The 2% row alone requires 660 TWh for training, more than the IEA’s 2030 base case of roughly 465 TWh for all AI-focused facilities.** A small global share tells us little about how quickly we can build ten times the infrastructure.

The alternative is to get more out of each kilowatt-hour. Define effective compute narrowly: how many runs can reach a fixed target in a year, holding the task, data quality and acceptance criteria constant? Consider a hypothetical decade.

| Factor | Assumed gain | What it counts |
|---|---:|---|
| Training electricity | 10× | Annual energy actually delivered to facilities |
| Chip efficiency | 10× | Operations per joule at the same numerical precision |
| System efficiency | 1.5× | Improvement in the useful fraction after power, cooling, communication and idle losses |
| Algorithmic efficiency | 5× | Reaching the same quality with one-fifth as much useful computation |

The product is **750×** only if the gains are independent, do not overlap and can all be realized together. If a hardware benchmark already measures the whole facility, multiplying the same system improvements into it again double-counts them. Even with 750 times the budget, a team might try hundreds of ideas in parallel and keep just one.

I treat 750× as a way to inspect the assumptions. A more informative measure is how many additional useful experiments a team completes this year at the same electricity cost and task difficulty.

## What is missing from recursive self-improvement?

[Google DeepMind reports](https://deepmind.google/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/) that AlphaEvolve, powered by Gemini, improved a matrix computation used to train Gemini. The kernel ran **23% faster**. The full training run took **1% less time**. On a hypothetical 100-day run that would save one day. It does not establish a 1% decrease in the electricity bill. It does show a model helping improve the tools used to train its own family.

A second signal comes from [Anthropic’s internal research](https://www.anthropic.com/research/ai-changing-ai-research). By November 2026, active researchers on its core training teams were launching about six times as many runs per person per week as the 2025 average. Humans still decided whether most agent work went into production. Six runs might eliminate five dead ends, or they might leave a longer queue of results waiting for review. Launch counts alone cannot tell us which.

I would look for three levels of evidence for recursive self-improvement (RSI):

1. **Faster tools.** The current model writes better code that measurably saves time or electricity on the next run.
2. **Shorter research cycles.** Elapsed time from posing a question to independent replication falls, including failed attempts and safety evaluations.
3. **Successors that are better researchers.** Give the new model the same budget and fresh research problems with unknown answers. It produces reproducible improvements faster than its predecessor, and the pattern holds across generations.

That third result would make me substantially revise my expectations. Suppose each round cuts the total cost of reaching the same goal by 10%. After ten rounds, roughly 35% of the original cost remains. But do those rounds take ten months or ten years? Do the first few use up the easy gains? Those questions matter more than the multiplication.

## Three things to watch through 2030

I expect the first large acceleration to come in **how quickly teams can test and discard ideas on a fixed budget**. That could change who can afford frontier research. Electricity use could keep rising, too: halve the cost of an experiment and a team might choose to run three times as many.

I would update that view using three sets of disclosures. Do labs report metered training and inference electricity separately? How many kilowatt-hours and calendar days does it take to reach a fixed capability threshold? How many AI-proposed improvements replicate independently and carry over to the next generation, and can safety evaluations keep up?

If unit costs keep falling but the time to deliver a generation barely moves, I would look for the bottleneck in validation, hardware construction or research judgment. If successive models repeatedly shorten the whole research cycle on fixed resources, that would excite me more than a new giant power plant, even if training still used only a few kilowatt-hours in every thousand generated worldwide.

Related: [Where Is Model 8 Stronger? Watch the Next Training Run](2026-12-26-model-8-en.md)
