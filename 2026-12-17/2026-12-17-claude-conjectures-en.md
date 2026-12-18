# Claude Conjectures: Why Four Out of 270 Is the Wrong Calculation

[中文](2026-12-17-claude-conjectures.md) · [Anthropic announcement](https://www.anthropic.com/conjectures) · [Technical report](https://www.anthropic.com/document/scaling-agentic-discovery-reveals-anomalous-biological-phenomena) · [Public catalog](https://conjectures.claude.com/) · December 17, 2026

A Claude agent was wrapping up a search for salt-gland genes in sharks when it noticed a group of genes unusually active in the nose. That detour led to an old puzzle. Sharks have a keen sense of smell. Why do surveys of the familiar families of smell receptors turn up so few genes?

Perhaps the surveys missed an entire family.

The lead now has [an entry in Claude Conjectures](https://conjectures.claude.com/genome-gazing/22), Anthropic's public catalog. Two details in its first figure deserve to be read together: a striking percentage and a row of receptors drawn in dashed lines.

## Read the dashed line first

![The catalog distinguishes observations of genes and RNA from the proposed role of receptors, drawn in dashed lines](imgs/claude-conjectures/shark.png)

*Source: Claude Conjectures, [shark olfaction, Figure 1](https://conjectures.claude.com/genome-gazing/22). The key at the top right separates what researchers observed from what they propose.*

The team compared RNA transcripts from two groups of genes. One group encodes classical smell receptors. The other resembles a receptor called GPR139. In samples containing nose tissue from four shark species, the latter family accounted for **92% to 98% of the two groups' combined transcripts**. The figure was about 97% in a fifth species.

Drop the words “two groups” and the meaning changes. This is no measure of how much of a shark's sense of smell the family accounts for. The catalog caption notes that including another potentially relevant group, MS4A-like genes, can bring the share below half.

There's another gap. Abundant RNA in nose tissue doesn't establish that the corresponding proteins sit on olfactory neurons, much less that they respond to odors. Hence the dashed outlines around the most interesting objects in the diagram. When I checked, the entry listed the University of Chicago as testing the idea.

**The contribution here is a specific candidate answer to a longstanding question.** The catalog also marks the weakest step in the argument.

## How 2.3 million leads became 270 conjectures

![Figure 1a tracks recording, ranking, human review, selection and testing](imgs/claude-conjectures/review.png)

*Source: Yoon et al., [Figure 1a](https://www.anthropic.com/document/scaling-agentic-discovery-reveals-anomalous-biological-phenomena#page=5). The final column counts four cases with reported experimental support. It doesn't report a survey of the preceding column.*

The announcement mentions tens of thousands of candidate discoveries. The abstract of the accompanying report mentions millions of leads. The results and methods sections show how much judgment separates the two counts.

| Count | What the team counted |
|---|---|
| About 2.3 million | Estimated distinct leads across three search campaigns, allowing for duplicates |
| About 331,000 | Promising leads passed to other agents for further review |
| About 60,000 | Leads agents posted to a forum for scientists to see |
| About 2,000 | Leads that drew a reply, link or reaction from a person, which need not mean a full review |
| About 690 | Highly ranked leads reviewed by 17 scientists |
| 270 | Conjectures the team selected for this study |

One of the most consequential human contributions was **making the claims smaller**. Consider the difference between explaining shark olfaction and proposing that a neglected group of genes might encode a major family of smell receptors. The narrower claim tells the next researcher exactly what remains uncertain.

The technical report describes four conjectures as experimentally verified. The announcement more cautiously describes preliminary support. Neither presents the outcome of a uniform test on a random sample of the 270. We can't count the other 266 as failures or treat the four highlighted cases as representative. **Four divided by 270 describes the share with reported support in this study. It doesn't estimate the probability that Claude is right.**

## What did 50× and 99.7% measure?

![The first eight panels of Figure 4 compare lead counts, ratings and team size](imgs/claude-conjectures/benchmark.png)

*Source: [Technical report, Figure 4a–h](https://www.anthropic.com/document/scaling-agentic-discovery-reveals-anomalous-biological-phenomena#page=13). The five-point scale appears at the top right. Panel g counts highly rated leads per billion tokens.*

**The roughly 50-fold gain was in highly rated leads per token.** In controlled comparisons, teams of different sizes worked for 24 hours without human guidance. Across six models, the yield of high-scoring leads per token rose by about a factor of 50. A model graded the leads without knowing which model submitted them. It assumed the strongest claim justified by the observations was true, then rated its significance for biology or its usefulness as a tool. Scores of four or five counted as high.

A conjecture that would rewrite a textbook if true could earn top marks and later turn out to be wrong. The metric also leaves out the cost of finding out.

**The 99.7% figure measured whether a model could reconstruct a central claim given the evidence.** For each of the 270 selected conjectures, researchers supplied relevant material with identifying details such as species names removed. Each model had 20 attempts per case. Another model graded the responses. The report's Model 7 stated the central claim in 99.7% of attempts. When the team withheld data and tools, it recovered the main claim of just one conjecture.

That contrast suggests the supplied material mattered. Drawing an inference from a prepared evidence packet is a different challenge from noticing a shark's nose in a sea of data. Neither provides independent experimental confirmation.

## What will $100 million buy?

Anthropic announced up to **$100 million** in grants. Under [section 5 of the program terms](https://conjectures.claude.com/grant-terms), selected institutions are eligible for an initial $120,000 in cash, including up to $20,000 for indirect costs. In supported regions there is a further $100,000 in Claude credits. A lab can't spend the entire $220,000 as cash.

The part I'll be watching is in the [publication arrangements](https://www.anthropic.com/conjectures#how-to-apply). Labs control what they publish. Anthropic asks them to share results within six months, even when those results don't support the conjecture.

Six months from now, I'd look for three counts: how many conjectures a lab has taken up, how many have public results, and how those results divide among support, contradiction and uncertainty. Then I'd go back to the shark diagram. **If researchers have erased that row of dashed receptors and can tell us why, the money will still have bought knowledge.**
