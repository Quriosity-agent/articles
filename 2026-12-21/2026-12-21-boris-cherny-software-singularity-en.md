---
source: https://borischerny.com/ai/2026/12/21/software-singularity.html
date: 2026-12-21
---

# Boris Cherny’s Software Singularity: When Building Is Faster Than Deciding

[中文](2026-12-21-boris-cherny-software-singularity.md) · December 21, 2026 · Boris Cherny · [We are entering the software singularity](https://borischerny.com/ai/2026/12/21/software-singularity.html)

The Claude Code team used to plan six months ahead. It took four to six months to finish the work on the first roadmap, two to three months for the next, then one month. Eventually the team stopped planning that far out. They agree on the goal and broad approach, then leave the route to individuals and small groups.

That’s the passage in [Boris Cherny’s essay](https://borischerny.com/ai/2026/12/21/software-singularity.html) I’d most like to follow up on. If you finish six months of planned work in a month, what happens on the first Monday of month two? Are engineers waiting for another roadmap, or taking three working alternatives to a customer?

Cherny calls this crossover the software singularity: **a team can turn an idea into running software in less time than it takes to decide what to build next.** That definition doesn’t require superhuman intelligence. Two groups inside the same company might be on opposite sides of the line: an internal tools team well past it and a payments team nowhere close.

## What disappears inside a short prompt?

![Characters per program on a logarithmic scale, plotted against the year each language appeared, with prompting in orange](imgs/boris-cherny-software-singularity/dots.jpg)

*Source: [Boris Cherny’s chart](https://borischerny.com/assets/images/2026-12-21-software-singularity/dots.png). Lower dots mean fewer characters. The horizontal axis doesn’t track one team’s working hours over time.*

From machine code and assembly through higher-level languages to natural-language instructions, Cherny uses character count as a rough measure of the cost of communicating intent to a machine. It helps explain why a tool that never made it onto the schedule might suddenly be worth building.

Imagine a film editor who wants one keystroke to send a colleague a timecode, a frame grab and a note. By the time an engineer has room on the schedule, the season might be delivered. Now the editor can try a button first. One click raises a question: does “current timecode” mean the source clip’s timecode or the playhead position in the edit? Cut ten seconds out of the middle and will yesterday’s note still lead to the right frame?

The prompt can be short because the model chose defaults for you. **When you need to see a first version to know what you want, prototyping is part of planning.** That’s worth more than a saving in keystrokes. It also makes building and planning harder to time separately.

![Cherny depicts potential programming audiences for machine code, high-level languages and natural language as spheres of different sizes](imgs/boris-cherny-software-singularity/planets.jpg)

*Source: [Boris Cherny](https://borischerny.com/assets/images/2026-12-21-software-singularity/planets.png). The orange sphere represents a potential audience of 8.3 billion, not a headcount of working developers.*

## Can one engineer really do the work of dozens?

Cherny estimates that a product engineer at his company can now match the output of 10 to 100 people a few years ago. He explicitly distinguishes product development from model research. I followed his links and found three different kinds of evidence.

| Evidence | What the source measures | What remains unknown |
|---|---|---|
| [Anthropic’s operating efficiency disclosure to the SEC](https://www.sec.gov/Archives/edgar/data/2130357/000162828026068676/anthropicpbc-sx1ax1.htm) | Average daily code volume per engineer in Q3 2026 exceeded 45 times the 2024 daily average. Claude authored over 90% of contributions in September 2026. | Did useful features delivered per engineer also grow 45-fold? |
| [The Claude Code team’s review data](https://claude.dev/blog/solving-code-review-at-anthropic/) | From June to September, merged pull requests more than doubled and the share reverted fell by over 40%. | Did total reverts, production incidents and time lost by users all fall? |
| [METR’s task horizon evaluation](https://metr.org/blog/2026-11-20-q4-2026-capability-update/) | On the pooled older and newer task suites, the estimated 50% horizons were 40 hours for GPT-6 Astra and 39 for Opus 5.5. | Can you hand over an arbitrary week of work and reliably accept the result on Friday? |

The last row is easy to misread. [METR](https://arxiv.org/abs/2503.14499) uses the time a skilled human would need as a measure of task difficulty. The hours aren’t how long the model ran. In the sensitivity analysis around Figure 26, changing some of the human time estimates moves the two figures to 29 and 30 hours. I wouldn’t rank the models on the difference between 40 and 39.

The second row deserves some arithmetic too. Suppose a team goes from 100 merges and 5 reverts per month to 240 merges and 6 reverts. Its revert rate falls from 5% to 2.5%, yet the on-call engineer has one more rollback to handle. These are illustrative numbers, not the team’s counts. They’re why I’d ask how severe the incidents were and how long recovery took.

## The patch passed. An engineer rejected it.

[Anthropic’s account of moving the Messages API from Python to Rust](https://www.anthropic.com/research/migrating-api-to-rust) offers a better clue about the work than a code counter can.

The old service fetched the description of a search tool at runtime. The new service lacked that connection, leaving a gap in the prompt sent to the model. An agent traced the difference and copied the description into local files. The prompts matched. Local verification passed. An engineer turned down the change.

What happens tomorrow when the upstream description changes? The team would still have to connect to the original service before launch. The verifier asked whether the texts matched today. The engineer cared whether they would stay in sync after the next edit.

There’s a second source of speed here. An agent can correct one discrepancy. An engineer can turn “stay in sync after an upstream change” into a repeatable check so the next agent doesn’t make the same mistake. Cherny describes using Claude to improve the tools that review and release code too. That’s how the work on one project can shorten the next.

## Has your team crossed the line?

In [the Voyager game project announced the same day](2026-12-21-openai-voyager-gpt-ada-en.md), a quest was playable about an hour after its route and dialogue were ready. The game prototype took about two weeks. Cheap prototypes make it worth settling more arguments by experiment. The [economy-wide productivity figures we looked at in the Singularity Index](../2026-12-20/2026-12-20-singularity-index-en.md) depend on those savings spreading much further.

For the review button, I’d log three moments: when someone first raised the problem, when an editor could first try a build, and when a working editor confirmed that yesterday’s notes survived a recut. Track time spent waiting for decisions, waiting for machines and fixing errors. If the team repeatedly has two working options before the meeting and rework after release doesn’t rise, change the meeting.

Instead of inviting eight people to debate how to store timecode, take ten seconds out of yesterday’s cut. Ask the editor to click yesterday’s note. See where the playhead lands.
