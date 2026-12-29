---
date: 2026-12-29
type: article
---

# Code Is a Model Too: One Edit Fixed 1,216 Predictions and Broke 656

[中文](2026-12-29-heuristic-learning-code-as-model.md) · [Tykoo’s 19-point summary](https://x.com/tkchen/status/2137912324253982751) · [Jiayi Weng’s essay](https://trinkle23897.github.io/beating-neural-nets/#en) · [Recount script](sources/heuristic-learning-code-as-model/audit.py)

An image classifier took up 21,192 bytes. After an edit it still took up 21,192 bytes, but its score on 10,000 photographs went from 4,449 correct to 5,009. Would you ship the update?

First, consider **the 656 pictures it used to get right and now gets wrong**.

Two ideas in Tykoo’s summary of Jiayi Weng’s work on heuristic learning belong together. Code can store learned knowledge. And if learning means editing code, regression tests might help a system retain old skills. Weng’s own data gives us a way to examine the gap between those claims.

## How can code recognise a mountain without a neural net?

![A mountain, the first CIFAR-100 test photograph](imgs/heuristic-learning-code-as-model/mountain.png)

*Source: [Weng’s enlarged preview](https://github.com/Trinkle23897/beating-neural-nets/blob/bbf62bc062c414a93d293769867ca0a9adfae2ae/cifar100/no-imports/results/example.png). The classifier gets [32 × 32 RGB pixels](https://github.com/Trinkle23897/beating-neural-nets/blob/bbf62bc062c414a93d293769867ca0a9adfae2ae/cifar100/no-imports/results/example.rgb).*

The answer key says *mountain*. The 21 KB classifier that scored 50.09%, `pairs256`, chose *spider*. What did it see?

**First, measure a boundary.** Each of the 1,024 pixels has three numbers: red, green and blue. Counting from zero at the top left, pixel `(20, 7)` reads `(212, 205, 209)`. The one immediately below reads `(122, 109, 114)`. Compute brightness as `(R + 2 × G + B) / 4` and you get 207.75 and 113.5. A drop of 94.25 in one pixel suggests an edge. It tells you little about whether that edge belongs to a ridge or a roof.

[The encoder](https://github.com/Trinkle23897/beating-neural-nets/blob/bbf62bc062c414a93d293769867ca0a9adfae2ae/cifar100/no-imports/native/pairs.s#L154-L230) compares pixels horizontally, vertically and along both diagonals. It measures the difference between the two sides and how far the centre stands out from its neighbours. Those four directional measurements, plus brightness, red minus green, blue minus green and a measure of distance from the centre, give **eight feature maps**.

**Next, look for patterns that occur together.** Imagine moving a 4 × 4 sampling grid across the photograph. At each of its 16 points, read all eight maps. That gives 128 readings per grid. Place the grid at 256 locations and compare each reading with every other one across those locations. For instance, when one point shows a strong diagonal edge, does a nearby point tend towards blue?

The result is a 128 × 128 table of associations. The program combines three scales, repeatedly transforms the table and samples a quarter of its entries. It does this for both the original and its mirror image, combining the two into **4,096 numbers**. [Sampling and arithmetic](https://github.com/Trinkle23897/beating-neural-nets/blob/bbf62bc062c414a93d293769867ca0a9adfae2ae/cifar100/no-imports/native/pairs.s#L326-L508)

**Finally, learn how to score a picture.** Which numbers help identify a mountain? The answers come from [50,000 labelled training pictures](https://www.cs.toronto.edu/~kriz/cifar.html). Split the 4,096 numbers into 256 groups of 16. For each class, each group offers 32 choices: pick one of the 16 readings, then add it or subtract it. [The trainer](https://github.com/Trinkle23897/beating-neural-nets/blob/bbf62bc062c414a93d293769867ca0a9adfae2ae/cifar100/no-imports/native/pairs.c#L117-L165) uses the labels to refine those choices and each class’s starting score.

For a new photograph, each class starts with its own score and collects 256 signed votes. The highest total wins. **This is supervised learning without a neural network.** Formulas specify what to measure; training determines how to score it. A typical convolutional network also learns the filters that extract features. Here the task for either system is to pick one of 100 labels, not to locate objects or describe the scene.

## What fits in 21 KB?

The program leaves the training images behind. It doesn’t even need to store those 4,096 numbers. It computes them afresh for every picture. What it keeps is [the scoring table](https://github.com/Trinkle23897/beating-neural-nets/blob/bbf62bc062c414a93d293769867ca0a9adfae2ae/cifar100/no-imports/native/pairs.c#L53-L86).

Four bits identify one of 16 readings. A fifth bit tells the program to add or subtract it. That’s five bits per class per group.

| Component | Calculation | Bytes |
|---|---|---:|
| Choices | 100 classes × 256 groups × 5 bits ÷ 8 | 16,000 |
| Starting scores | 100 classes × 2 bytes | 200 |
| Executable | `run` in [Weng’s file manifest](https://github.com/Trinkle23897/beating-neural-nets/blob/bbf62bc062c414a93d293769867ca0a9adfae2ae/cifar100/no-imports/results/payloads.tsv) | 4,992 |
| Total | 16,200 bytes of learned state + 4,992 bytes of code | **21,192** |

**21 KB measures files on disk.** It leaves out the matrices and temporary storage used during inference. The [native implementation](https://github.com/Trinkle23897/beating-neural-nets/blob/bbf62bc062c414a93d293769867ca0a9adfae2ae/cifar100/no-imports/README.md#hardware) also uses Intel AMX matrix instructions. Fitting the files on a watch says little about whether the watch can run the algorithm efficiently.

## The vote that cost the mountain the lead

[Weng’s predictions](https://github.com/Trinkle23897/beating-neural-nets/blob/bbf62bc062c414a93d293769867ca0a9adfae2ae/cifar100/no-imports/results/predictions.csv.gz) give the label and the winner, not the votes. We used [a NumPy implementation](sources/heuristic-learning-code-as-model/mountain.py) of the published algorithm and the original [16,200-byte model](https://github.com/Trinkle23897/beating-neural-nets/blob/bbf62bc062c414a93d293769867ca0a9adfae2ae/cifar100/no-imports/weights/pairs256) to reconstruct the scores. These are points, not probabilities. Our winner matches the published one. Matrix arithmetic and rounding can differ slightly from the native implementation.

| Class | Start | Sum of groups 2–256 | Group 1 | Total | Without group 1 |
|---|---:|---:|---:|---:|---:|
| Spider | −62 | +398 | +5 | **341** | 336 |
| Rocket | −243 | +519 | −2 | 274 | 276 |
| Mountain | −145 | +486 | −85 | 256 | **341** |
| Man | −487 | +648 | +85 | 246 | 161 |

Here are the 16 readings in the first group, in order:

```text
1   5   2   0   1   3  -2   1   0  -3   0   1   0   85   5   3
```

Spider adds the second reading, 5. Mountain’s five bits are `11101`. The leading `1` means subtract. The remaining `1101` is 13, which points to the fourteenth reading when counting from zero. That costs mountain 85 points. Man’s code, `01101`, adds the very same 85. **That’s the 16,000-byte table at work.**

Cover up group 1 and mountain leads spider by five points, 341 to 336. Put the group back and the gap swings by 90 points. Mountain drops to third.

Was the first group special? We tried all 256 possibilities, leaving out one group for all 100 classes at a time and restoring it before the next trial. Spider won 252 times, rocket twice and man once. **Only omitting group 1 gave mountain the win.** That explains the arithmetic behind this mistake. It doesn’t tell us whether removing that group would improve overall accuracy.

## What changed in the code?

Weng’s actual edit kept all 256 voting groups. It changed where the program sampled the 128 × 128 table of associations. The old loop, `columns256`, repeatedly sampled fixed columns. The new one, `pairs256`, spreads the same number of samples across different columns. Each version has its own fitted scoring table. Their deployed sizes are identical.

We checked the [two sampling branches in `pairs.s`](https://github.com/Trinkle23897/beating-neural-nets/blob/bbf62bc062c414a93d293769867ca0a9adfae2ae/cifar100/no-imports/native/pairs.s#L463-L508), matched the outputs by image ID in [Weng’s prediction file](https://github.com/Trinkle23897/beating-neural-nets/blob/bbf62bc062c414a93d293769867ca0a9adfae2ae/cifar100/no-imports/results/predictions.csv.gz) and graded each against the label.

| 10,000 test images | New version right | New version wrong |
|---|---:|---:|
| Old version right | 3,793 | 656 |
| Old version wrong | 1,216 | 4,335 |

That’s a net gain of 560, from 44.49% to 50.09%. In fact, 4,486 images changed labels. Beyond the 1,872 that crossed the line between right and wrong, another 2,614 went from one wrong answer to another. Our photograph is one of them: the old version chose bed (5), the new one spider (79). The answer was mountain (49).

The same pattern shows up at a larger size. Comparing `columns1024` with `pairs1024`, both 69,240 bytes, accuracy rose from 52.25% to 56.96%. The switch fixed 1,147 mistakes and introduced 676 new ones.

![Change in correct answers at the same size: 84 classes gained, seven tied, nine lost](imgs/heuristic-learning-code-as-model/by-class.svg)

[CIFAR-100](https://www.cs.toronto.edu/~kriz/cifar.html) has exactly 100 test images per class. Matching the [class IDs](https://huggingface.co/datasets/uoft-cs/cifar100/blob/main/README.md) to their names, we found that poppies rose from 38 to 57 correct, seals fell from 19 to 14 and sharks fell from 44 to 39. Across the dataset, 84 classes improved, seven tied and nine declined. [All 100 classes](sources/heuristic-learning-code-as-model/classes.csv)

This wasn’t a continual-learning experiment, so the losses don’t establish catastrophic forgetting. They show a more immediate problem: **version control tells you where the code changed, not where the behaviour changed.** A regression test can catch an old mistake returning, provided someone kept the example. You also need a separate exam that nobody keeps practising on.

## In what sense is code a model?

[Weng poses a question](https://trinkle23897.github.io/beating-neural-nets/#en-llms): if you expand a decision tree into a long chain of `if/else` statements, have you made the model any smaller?

Take a video editor’s preflight check. A subtitle should never end after the exported video. You could put that instruction in a prompt, package it as a skill or write a function that compares the last cue’s end time with the media duration. Once the comparison runs as code, it can check every episode without another model call.

Try a 60-second clip. A speaker’s name appears at second 55 and stays until second 62. The last line of dialogue runs from second 58 to 59. A check that looks only at the last cue to start will pass the clip. Use that miss to rewrite the rule: check **the latest end time across all cues**. Keep the clip as a regression test. Whether a particular line *should* carry over a cut to black is a different question.

Heuristic learning takes this a step further. Let an agent propose the check, run it, inspect the misses, edit the algorithm and try it on material it hasn’t seen. Machine learning often stores experience in parameters. Heuristic learning can change the algorithm itself. **Both can happen in one system.**

Consider [the files a fresh process needs to make predictions](https://github.com/Trinkle23897/beating-neural-nets/blob/bbf62bc062c414a93d293769867ca0a9adfae2ae/cifar100/no-imports/results/payloads.tsv):

| Version | What it carries | Total bytes | Test accuracy |
|---|---|---:|---:|
| `py42` | 806 bytes of Python and 898 of learned state | 1,704 | 21.85% |
| `pairs256` | 4,992-byte program and 16,200-byte model | 21,192 | 50.09% |
| `rules` | 7,840-byte program and 1,616,308-byte model | 1,624,148 | 72.07% |
| `short753` | Executable, 50,000 training photos and labels | 153,658,888 | 31.73% |

The [C source](https://github.com/Trinkle23897/beating-neural-nets/blob/bbf62bc062c414a93d293769867ca0a9adfae2ae/cifar100/no-imports/native/short753.c) in the last row really is 753 bytes. It rereads the training set at prediction time. The 72.07% version can leave the photographs behind, but its learned model accounts for more than 99% of the deployed bytes. A system without a neural network can still have training, parameters and substantial storage costs.

![Weng’s comparison of classifier size and accuracy, using FP32 weight estimates for the neural networks](imgs/heuristic-learning-code-as-model/published.png)

*Source: [Weng’s CIFAR-100 experiment](https://github.com/Trinkle23897/beating-neural-nets/blob/bbf62bc062c414a93d293769867ca0a9adfae2ae/cifar100/no-imports/README.md). The heuristic entries count deployed files; the neural entries estimate FP32 weights alone. The size axis measures neither latency nor working memory.*

## Knowing when to reuse a skill

In [the Go experiment](../2026-12-26/2026-12-26-code-beats-its-author-en.md), the model won about 19% of its games against Pachi when it played directly. Its program won 75%. On a fresh board, nobody has to ask the model to invent a search algorithm again. The program retains the method. It still has to calculate the move.

Weng imagines a robot writing a policy on its approach to an unfamiliar staircase, testing it in simulation and saving it for later. This is what he means by [caching intelligence](https://trinkle23897.github.io/beating-neural-nets/#en-robotics). The stairs are a thought experiment, not a hardware demonstration.

Consider [the pen-spinning program we tested](2026-12-29-dex5s-365-byte-pen-en.md). It can reuse eight poses, but the height and direction of the falling pen determine when to enter the sequence. Feed it the previous trial’s observation and the pass rate falls from 86.7% to 29.7%.

Storing a routine can be cheap. **Deciding whether it fits the current situation is still a problem.** For each reusable program, I’d want its input assumptions, a signal that it’s failing and a way to fall back.

## Where the predictions begin

- **Development cost.** [Weng argues](https://trinkle23897.github.io/beating-neural-nets/#en-why-nn) that human time made hand-crafted rules expensive and coding agents may change that calculation. Divide the cost of search, simulation, testing and maintenance by actual uses. A tiny program tells you little about what it cost to discover.
- **Five robotics tasks.** In [his own post](https://x.com/Trinkle23897/status/2137792253796175998), Weng estimated that about 5 KB of code could exceed 99% on each of four demos and a disturbance task. That was a challenge. [INTACT-zero’s physical demonstrations](https://roboparty.github.io/INTACT-Zero/) used a roughly 18-million-parameter policy. They don’t validate the 5 KB estimate.
- **Small models, reinforcement learning services and code-only AGI.** [Weng speculates](https://trinkle23897.github.io/beating-neural-nets/#en-rsi) that a first neural AGI might write a successor without neural networks. His criticism of task-specific reinforcement learning assumes a future system that can already infer the relevant rules from context. I couldn’t confirm the summary’s two-year timetable or sweeping industry judgements in the primary materials reviewed. Weng explicitly describes the essay as his personal view.

I’d start with a recurring task whose outcome I can check. For subtitles, put that 60-second clip and a few false alarms involving dialogue over black into the test suite. Hold back some finished episodes the agent never sees. Next time the agent reports fixing a hundred cases, ask for the other number: **how many previously correct results did this update break?**

---

**Scope.** Using the [`bbf62bc` snapshot](https://github.com/Trinkle23897/beating-neural-nets/blob/bbf62bc062c414a93d293769867ca0a9adfae2ae/cifar100/no-imports/README.md), we recounted test predictions for 16 variants, checked prediction digests and summed the published file sizes. We didn’t retrain or execute the native classifiers or independently establish when the predictions were frozen. Weng notes earlier experiments used the same test set. The [recount script](sources/heuristic-learning-code-as-model/audit.py) uses the Python 3.10+ standard library.

**Replay the mountain example.** With NumPy installed, run `python3 mountain.py` from the directory containing [mountain.py](sources/heuristic-learning-code-as-model/mountain.py). It fetches and verifies the raw pixels, model and predictions from the same snapshot, then prints the top four scores with their components and the results of all 256 single-group omissions. No training set required.
