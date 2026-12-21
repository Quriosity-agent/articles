---
source: https://x.com/willdepue/status/2134647683453231145
canonical: https://singularity-index.org/
date: 2026-12-20
---

# The Singularity Index Hit 100. Why Hasn’t Productivity Doubled?

[中文](2026-12-20-singularity-index.md) · December 20, 2026 · [Will DePue’s announcement](https://x.com/willdepue/status/2134647683453231145) · [Singularity Index](https://singularity-index.org/)

A breakthrough next year could knock today’s Singularity Index reading down from 100 to 90, even if nobody revised a single observation from today.

I opened Will DePue’s personal project and clicked the black line on the homepage. November 2026: 100.0 points, with 15 of 21 indicators reporting. The explanation behind that number changes how to read the entire chart. **A score of 100 marks the highest point in the history of the series. The scale has no defined threshold for the arrival of a technological singularity.**

![Will DePue’s homepage screenshot, with the composite line above charts of code pushes, chip sales and Wikipedia traffic](imgs/singularity-index/post.jpg)

*Source: [DePue’s launch post](https://x.com/willdepue/status/2134647683453231145). The charts below are December 20 snapshots. Subsequent updates can change historical scores.*

That distinction brought me back to a question I keep hearing. AI can write software, work on mathematical proofs and generate video. Why does everyone at the office still seem just as busy? One of the best things about this site is that it keeps the charts that barely move alongside the ones that shoot up.

## A score that can rewrite its own history

[DePue describes the singularity](https://singularity-index.org/about.html) as a long-running process. His indicators span several stages. Data center power capacity measures an input. A benchmark measures a capability. The share of businesses paying for AI tells us about adoption. Visits to public websites leave traces of changes in habits.

How do those units fit on one axis? According to the [index methodology](https://singularity-index.org/?collection=index), each series goes through two rounds of exponential smoothing, each with a three-month half-life. The site then scales each against its own smoothed historical range. Some directions are reversed. Lower costs for a given score, fewer Wikipedia views and fewer Stack Overflow questions all push the index up.

For each month, the site averages changes across indicators present in both that month and the previous one. It accumulates those changes, smooths the result once more, and maps the historical low and high to zero and 100. Quarterly figures enter at quarter-end and count for three months. Provisional readings stay outside the calculation until their periods close.

![Expanded methodology showing the November score of 100 and 15 of 21 indicators reporting](imgs/singularity-index/method.png)

Take just the final scaling step. Suppose the underlying line ranges from 20 to 80. Today’s 80 scores 100. If tomorrow sets a new high of 90, today’s 80 becomes 85.7 on the revised scale. The actual formula can also rescale the inputs. To preserve what a reader saw on a particular date, keep a snapshot along with the number.

The choice of direction matters even more. A programmer might skip posting a question because an assistant gave a correct answer in seconds. Or the conversation might simply have moved to a private chat. **The public question count can tell us a post went missing. It cannot tell us how well the problem was solved.**

## Three readings from the same quarter

The GitHub panel ends in the second quarter. The productivity panel reaches the third. To remove one mismatch, I took the second quarter for all three series and compared it with the same quarter a year earlier.

| Indicator | Q2 2025 | Q2 2026 | Year over year |
|---|---:|---:|---:|
| Public GitHub pushes worldwide | 209,236,125 | 407,605,336 | +94.8% |
| Stack Overflow questions posted in the quarter and still visible when counted | 28,777 | 6,005 | −79.1% |
| US nonfarm business real output per hour (2017 = 100) | 118.160 | 120.862 | +2.3% |

I summed the economy rows in [GitHub Innovation Graph’s CSV](https://github.com/github/innovationgraph/blob/main/data/git_pushes.csv), excluding the EU aggregate to avoid counting member countries twice. The totals match DePue’s. The question counts come from [the dashboard](https://singularity-index.org/) and reflect moderation and deletions. Productivity uses the [Bureau of Labor Statistics OPHNFB series](https://fred.stlouisfed.org/series/OPHNFB).

![Worldwide public GitHub pushes reach about 408 million in Q2 2026](imgs/singularity-index/pushes.png)

One push can fix a typo or deliver two weeks of work. Suppose a team used to bundle ten fixes into a single Friday push. Now ten agents each push one fix. Activity rises tenfold. Customers still get ten fixes. On the other hand, if separate deliveries save a customer four days of waiting, counting pushes misses that benefit too.

![US nonfarm business productivity, with the latest reading up 2.4 percent year over year in Q3 2026](imgs/singularity-index/productivity.png)

Subtracting 2.3% from 94.8% tells us nothing about time lost to code review. One series covers public code activity around the world; the other measures output across US industries per hour worked. There is an easier distinction to miss. **US labor productivity has a chart on the site but no seat among the 21 inputs to the headline index.** The black line could reach a new high in a quarter when productivity went nowhere.

## Why the math charts say three, four and one

DePue launched the site by quoting [a math repository update](https://x.com/danintheory/status/2134458685774876774). Open the Millennium Prize panel and the December 19 reading is four of seven problems with a public proof claim covering the full prize question. Open the November index breakdown and the count is three. A dashed line sits at one.

![Four Millennium problems with recorded claims, alongside one formal Clay award](imgs/singularity-index/math.png)

By November the site had counted Poincaré, Navier–Stokes and the Riemann hypothesis. On December 19, [OpenAI released its BSD rank preprint](https://github.com/openai/math/blob/main/history.md#december-19-2026). The individual chart gained an open circle. December was still in progress, so the latest closed month remained November. The dashed line tracks [Clay Mathematics Institute awards](https://www.claymath.org/millennium-problems/). Only Poincaré had one at the time of this snapshot.

In [our piece on the BSD preprint](../2026-12-19/2026-12-19-openai-bsd-rank-en.md), the question was whether the proof would withstand independent checks. Here the question is when the curator first recorded a claim covering the whole problem. Even a second, independent proof of the same problem would not raise the count. Dividing four by seven and declaring that AI has solved 57% of the Millennium problems would turn claims into verdicts and give AI credit for a human achievement that predates this wave of models.

## The chart I’d put on the office wall

I’d keep the [What stayed flat?](https://singularity-index.org/?collection=nulls) page handy. In its [downloadable annual comparisons](https://singularity-index.org/nulls.csv), eight of 30 measures stayed within the author’s tolerances around a 2022 baseline. Twelve showed larger changes and ten gave mixed evidence. This is a curated set of comparisons, not a representative sample of the economy.

One row stood out. Average weekly paid hours per employee in US professional and business services went from 36.67 in 2022 to 36.65 in 2026, using twelve-month averages ending in September. The unrounded figures differ by about a minute per week. [The survey](https://fred.stlouisfed.org/series/AWHAEPBS) measures paid hours. It cannot tell whether someone used two hours saved on drafting to take a second client or spent both hours reviewing machine-generated work.

For a film team, I’d keep a shorter table. Match shots for difficulty, hold the acceptance criteria fixed, and track seconds generated, seconds in the final cut and total human hours from brief to final review. Suppose ten hours used to yield 100 generated seconds, of which 20 survived. The same ten hours now yield 1,000 seconds, of which 30 survive. Generation rose tenfold. **Finished footage per human hour went from two seconds to three, a 50% gain.** To find out whether the work got better, I’d ask viewers to compare cuts without telling them how either was made.

The index gives me a reason to check the site regularly. I’d use the black line to find where to look next. To work out whose time AI saved and where that time went, I’d go back to the team’s delivery and rework records.
