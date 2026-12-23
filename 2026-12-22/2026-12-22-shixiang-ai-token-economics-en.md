---
source: https://x.com/Lyangminn/status/2135295943268610147
reprint: https://www.wangssgh.com/news/LEPD761L0534B9EW
date: 2026-12-22
---

# If AI Stops Showing Its Work, Who Pays? Three Calculations Behind the Shixiang Notes

[中文](2026-12-22-shixiang-ai-token-economics.md) · December 22, 2026 · [Liam Liang’s post](https://x.com/Lyangminn/status/2135295943268610147)

Yesterday a 500-token answer cost 7.8 cents. Today it costs 2.4 cents. That sounds like a price cut of almost 70%. But if all you know is that the interface stopped showing the reasoning, today's bill could still be 7.8 cents.

Liam Liang distilled a set of AI discussion notes attributed to Shixiang into 11 claims. One deserves a closer look. What happens to a company that charges by the token if its models can do more of their reasoning internally, generating fewer tokens while consuming roughly as much compute?

I checked the five screenshots against [a longer circulating version](https://www.wangssgh.com/news/LEPD761L0534B9EW). The images jump from item 2 to item 10, skipping the discussion of inference economics in items 3 through 7. The longer text includes an important qualification: in unfamiliar domains, repeated attempts can actually drive token use up. These are hypotheses worth testing, not audited accounts from a model lab.

## 1. What vanished from the bill?

In [Claude's official pricing example](https://platform.claude.com/docs/en/build-with-claude/thinking/pricing) for Opus 5.5, input costs $4 per million tokens and output costs $20 per million. Reasoning tokens count as output even when the full reasoning is invisible. Start with the documented example and change one thing at a time.

| Same task, three scenarios | Input | Billed reasoning | Final answer | Cost per call |
|---|---:|---:|---:|---:|
| Documented example | 2,000 | 3,000 | 500 | 7.8 cents |
| Hide the reasoning text only | 2,000 | 3,000 | 500 | 7.8 cents |
| Suppose billed reasoning falls by 90% | 2,000 | 300 | 500 | 2.4 cents |

In the first row, input costs 0.8 cents, reasoning costs 6 cents and the answer costs 1 cent. The third row saves about **69%**, but only because the metered quantity actually changed. Developers can check `usage.output_tokens` and its reasoning breakdown instead of counting words on screen.

There is a third possibility. [Research on recurrent depth](https://arxiv.org/abs/2502.05171) shows how a model can run the same block of its network repeatedly without writing a word for every step. Think of a two-line solution that took ten rounds of mental arithmetic. This establishes that computation and text length can vary independently. It does not identify which commercial models use the technique or what they cost to serve.

**The interface tells us what we saw. The invoice tells us what we paid. The hardware tells the provider how much work it did.** The first two alone can't establish a gross margin.

## 2. How many more calls would the provider have to sell?

At 7.8 cents a call, 100 requests bring in $7.80. At 2.4 cents, it takes **325 requests** to bring in the same amount. If variable cost per call stays flat, the same revenue now carries 3.25 times the variable cost. That's the strongest version of the concern in the notes.

Change one assumption and the economics look different. If cost per call falls in the same proportion as price, 325 calls restore the original gross profit in dollars. If a customer also goes from three attempts per completed task to one, the savings exceed what the rate card suggests. No single outcome follows from a smarter model.

Two public datasets illustrate why prices, volume and profit need separate treatment:

- [Vercel's October report](https://vercel.com/blog/ai-gateway-production-index-october-2026) covers September traffic. Compared with the preceding December, the average price per token fell 47% while aggregate spending at published list prices rose to nearly 13 times its earlier level. Even among paying customers active in both months, median spending more than doubled. The gateway itself was growing, and list prices are estimates of what customers paid.
- [Ramp's December report](https://ramp.com/data/ai-index-dec-2026) looks at November spending by US businesses. Spending across model providers rose just 0.6% month over month, with two leading providers moving in opposite directions. Ramp also notes the Thanksgiving slowdown. The sample and time window differ from Vercel's.

A platform can be winning new business just as a cohort of customers is tightening its budgets. Even perfect transaction data from both sources would leave us short of a cost statement from the model providers.

![Second image from the post, on model turnover, enterprise APIs and data policies](imgs/shixiang-ai-token-economics/02-api.jpg)

*Items 10 through 13, in part. The subscription comparison and margin claims are the discussants' estimates.*

## 3. Whose time is the enterprise buying back?

The notes offer a striking comparison: pushed to the limit, a $200 consumer subscription might deliver the equivalent of $10,000 at API list prices. That factor of 50 compares two prices. We can't reproduce it without a matched workload, cache usage, service limits and terms. It says nothing directly about profit margins.

Attributing the entire enterprise premium to zero data retention is also premature. [Consumer training preferences](https://privacy.claude.com/en/articles/10023580-is-my-data-used-for-model-training) and [API retention policies](https://platform.claude.com/docs/en/manage-claude/api-and-data-retention) answer different questions. Can the provider use the data for training? What does it retain after a request, and for how long? Disabling the former doesn't settle the latter. An API buyer still needs to check the specific model, features and contract.

Consider a video localization studio screening subtitles. Give two models the same 100 clips. Here's the comparison I'd ask procurement to run, using illustrative figures:

| 100 clips submitted | Lower-priced model | Higher-priced model |
|---|---:|---:|
| Model bill | $2 | $8 |
| Clips flagged for review | 20 | 5 |
| Review at 3 minutes per clip and $30 per hour | $30 | $7.50 |
| Total, assuming all clips ultimately pass | $32 | $15.50 |

The pricier model needs to save just 12 minutes of labor to cover its extra $6. Here it saves 45. But the studio should also have reviewers blindly inspect a sample of clips each model cleared, including the ones on which they disagree. If the expensive model simply misses more errors, the studio has saved money on precisely the checks it couldn't afford to skip.

That's why I disagree that only adversarial contests and new scientific frontiers can justify buying the best model. In an ordinary production workflow with expensive rework and an independent quality check, a small improvement in accuracy has a buyer. Conversely, if a cheaper model passes the same test, there's no reason to put every clip through the premium one.

## What I'd track in the other forecasts

**Synthetic data can ease a data shortage without easing a chip shortage.** Generating ten candidates and validating each to keep one consumes compute. I'd compare performance on unseen tasks at the same total compute budget, including generation and filtering. Predictions that labs in different countries will fall several generations apart also need a definition of a generation. If AI really accelerates its own development, track the days between a research hypothesis and independent replication.

**Code makes some work easier to check. Physical execution has a different scorecard.** A generated edit timeline can be inspected frame by frame. A robot picking up a wet cup has to contend with friction, slipping and wear. To judge the case for a shortage of dexterous hands, I'd track human interventions per thousand repetitions and downtime after a failure. Likewise, adding variables to a trading simulator cannot substitute for out-of-sample testing under new market conditions.

**A personal agent becomes more valuable when other people can work with it.** The notes put a potential takeoff between the second half of 2027 and 2028. Rather than count rumored devices, I'd watch what happens when my assistant reschedules a shoot. Can yours check cast availability, flag a location conflict and write the agreed time back to both calendars? If every new partner reduces follow-up work for others, that's evidence of a network effect. The device launch window and rumored million-unit inventory in the screenshot remain unconfirmed.

I'd end the monthly report with three columns: **cost per accepted deliverable, weekly deliveries and the share returned after delivery.** If the first falls and the second rises while the third gets worse, check for missed defects. What looks like cheaper intelligence might just be a cost pushed into next month.

## The other four images

The remaining screenshots appear in their original order below. The second image is reproduced above.

![Image 1: pretraining and synthetic data](imgs/shixiang-ai-token-economics/01-training.jpg)

![Image 3: compute constraints and research speed](imgs/shixiang-ai-token-economics/03-compute.jpg)

![Image 4: forecasts for coding, robotics, devices and simulated environments](imgs/shixiang-ai-token-economics/04-forecast.jpg)

![Image 5: personal agents and enterprise collaboration](imgs/shixiang-ai-token-economics/05-agents.jpg)

Further reading: [What no-CoT tests measure](../2026-12-23/2026-12-23-metr-model-7-no-cot-en.md) · [Does sending the messages finish the job?](2026-12-22-jarvis-iphone-case-en.md)
