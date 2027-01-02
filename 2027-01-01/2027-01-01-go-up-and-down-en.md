---
source: https://wenhaochai.com/blogs/go-up-and-down.html
experiments: https://wenhaochai.com/exps/agz9.html
project: https://github.com/wenhaochai/go-up-and-down
revision: 1f0ec4937e502e3ccbb6c622d309e39b6e404e90
date: 2027-01-01
---

# Six Searches per Move: How a Go Engine Cut Training Compute by a Factor of 105,600

[中文](2027-01-01-go-up-and-down.md) · [Wenhao Chai's post](https://wenhaochai.com/blogs/go-up-and-down.html) · [Experiment log](https://wenhaochai.com/exps/agz9.html) · [Play the networks](https://wenhaochai.com/blogs/go-up-and-down.html#play) · [Recalculate the ratios](sources/go-up-and-down/audit.py)

Where should Black play? A Go program spends three of its six simulations on A, two on B and one on C. Train a student to copy the visit counts and A gets half the credit.

Now look at what the program learned from those visits. It puts Black's chances of winning at 28% after A and 40% after B. The program spent most of its time on A and came away with a reason to avoid it. Given 128 simulations, it picks B.

![A got the most visits, B had the highest estimated win rate, and a deeper search chose B](imgs/go-up-and-down/target.jpg)

*Source: [Wenhao Chai, Figure 5](https://wenhaochai.com/blogs/go-up-and-down.html). The 40% at the top is an estimated chance of winning after B. The 56% below is how much probability the student should assign to playing B.*

That distinction is the most useful idea in *GO Up and Down*. **Where a search spent its time and how it changed its mind are different signals.** Teach the second one well enough and even a shallow search has something to offer. That leaves money in the budget for another game.

## Which AlphaGo is in the denominator?

Chai adapted the [AlphaGo Zero training method](https://www.nature.com/articles/nature24270) to a 9×9 board. Starting with random weights and no human games, a network with 20 residual blocks and 256 channels played roughly a million games against itself, with 400 simulations per move. Checkpoint 38 became the target to beat. This was a small-board reproduction, not the full-size system that played professional Go.

| 9×9 experiment | Reproduction | New recipe |
|---|---:|---:|
| Network parameters as reported | About 24 million | 635,000, plus tables and input embeddings |
| Fresh simulations per move in self-play | 400 | 6 |
| Simulations per move in the comparison games | 64 | 64 |
| Compute for one training run | 6.55 × 10¹⁹ FLOPs | About 6.20 × 10¹⁴ FLOPs |
| Reported GPU use | About 96 H100-hours | About 0.3 H100-hours |

Dividing the [published counts](https://github.com/wenhaochai/go-up-and-down/blob/1f0ec4937e502e3ccbb6c622d309e39b6e404e90/data/headline.json) gives **105,647**, consistent with the headline's rounded 105,600. Rent those H100s at the same hourly rate, though, and the rough ratio is **320**, for reasons I'll get to below. The new run took 18 minutes on one card; the old run used eight cards, so its total GPU-hours aren't elapsed hours either. FLOPs alone tell us little about how well either program kept its hardware busy. The more than 5,000 experimental runs spent finding the recipe are a separate expense.

![Training compute versus 9×9 strength for the new recipe in black and the reproduction in white](imgs/go-up-and-down/9x9.jpg)

*Source: [project's 9×9 chart](https://github.com/wenhaochai/go-up-and-down/blob/1f0ec4937e502e3ccbb6c622d309e39b6e404e90/figures/9x9.jpg). Read horizontally at one strength to get the ratio.*

Did the new networks catch up? The [match log](https://wenhaochai.com/exps/agz9.html) offers two ways to check. Eight independently seeded runs won 2,142 of 4,096 games against checkpoint 38, or **52.3%**. Against a common opponent, a 9×9 KataGo network playing its preferred move without search, the new networks won 14.4% and checkpoint 38 won 15.7%. The scoring rule at the first pass affected that comparison. The evidence supports comparable strength on a much smaller budget. It makes a weak case for consistent superiority.

## Why did four times as much search cost 59 Elo?

Give a player 24 simulations instead of six and it might find a better move. Give a *training run* a fixed budget and those extra simulations come at the expense of other positions. Which player will be stronger when the money runs out?

Two settings in the [training configuration](https://github.com/wenhaochai/go-up-and-down/blob/1f0ec4937e502e3ccbb6c622d309e39b6e404e90/runs/flags/9x9-6.2e14-16x16.txt) help explain why `--sims 6` worked:

- **Keep the subtree.** When the game follows a line the program already explored, the next move inherits some analysis. Six is the number of new simulations.
- **Revise the policy using move values.** The [target function](https://github.com/wenhaochai/go-up-and-down/blob/1f0ec4937e502e3ccbb6c622d309e39b6e404e90/src/agz.py#L2391-L2409) starts with the network's preferences and adjusts them according to each move's estimated value, Q, relative to a baseline. In the opening example, A gets 7% of the new target instead of 50% by visits. B gets 56% instead of 33%. Some probability stays with untried moves. Two visits hardly settle the matter.

Chai's group held the budget at 6.2 × 10¹⁴ FLOPs, reversed one change at a time and averaged four runs per condition. Raising the number of simulations to 24 cost 59 Elo. Rebuilding the tree at every move cost 44. Reverting to visit counts as the policy target cost **333**.

![The two largest losses came from removing opening diversity and reverting to visit counts](imgs/go-up-and-down/parts.jpg)

*Source: [Figure 4 in the post](https://wenhaochai.com/blogs/go-up-and-down.html). Longer bars mean more strength lost. The effects don't add up independently.*

The biggest loss had little to do with the network. A player that keeps facing itself can get very good at steering games into a familiar opening. Chai randomized the first few moves and started half the games from positions reached partway through other games. Removing both devices cost **373 Elo**. Removing just the midgame branches cost about 10, and just the random starts about 250. Branches matter much more when the opening is predictable.

The other savings came from cheaper evaluations. A four-layer network handled the nearly random early games, then grew to eight layers and finally sixteen. Each intersection uses one expert out of eight. Most layers look only at nearby stones. Chai estimates roughly 160 times fewer forward-pass equivalents over the run and about 670 times less work per pass. Both numbers are approximate. The headline parameter count also leaves out about 3.55 million numbers in lookup tables and input embeddings. Don't use 635,000 to estimate the storage bill.

## Why did GPU time fall only 320-fold?

Divide each FLOP count by its GPU time. The reproduction averaged about 190 trillion operations per second on each H100. The new run managed about 0.57 trillion. **Each card did roughly 330 times less arithmetic per second**, and 105,647 divided by 330 leaves 320.

Those averages include the time a card spent waiting. To see why it waited, look at how much work self-play handed it at once:

| Self-play, per H100 | Reproduction | New recipe |
|---|---:|---:|
| Games in play | 16,384 ÷ 8 = 2,048 | 256 |
| Evaluating one position | About 3.8 billion FLOPs | About 5.7 million FLOPs |
| One batch | About 7.8 trillion FLOPs | About 1.5 billion FLOPs |

A batch carries about 5,300 times less arithmetic, but the routine around it is still there. For every simulation, the program walks the tree, plays the move, removes captured stones, evaluates the batch and writes the results back. [Only then can it choose where to search next](https://github.com/wenhaochai/go-up-and-down/blob/1f0ec4937e502e3ccbb6c622d309e39b6e404e90/src/agz.py#L2641-L2779). [Chai's FLOP ledger](https://github.com/wenhaochai/go-up-and-down/blob/1f0ec4937e502e3ccbb6c622d309e39b6e404e90/src/calib/train.py#L288-L297) counts the arithmetic of running and training the network. The walking, the captures and the waiting aren't in it. NVIDIA's [performance guide](https://docs.nvidia.com/deeplearning/performance/dl-performance-gpu-background/) describes the result: without enough parallel work, a GPU is underused and latency sets the pace.

The card had capacity to spare. [Another 9×9 run](https://github.com/wenhaochai/go-up-and-down/blob/1f0ec4937e502e3ccbb6c622d309e39b6e404e90/runs/flags/9x9-3e16-24x64.txt) also used one H100, 256 games and six simulations per move, but enlarged the network from 16 layers of width 16 to 24 layers of width 64. Going by the [time noted in the script](https://github.com/wenhaochai/go-up-and-down/blob/1f0ec4937e502e3ccbb6c622d309e39b6e404e90/runs/19x19-1e18.sh#L3), the card did more than ten times as much arithmetic per second. The small network [shared its GPU with other runs](https://github.com/wenhaochai/go-up-and-down/blob/1f0ec4937e502e3ccbb6c622d309e39b6e404e90/runs/9x9-6.2e14.sh#L4), so treat that figure, and the 320, as rough.

Why not play more games at once and keep the card busy? Every run starts by filling its boards with games played by an untrained network, so more boards mean more FLOPs spent before learning begins. In [one set of runs with a budget of 10¹⁷ FLOPs](https://wenhaochai.com/exps/agz9.html#h-tf), that step took 24% of the budget with 16,384 boards and 8% with 4,096. This recipe saved arithmetic first, and there is probably GPU time left to save. On an earlier version, [rewriting the GPU kernels](https://wenhaochai.com/exps/agz9.html#h-compute) made training 2.7 times as fast without removing a single FLOP.

Use 105,600 to compare the algorithms and 320 to estimate the rent. I found no timing breakdown in the repository or the experiment log, so I can't say how much of the 330 comes from the tree, memory traffic or waiting.

## How much survives on a 19×19 board?

Accepting a larger board is easier than learning to win on one. With one token per intersection, the input grows from 81 to 361 tokens. The network keeps its position codes for the four lines nearest each edge. New central points share the average code for the old central 3×3 square. Distances beyond eight are treated as eight. That gets a 9×9 player into a 19×19 game, but Chai found its strength eventually stalled. The stronger results below involved further training, with the earlier stages included in the bill.

The comparison also changes. [KataGo had already made self-play considerably cheaper](https://arxiv.org/abs/1902.10565). Both sides now get 600 simulations per move for evaluation. These ratings use the KataGo scale and cannot be compared directly with the small-board Elo numbers.

![The horizontal gap in training compute narrows at higher 19×19 ratings](imgs/go-up-and-down/19x19.jpg)

*Source: [Figure 8 in the post](https://wenhaochai.com/blogs/go-up-and-down.html). The 140× label belongs to the high-budget point on the right.*

I rebuilt the comparison curve from the [published network list](https://github.com/wenhaochai/go-up-and-down/blob/1f0ec4937e502e3ccbb6c622d309e39b6e404e90/data/kata1_networks.tsv). In order of estimated training compute, I kept only networks that set a new rating record. I then interpolated log compute between the two ratings bracketing each target and divided by the new recipe's training budget.

| New budget (FLOPs) | 19×19 Elo | Seeds | Estimated KataGo FLOPs / new budget | Holding the early rate fixed |
|---:|---:|---:|---:|---:|
| 1.1 × 10¹⁶ | 9,771.8 | 2 | 1,016.54× | 1,016.54× |
| 1 × 10¹⁸ | 11,424.8 | 2 | 264.25× | 191.80× |
| 3 × 10¹⁸ | 11,628.4 | 2 | 159.61× | 104.46× |
| 1 × 10¹⁹ | 12,050.5 | 1 | 140.02× | 83.62× |

The last column is my sensitivity check. [Chai's accounting code](https://github.com/wenhaochai/go-up-and-down/blob/1f0ec4937e502e3ccbb6c622d309e39b6e404e90/eval/katago_flops.py) charges KataGo 900 network evaluations per recorded self-play row for the first 70 million rows and 1,600 thereafter. Each row carries a share of cheaper moves that never made it into the training set. I kept the rate at 900 throughout, leaving the ratings, update costs and board padding alone. **83.62× is a counterfactual**, not a measured correction. It doesn't tell us what strength KataGo would have reached with less search. It shows how much the headline depends on one assumption about historical costs.

The [audit script](sources/go-up-and-down/audit.py) reads data from a pinned revision. I didn't retrain the networks or replay the matches. As the [repository notes](https://github.com/wenhaochai/go-up-and-down/blob/1f0ec4937e502e3ccbb6c622d309e39b6e404e90/README.md#limits), it lacks checkpoint 38 and the original 9×9 evaluation setup, and the published code differs from versions used in the runs. The highest 19×19 budget has just one seed. What we can verify here is the arithmetic.

## Where I'd spend the next GPU-hour

[In our previous Go experiment write-up](../2026-12-26/2026-12-26-code-beats-its-author-en.md), the choice was between asking a language model to play a move and asking it to write a search program. Now suppose agents can propose hundreds of edits to that program overnight. Which ones deserve another day of training?

I'd screen them on 9×9 at equal cost, then periodically send both the winners **and a random sample of the losers** to 19×19 with fresh seeds and openings. Retesting only winners leaves you blind to ideas that start paying off only when the network gets bigger.

There's already a warning in the curves. As the 19×19 budget rose, the cost advantage per forward pass shrank from about 23× to 3×. The advantage of doing less search persisted. I'd put the next GPU-hour into extracting more information from each search. That helped the small network notice B, and it doesn't require the network to stay small.
