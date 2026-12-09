# Why Did One Extra Order Lookup Raise Agent Costs by 23%?

A refund has just gone through. Should the support agent look up the order again? It depends on what the second read can tell you. If a payment processor acknowledged a request but hasn't confirmed settlement, checking the final state buys evidence. If the tool already returned that state, reading the same record may buy nothing.

In a [December 8 engineering post](https://claude.dev/blog/unhobbling-agent-harnesses/), Lance Martin reports a small experiment with Opus 5.5 and 44 simulated support tickets. The team added a prompt rule requiring another order lookup after a refund or escalation. Average cost across all tickets rose from **1.59 to 1.95 US cents**, about 23%, without better task performance. The price of a lookup hadn't changed. The workflow had created another reason to make one.

![Mandatory repeat lookup after a refund or escalation, and its effect on average ticket cost](imgs/agent-harness-audit/repeat-lookup.png)

*Figure 2 from the [original article](https://claude.dev/blog/unhobbling-agent-harnesses/). The denominator is all 44 tickets; the chart does not say each lookup cost 23% more.*

## Which check would you keep?

A *harness* is the software around the model: which tools it can call, when it consults another model, and how it knows a job is finished. Two other comparisons isolate different decisions. Putting a reviewer in front of **every** tool call raised cost by about 89% without increasing accuracy. Making specialist fact-finding mandatory rather than optional raised cost by about 55%: the specialist fetched the order, and the lead agent often fetched it again. Delegation added a job without displacing the original one. These comparisons have separate baselines; the percentages don't add up.

There's no contradiction between dropping a duplicate lookup and the Claude Code team's [case for end-to-end verification](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/). Consider a video export. Asking the editing agent whether it really finished gives you another assertion from the same source. Opening the exported file independently and checking its duration, audio track and final frame can expose a truncated render. And requiring an owner's permission before publishing is a third kind of check: it governs authority, not output quality. A higher benchmark score can't grant that permission.

## A countdown without a cutoff

In another experiment, each shift comprised 12 tickets. Tool results displayed a remaining token budget, but **no mechanism enforced the limit**. When the countdown started at 6,000, the agent began writing handoff notes as the number fell. Nobody picked them up. Across 18 shifts, it resolved just 37 of the 90 tickets in the last five slots. With the same countdown starting at 40,000, it resolved all 90.

![Late-shift ticket resolution under two displayed token budgets](imgs/agent-harness-audit/shift-budget.png)

*Figure 8 from the [original article](https://claude.dev/blog/unhobbling-agent-harnesses/). The 41% is late-shift resolution, not accuracy across the shift; 40,000 is a displayed allowance, not measured consumption.*

This does not establish that larger budgets always improve results. It does suggest a useful question for anyone designing a timeout: if you instruct an agent to hand work off, where does the note go, and who picks it up? Without a recipient, a seemingly prudent instruction can turn unfinished work into a polite goodbye.

## Give an old rule a control group

Pick one suspect instruction and replay tickets with known outcomes, including the incident that prompted the rule. Hold the model, permissions and acceptance criteria constant. Compare cost per ticket, actual completions, duplicate lookups and recurrence of the original failure with and without the instruction. Lower routine costs are no victory if duplicate refunds return.

For custom Claude API agents, the post points to `/claude-api prompt-audit` for prompts and tool descriptions and `/claude-api harness-audit` for the surrounding code. The authors planted eight issues separately. After applying audit suggestions, mean cost fell from 2.23 to 1.72 cents per ticket, also about 23%. That's a different experiment from the repeat lookup, and not a forecast for a production queue. Use the audit to pick a rule to test. Use the tickets to decide whether to put it back.
