---
date: 2026-12-26
type: article
---

# AI Can Design a Molecule. What Takes Another 52 Weeks?

[中文](2026-12-26-ai-drug-discovery-clinical-evidence.md) · [Cyrus’s post](https://x.com/cyrusasg/status/2136898139197985198) · [Full X article](https://x.com/i/article/2136676797173407744)

Suppose an AI could tell you by tomorrow morning how tightly an asthma antibody binds its target and how long it might stay in the body. A clinician would still have a question: **Over the next year, do the people who get the antibody actually have fewer attacks than those who get a placebo?**

That is what investigators are waiting to learn in a [phase 3 study of GB-0895](https://clinicaltrials.gov/study/NCT07276724). A second drug developed with AI, rentosertib, also has a 52-week test ahead of it. The two programs treat different diseases, but both have good reasons to pay for a year of observation.

In his December 26 essay, Cyrus argues that drug discovery could improve as labs feed failed experiments back to models and simulations get better at predicting how cells respond. I buy the first argument. On the second, I keep coming back to a question: **If a simulator persuades a company to kill ten programs, who checks whether it killed the best one?**

![Cyrus’s illustration of a small molecule, a folded protein and a cell](imgs/ai-drug-discovery-clinical-evidence/cyrus-cover.jpg)

*Cover illustration from Cyrus’s X article. Molecular structure, cellular response and patient benefit each call for different evidence.*

## What did the 98.4 milliliters measure?

Rentosertib is an investigational small molecule for idiopathic pulmonary fibrosis, a disease in which lung tissue progressively scars. One way to track it is forced vital capacity (FVC), the volume of air a person can force out after a deep breath.

The [phase 2a paper in Nature Medicine](https://www.nature.com/articles/s41591-025-03743-2) reports a 12-week study that randomized 71 people across four arms. Here are the two groups behind the most frequently quoted numbers:

| Arm | Randomized | Mean change in FVC from that arm’s baseline at week 12 | 95% CI for that change |
| --- | ---: | ---: | ---: |
| Highest dose | 18 | +98.4 mL | +10.9 to +185.9 mL |
| Placebo | 17 | −20.3 mL | −116.1 to +75.6 mL |

The other two arms tested different regimens. Subtract the two means above and you get **118.7 mL**. Neither confidence interval in the table describes that between-group difference.

The trial’s primary question concerned safety: what proportion of participants experienced at least one treatment-emergent adverse event? Changes in lung function were secondary outcomes. A promising signal in a small trial gives investigators a reason to keep going. Multiplying a 12-week change by four would tell us little about the effect over a year.

The [phase 3 GENESIS-IPF-3 study](https://clinicaltrials.gov/study/NCT07687459) plans to enroll 320 people. Its primary endpoint is now the **annual rate of FVC decline over 52 weeks**. In a progressive disease, a short-term gain in the amount of air someone can exhale leaves open the question of how much lung function they will lose over time.

## The other 52-week wait is for events

[GB-0895](https://generatebiomedicines.com/news-releases/generatebiomedicines-to-initiate-global-phase-3-studies-of-gb-0895-a-long-acting-anti-tslp-antibody-for-severe-asthma-engineered-with-ai/) is a long-acting antibody engineered with AI. One design goal is to space injections six months apart. Fewer appointments would be welcome, provided the treatment keeps asthma under control between them.

[SOLAIRIA-1](https://clinicaltrials.gov/study/NCT07276724) and [SOLAIRIA-2](https://clinicaltrials.gov/study/NCT07359846) each plan to enroll 786 participants. Investigators will count clinically significant exacerbations over 52 weeks and compare annualized rates between groups. Even a perfect prediction of how long the antibody circulates would leave the question of attacks through the changing seasons unanswered.

As of December 27, 2026, all three phase 3 registry records listed the studies as recruiting, with no results posted. The 52 weeks describe the main observation window for each participant. When the first person starts, the team may still be looking for the last.

## A good number can point the wrong way

The [ILLUMINATE trial](https://pubmed.ncbi.nlm.nih.gov/17984165/) illustrated this problem long before today’s AI systems. It enrolled 15,067 people at high cardiovascular risk. After 12 months, HDL cholesterol, often called “good cholesterol,” had risen 72.1% from baseline in the torcetrapib group. Yet participants in that group had a higher hazard of major cardiovascular events than controls: a hazard ratio of 1.25 (95% CI 1.09 to 1.44). The trial stopped early.

That does not establish that raising HDL caused the harm. It shows how much room there is for other effects of a drug to change the outcome, even when a favored marker moves dramatically in the expected direction.

Now consider the division of labor Cyrus describes. A general-purpose language model reviews papers and weighs evidence. Specialized models predict molecular structures and interactions. Both can do excellent work. If the team then ranks every molecule on one convenient measurement, a smarter search may simply find a clinically disappointing winner faster.

## What a lab learns by keeping the misses

Imagine two labs, each reporting ten active compounds. One tested twenty. The other tested ten thousand. If all we see are the ten names on each list, we cannot even calculate a hit rate, let alone decide whether to trust the model for another round.

In a **lab-in-the-loop** system, measurements change what researchers choose next. A credible negative result, an unreliable reading and a compound nobody tested need distinct entries in the record. Otherwise, the model can mistake yesterday’s lack of interest for evidence that an idea cannot work.

I would reserve some of an automated lab’s budget for an apparently wasteful expense: **auditing a sample of the rejects**. Testing only the top-ranked compounds tells a team how often its picks pan out. It tells the team very little about the promising alternatives left behind. An audit could estimate how much activity the model missed at that stage. It still could not tell us which rejected compounds would have become medicines.

## What would a Blender for cells have to beat?

Move a light in Blender, render a frame and you can see where the shadow falls. A virtual cell can produce an equally convincing table of numbers. Finding out which rows are wrong usually takes another trip to the lab.

A [2025 comparison in Nature Methods](https://www.nature.com/articles/s41592-025-02772-6) set a surprisingly modest bar. On the gene perturbation tasks the researchers evaluated, deep learning models did not consistently beat simple mean or linear predictions. That finding applies to particular datasets and models at a particular time. Its enduring lesson is that many changes are fairly predictable on average. A rare departure from that average may be precisely what changes a drug development decision.

In [our earlier piece on virtual cells](2026-12-26-model-8-biology-en.md), we looked at prediction scores. This time I would like to see the project accounts. Across comparable disease areas and budgets, how much earlier did teams identify dead ends later confirmed as such? How many promising candidates did they miss? Did the savings pay for a serious test of a different explanation for the disease?

The [roughly 90% failure rate](https://pubmed.ncbi.nlm.nih.gov/35865092/) cited by Cyrus is a historical industry estimate for programs entering clinical development. It does not give us odds for today’s AI programs. Even if both drugs succeed, a pair of survivors selected at phase 3 cannot tell us the success rate of the pipeline that produced them.

The advance I would bet on may never make a launch announcement. In year one, a team finds evidence strong enough to stop a program. A few years later, the money it would have spent on a failed trial has given a different idea its first chance in patients.
