---
source: https://x.com/AnthropicAI/status/2135847190467641383
date: 2026-12-23
---

# Seventeen True Theorems About Nothing? Inside a Quantum Topology Library in Lean

[中文](2026-12-23-lean-golden-library.md) · 2026-12-23 · [Original post](https://x.com/AnthropicAI/status/2135847190467641383)

A project alert told mathematician David Jordan that the team's definition of orientation for three-manifolds appeared to admit no examples on any nonempty space. Seventeen major theorems could therefore be vacuously true. Repair the definition or audit it first?

In [his guest essay for Anthropic](https://www.anthropic.com/research/tools-for-a-golden-library), Jordan chose the audit. Could anyone construct an object satisfying the definition as written? The exchange documents a development scare, not a finding that 17 defective results remain in the release.

![Illustration from Jordan's essay showing two arrangements of paper shapes printed with mathematics](imgs/lean-golden-library/cover.jpg)

## How to prove a useless truth

Suppose I define an eligible warehouse as one with strictly positive inventory and exactly zero inventory. I can now prove that every eligible warehouse ships within three minutes. No counterexample exists because no warehouse qualifies. Change the deadline to three seconds and the guarantee still holds.

This is vacuous truth. The Lean kernel can check that a proof follows from the stated assumptions. It has no independent access to the inventory policy I meant to write. A subtler mistake can even leave a coherent definition with genuine examples while silently narrowing the original paper's scope.

Jordan gives a sense of the scale. In his presentation, the final statement of the cobordism hypothesis occupies ten lines. Getting to the point where those lines could be written required 15,661 lines of Lean across 83 modules. Most of what determines the meaning of the claim is off the last screen.

## A search for `sorry` can mislead

I followed the first row of the [results catalog](https://github.com/formal-math-library/quantum-topology/blob/4934c65/pinnacles/results.csv), an entry about braid groups, through three files.

| File | What to inspect |
|---|---|
| [Statements.lean](https://github.com/formal-math-library/quantum-topology/blob/4934c65/library/Canon/Braid/Dehornoy/Statements.lean) | The target declaration deliberately ends in the placeholder `sorry`. |
| [WordProblem.lean](https://github.com/formal-math-library/quantum-topology/blob/4934c65/library/Canon/Braid/Dehornoy/Proofs/WordProblem.lean) | A separate theorem with a `_proved` suffix supplies the proof. |
| [R0001.lean](https://github.com/formal-math-library/quantum-topology/blob/4934c65/library/Check/R0001.lean) | A check takes the type of the target, fits the proof to it and prints the axioms the proof relies on. |

Counting placeholders alone can misclassify a proved result. Conversely, matching types tells us the proof answers the question in the code. We still have to check that someone asked the right question. I inspected these sources, not a local rebuild of the full library.

## Break a definition on purpose

The team assembled examples and deliberately flawed definitions. Drop a clause or swap a convention. The intended definition should pass the tests, while every planted error should fail at least one. If a missing condition goes undetected, what exactly does the suite test?

One eligible warehouse would expose my contradictory inventory policy. But suppose I accidentally require more than 10,000 items in stock. A large warehouse still qualifies. To catch the narrower definition, I need a warehouse with one item left that the original policy would admit. **An example establishes existence. A well-chosen example distinguishes rival interpretations.**

Independent readers also translate formal definitions back into ordinary language for comparison with the literature. When a shared definition changes, results that depend on it need another look. In a large collaboration the most valuable review may be of a single line used by dozens of proofs.

## What the 421 landmarks count

The essay groups the landmarks into 385 theorems and 36 conjecture statements. Its linked [repository snapshot, 4934c65](https://github.com/formal-math-library/quantum-topology/tree/4934c65), classifies them by completion: 380 fully proved, 34 containing unproved conjectures, five where Lean conflicts with the team's reading of a source, and two with other outstanding issues. Those classifications answer different questions. Neither counts 421 new discoveries.

The maintainers say the roughly 77 million lines were built in batches, without one end-to-end build of this exact snapshot. AI handled most audits; mathematicians reviewed portions. The essay also reports 3,916 suspected major or critical discrepancies in a targeted audit of 11 external libraries. Those flags awaited human confirmation and cannot be treated as a random sample.

The next time someone says a result passed Lean, I would ask for the original source, the formal statement and one example that separates the intended definition from a plausible mistake. A proof settles a derivation. Those three artifacts let a reader judge whether it started in the right place.
