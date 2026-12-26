---
date: 2026-12-26
type: article
---

# The Model Won 19% of Its Go Games. How Did Its Code Win 75%?

[中文](2026-12-26-code-beats-its-author.md) · [Jiayi Weng's post](https://x.com/trinkle23897/status/2136741783677829219) · [Full experiment](https://trinkle23897.github.io/beating-neural-nets/#en) · [Recount script](sources/code-beats-its-author/recount.py)

Show a language model a 19×19 Go board and ask for a coordinate on every turn. Against Pachi 500, it won six games out of 32, or about 19%. Now ask the same model to write a program to play in its place.

**The first version won one game out of 512.**

That's the number I'd put back into the headline. It changes the question. How did a program that could barely win a game eventually win 384?

## Getting paid twice for a good move

In his December 24 essay, Jiayi Weng calls the approach heuristic learning. I'll use his labels, 6.3 Astra and 6.2 Astra, for the models that wrote the programs. The ban on neural networks and gradient descent applied to training and running the resulting players. The programmer was itself a neural network.

Imagine a move that bends around an opponent's stone in the upper right. The player ranks it low on its first pass. After exploring a thicket of possible replies, Monte Carlo tree search (MCTS) discovers that the move saves a large area. The first payoff comes when the player makes the right move. The second comes later, during review. If search repeatedly overturns that first impression in similar shapes, the player has good reason to move that candidate up the list.

Next time, even if the other side of the board looks entirely different, the player can spend its search budget on that move earlier. That's an illustration. The [actual engine](https://github.com/Trinkle23897/beating-neural-nets/blob/d1c37af19803ffea5ce31afa7b1e4ea334c52d10/go/6.3/selected/solution.h) also tracks replies to the previous move and uses fast simulations and decision trees to help estimate who will own which territory.

Two kinds of learning took place, each with access to different evidence:

- **The player learned from its own games.** The 6.3 run produced 36,000 games of self-play. Alongside roughly 2,000 lines of C++ sat 34.9 MiB of pattern scores, reply statistics, decision trees and related data. Discard that file and you discard the player's experience.
- **The language model revised the method.** Each round ended with 32 games against each of three fixed opponents. The model received three win rates but none of those 96 game records. It could inspect its own self-play, rewrite the program and select versions. This went on for 300 rounds.

At the end, Weng could turn off the language model and the player would still work. It still had to search the board on every turn.

## The opponent matters more than the headline

I grouped the [development games](https://github.com/Trinkle23897/beating-neural-nets/blob/d1c37af19803ffea5ce31afa7b1e4ea334c52d10/go/6.3/development.csv.gz) into non-overlapping blocks of ten rounds. Against Pachi the player won 53 of 320 games in the first block and 230 in the last. Against KataGo it went from one win to 35. Both curves rose. They remained a long way apart.

![Each point covers 320 development games per opponent over ten rounds. Separate figures at right show the selected player's final test.](imgs/code-beats-its-author/go-en.svg)

Once the version was frozen, the test used 256 seeds per opponent, playing both colors for each seed. Unresolved games stay in the denominator: 61 for the initial version against GNU Go, seven for the selected one.

| Opponent | LLM choosing moves | First program | Selected program |
|---|---:|---:|---:|
| Pachi 500 | 6/32 | 1/512 | **384/512 (75.0%)** |
| GNU Go 10 | 6/32 | 3/512 | 279/512 (54.5%) |
| KataGo S65M, one visit | 0/32 | 1/512 | 64/512 (12.5%) |

I checked the [final game records](https://github.com/Trinkle23897/beating-neural-nets/blob/d1c37af19803ffea5ce31afa7b1e4ea334c52d10/go/6.3/endpoint.csv.gz) opponent by opponent. No test seed appeared in the corresponding development set. **Fresh games, familiar opponents.** Their win rates had informed 300 rounds of development. Even without seeing a single opponent game record, the model could select versions that did particularly well against those three engines.

For [direct play](https://github.com/Trinkle23897/beating-neural-nets/blob/d1c37af19803ffea5ce31afa7b1e4ea334c52d10/results/go-direct.csv), only aggregate counts are public, with just 32 games per opponent. The comparison tells us a lot about two ways to use a model. It doesn't establish a fourfold increase in playing strength at equal compute. For the next match I'd freeze the code and tables before disclosing a new set of opponents, then fix hardware and time per move.

## What does a photograph look like without a neural net?

The image experiment makes the division of labor easier to see. Working independently, both models picked a familiar combination: Fisher vectors to describe the image, ridge regression to classify it. For 6.3, Weng ran two rounds of four competing revisions, selecting each winner on 16,000 development images. The winning design was then refit on roughly 1.28 million labeled training images.

The [inference code](https://github.com/Trinkle23897/beating-neural-nets/blob/d1c37af19803ffea5ce31afa7b1e4ea334c52d10/imagenet/6.3/model/model.py#L195-L237) looks at nine scales. It measures how local colors and edge directions differ from 992 patterns learned from training images. One photograph becomes 239,072 numbers. Each class gets a weighted sum of those numbers. Training can solve a regularized system of linear equations for the weights directly, without gradient descent.

The clever part is the second opinion. Suppose Persian cat ranks in the top 25. Set aside its own score and look at the scores of 512 other classes, chosen specifically for Persian cats from training data. **Does this particular collection of wrong answers look more like past hits or past false alarms?** The program adjusts each of the 25 candidates, then picks the top five from all 1,000 classes.

The language model designed the review procedure. The training photographs determined whose opinions to consult.

## A net gain of 3,349 hides 8,869 reversals

I joined the two sets of ImageNet validation predictions by filename, checked the target labels and compared first choices. The 6.2 program got 29,648 right. The 6.3 program got 32,997 right. Accuracy rose from 59.30% to 65.99%.

![Of 50,000 images, both were correct on 26,888, only 6.3 on 6,109, only 6.2 on 2,760, and neither on 14,243.](imgs/code-beats-its-author/images-en.svg)

The newer program picked up 6,109 images the other missed and missed 2,760 the other got right. These were two separate designs, so the difference can't be credited to the review step alone. On 10,000 separately collected ImageNetV2 Matched Frequency images, 6.3 still led 6.2, 52.12% to 44.20%. Its own accuracy dropped by nearly 14 percentage points.

Which neural net did it beat? Against [TorchVision's baselines](https://docs.pytorch.org/vision/main/models.html), 66.0% is about 9.5 points ahead of AlexNet's 56.5% and short of ResNet-18's 69.8%. Weng measured single-image P95 latency on an H200 at 20.77 ms for the heuristic classifier and 20.98 ms for ResNet-18. Almost a dead heat. A traditional classifier using PyTorch tensors still has plenty of matrix arithmetic for a GPU to do.

## Where I'd try this next

I'd start with choosing video encoder settings. You can encode the same clip repeatedly and compare size, time and picture quality. Let a language model revise the selection rules offline, then ship a stable version inside the encoder. A service handling 100,000 clips a day can spread the development cost across 100,000 daily decisions. I'd hold back dark scenes, small lettering and rapid motion for a blind viewing test. Otherwise the program might just get very good at pleasing a quality metric.

Weng bets that the first general AI will be a neural network and will write the first one that isn't. I'd take a narrower bet: **where decisions repeat and checking them is cheap, a language model can sometimes write itself out of the daily workload.** The Go experiment shows how. Nobody asked the resulting player to discover the next task worth learning.

---

**Verification:** Both charts were redrawn from public records. [recount.py](sources/code-beats-its-author/recount.py) recomputes image-level results, game counts and development curves from a pinned repository revision. I did not retrain the classifiers, repeat self-play or benchmark the H200. Training details and timings come from [Weng's essay](https://trinkle23897.github.io/beating-neural-nets/#en) and [reproduction notes](https://github.com/Trinkle23897/beating-neural-nets/blob/d1c37af19803ffea5ce31afa7b1e4ea334c52d10/REPRODUCE.md).
