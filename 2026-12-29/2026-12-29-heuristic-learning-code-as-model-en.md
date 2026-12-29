---
date: 2026-12-29
type: article
---

# Code Is a Model Too: One Edit Fixed 1,216 Predictions and Broke 656

[中文](2026-12-29-heuristic-learning-code-as-model.md) · [Tykoo’s 19-point summary](https://x.com/tkchen/status/2137912324253982751) · [Jiayi Weng’s essay](https://trinkle23897.github.io/beating-neural-nets/#en) · [Recount script](sources/heuristic-learning-code-as-model/audit.py)

An image classifier took up 21,192 bytes. After an edit it still took up 21,192 bytes, but its score on 10,000 photographs went from 4,449 correct to 5,009. Would you ship the update?

First, consider **the 656 pictures it used to get right and now gets wrong**.

Two ideas in Tykoo’s summary of Jiayi Weng’s work on heuristic learning belong together. Code can store learned knowledge. And if learning means editing code, regression tests might help a system retain old skills. Weng’s own data gives us a way to examine the gap between those claims.

## What changed in the code?

Imagine a program examining a photograph. It organises pairs of visual clues into a table and has a budget to inspect only some of the cells. The old loop checks the same columns in every row. The new one spreads its samples across different columns. The budget stays fixed; the evidence changes.

Those are the two [sampling branches in `pairs.s`](https://github.com/Trinkle23897/beating-neural-nets/blob/bbf62bc062c414a93d293769867ca0a9adfae2ae/cifar100/no-imports/native/pairs.s#L480-L519). We matched the outputs of `columns256` and `pairs256` by image ID in [Weng’s prediction file](https://github.com/Trinkle23897/beating-neural-nets/blob/bbf62bc062c414a93d293769867ca0a9adfae2ae/cifar100/no-imports/results/predictions.csv.gz) and graded each against the label.

| 10,000 test images | New version right | New version wrong |
|---|---:|---:|
| Old version right | 3,793 | 656 |
| Old version wrong | 1,216 | 4,335 |

That’s a net gain of 560, from 44.49% to 50.09%. In fact, 4,486 images changed labels. Beyond the 1,872 that crossed the line between right and wrong, another 2,614 went from one wrong answer to another.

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
