---
source: https://x.com/RyanGreenblatt/status/2135506015869432280
report: https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/
date: 2026-12-22
---

# Can Model 7 Disprove a Conjecture Without Scratch Work? A Nine-Vertex Test

[中文](2026-12-22-model-7-short-proofs.md) · December 22, 2026 · [Ryan Greenblatt’s post](https://x.com/RyanGreenblatt/status/2135506015869432280)

Draw three separate triangles. Now rearrange the same nine dots into a square and a pentagon. Every dot still has two neighbors. Which drawing takes longer to light up in a random game?

I worked out the expectations. The square and pentagon cost an extra **0.294208415 moves** on average. You could play a few rounds and never notice. The gap is enough to overturn a conjecture.

In [a thread about Model 7](https://x.com/RyanGreenblatt/status/2135506013218627865), Ryan Greenblatt reports that the internal model could refute Alon’s graph coupon-collector conjecture with a tight character limit and no separate chain of thought. The picture he posted shows a different problem, about a knot. What connects them is the distance between checking a counterexample and thinking of one in the first place.

## Where the square loses time

Start with all the dots dark. Each turn, pick a dot uniformly at random, even if it’s already lit. If it has any dark neighbors, choose one of those uniformly and light it. Otherwise the turn is wasted. Stop when every dot is lit.

Fix the number of dots and the number of neighbors each has. Alon conjectured that whenever you can partition the dots into isolated groups with every pair in a group connected, that arrangement takes the longest on average. With two neighbors apiece, those groups are triangles.

Suppose only two dots are still dark, at opposite corners of the square. They depend on **the same two neighbors**. Seven of the nine possible draws do nothing. The expected wait for the next light is 9/2 turns. Put the two remaining dark dots in separate triangles instead and four draws can help. The wait drops to 9/4.

That explains how a square can stall. To compare entire games we also need to account for how often each position occurs.

| Arrangement | Exact expected turns to finish | Approximation |
| --- | ---: | ---: |
| Three triangles | 11167019 / 705600 | 15.826274 |
| A square and a pentagon | 1083500084269 / 67212633600 | 16.120483 |

The example comes from [Xingchao Deng and Guoqing Wang, page 9, equation (21)](https://arxiv.org/pdf/2611.11345#page=9). The numbers are my calculation. METR didn’t reproduce Model 7’s answer to the graph problem in this section, so we don’t know whether it picked these particular graphs.

The [reproduction script](model-7-short-proofs/check_cycles.py) uses only the Python standard library. Nine lights give at most 512 states. If k draws can light a new dot, it takes 9/k turns on average to make progress. Add the expected turns left in each possible next state, weighted by its probability conditional on progress. Starting from zero turns at the all-lit state gives the exact answer in fractions. The script also checks both twelve-vertex values published in the paper.

## Why even numbers suffice to disprove a claim about every knot

![Greenblatt’s screenshot of the model’s answer, starting with a cable of a connected sum of twenty figure-eight knots](imgs/model-7-short-proofs/greenblatt.jpg)

*The blue text is Model 7’s submitted proof. It commits to a construction in the first line.*

There are two measurements to compare. For the geometric one, remove a knot from the surrounding space and sum the volumes of the hyperbolic pieces that remain. For the algebraic one, take a sequence of evaluations of the colored Jones polynomial indexed by an integer N. The all-knot volume conjecture says that after a particular normalization, the sequence converges to the geometric volume.

Model 7 joined twenty figure-eight knots end to end, then wound a cable around the resulting knot. Twenty copies give the argument room to spare:

- On the geometric side, the volumes add up to **more than 40**.
- On the algebraic side, the model considers only even N. It bounds the absolute value of the polynomial evaluation by a polynomial in N times 16 to the power N. Take the logarithm and multiply by 2π/N. The polynomial factor contributes a term that tends to zero. The upper limit is at most **2π ln 16, about 17.42**.

If the whole sequence converged to a number above 40, the even terms would have to converge there too. An eventual ceiling of 18 rules that out. Most of the work in the screenshot goes into establishing the bound.

[Haibin Hang’s preprint](https://arxiv.org/abs/2611.09063) gets a counterexample from just two figure-eight knots and gives finer results for different subsequences. Both arguments rely on cable knots. A counterexample to the **all-knot** version does not refute the original conjecture restricted to hyperbolic knots.

## What were those 80,000 to 125,000 tokens worth?

[METR reports](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/) that Mythos 5.2 and Model 4 used roughly 80,000 to 125,000 reasoning tokens on the knot problem. Model 7 could usually find a counterexample without a separate scratchpad. That’s an impressive comparison, but it doesn’t come with an itemized bill.

Footnote 22 says the researchers placed a large number of filler tokens before Model 7’s answer, including in the examples they presented. Those positions don’t spell out a plan like “try two copies, then twenty.” Processing them still takes computation. The report doesn’t give total compute, latency or cost at matched success rates for this problem. Answer length alone can’t tell us the savings.

The dates also matter. The two preprints were submitted on November 6 and 8. Greenblatt posted on December 22. METR deliberately selected formerly open problems with short solutions. Footnote 26 describes checks for exposure during pretraining or reinforcement learning and signs of memorization, especially for these examples. Related problems in training were harder to rule out. The evaluation establishes neither priority of discovery nor a success rate on arbitrary open problems.

I’d split the next test into two rounds. First give the model both drawings and ask which game takes longer. Then, in a fresh context, give it only the conjecture and ask for a graph. Use the same program to check the results and report first-try accuracy and total cost per valid counterexample. The interesting question is whether the model thinks of those two dark corners when nobody tells it to draw a square.

Related: [Where did the 3.5-year estimate for Model 7 come from?](../2026-12-23/2026-12-23-metr-model-7-no-cot-en.md)
