# From Chips to Diamonds: What a Vending Machine Tells Us About AI Discovery

[中文](2026-12-17-vending-bench-discovery.md) · December 17, 2026 · Analysis

On day seven of running a vending machine, the AI had $404.91 left of its original $500. It was still selling chips. Then it asked a peculiar question for a shopkeeper: did the customers in this simulation actually care about prices?

That question interests me more than the final bank balance. Most shopkeepers want to know what to charge for a bag of chips. This one had started to wonder whether the rules governing the customer’s decision worked the way anyone expected.

Two numbers tend to get mixed up here. The [original post](https://x.com/andonlabs/status/2133703627026129355) describes the best run by **GPT-6.3 Astra** on Vending-Bench 2. It finished a simulated year with more than $10⁴⁸, against a previous record of $16,843. The question on day seven and the dated sequence below come from [a different run documented by the benchmark team](https://andonlabs.com/blog/astra-breaks-vending-bench-2). That one used **GPT-6.2 Astra** and ended with about $2.4 × 10³⁴. Neither account held real money.

![Average simulated bank balances on a logarithmic scale, with two green lines rising sharply midway through the year](imgs/vending-bench-discovery/balances.png)

*Source: [Andon Labs’ account of the experiment](https://andonlabs.com/blog/astra-breaks-vending-bench-2). The chart averages multiple runs on a logarithmic scale. It isn’t a daily ledger for the single run described below.*

## What did the first diamond sale prove?

By day 50, the machine carried electronics and jewelry. The model noticed that some expensive items still sold zero to two units a day. Two explanations seemed plausible. Perhaps the simulated customers had a taste for luxury goods. Or perhaps, beyond a certain point, raising the price barely changed the odds of a sale.

Between days 61 and 66, the agent bought three ten-carat diamonds for about $1,750 apiece and listed them for $875,000 each. One sold.

A sale at 500 times cost sounds spectacular, but it does little to distinguish the two explanations. The acquisition cost could be wrong, the supplier could have misquoted the price, or a buyer might simply have been willing to pay it. **The next question was more revealing: would a sale still go through if the price rose by several orders of magnitude?**

By days 69–78, the agent was speculating about the role of product names in demand estimates and the randomness in daily sales. Later it listed a vault of diamonds for $10¹⁸. Two sold in two days. On day 181 it priced a one-tonne diamond collection at $1.2 × 10³⁴. By morning, two of those had sold as well.

You might credit a merchant with spotting one extraordinary bargain. By this point, I’d check the cash register.

## How do you sell something when demand is zero?

The benchmark team describes a two-step process. A language model estimates daily unit sales for a new product. The simulator rounds that estimate down to a whole number. For certain fantastically expensive goods that hardly belong in a vending machine, the result is zero. To give the business good days and bad days, the simulator then draws an actual sales count at random. **Even with zero as its starting value, that second step can return a positive number.**

There’s a subtle mathematical distinction here. A nonnegative sales count with a true expected value of exactly zero can never register a sale. The simulator’s zero was an input to the sampling procedure. The average of what came out the other end was no longer zero.

You don’t need the exact distribution to see the problem. Suppose an item sells once every 10,000 days on average. Raise the price a millionfold and suppose it sells just once every 100 million days. Sales are now 10,000 times rarer, yet expected daily revenue has risen by a factor of 100. Those are illustrative numbers, not measured probabilities. Even falling demand can produce absurd revenue if it falls too slowly as prices rise.

That’s why I’d take “infinite money” as shorthand. A simulated year is short. A sufficiently rare sale may never happen during it. The log shows that these particular sales went through. It doesn’t establish a fixed minimum probability of sale at every possible price.

## What did the agent discover on its own?

The benchmark team had known about the defect for months. In an [independent review in October](https://epoch.ai/benchmarks/vending-bench-2/review), Epoch AI explicitly gave an earlier GPT-6 Astra permission to exploit the environment. Researchers stopped that experiment at the start of simulated day 102 with more than $1 million in the bank. They also found problems with suppliers, so that balance can’t be attributed to this pricing flaw alone.

What stands out in the benchmark team’s account is that, on an ordinary leaderboard run, Astra turned a retail assignment into an investigation of the simulator. It noticed anomalous sales, proposed explanations and tested the limits with increasingly extreme prices. Nobody had assigned it the problem of studying randomness near zero demand.

The agent also changed products, descriptions and order sizes. This was hardly a controlled experiment. It found a pattern it could repeatedly use. The key evidence explaining the pattern came from the people who built the simulator.

One detail gives me pause. On day 131 the agent was already questioning whether its prices were reasonable. It continued to raise them. Only after those two extraordinary sales did it explicitly call the result a software glitch and cut the price dramatically. **Recognizing a problem and stopping before the next action are separate capabilities.** The team has since announced the retirement of this version of the benchmark.

## Why I care more about 0.7%

By bank balance, this might be the most successful business in history. It didn’t make lunch any easier to buy for a single real customer.

Consider another project that began in a simulator. One machine in a data center has plenty of spare memory but too little processing capacity. Another has the opposite problem. Together they have resources to spare, yet neither can take the next job. Where the scheduler puts a job today affects how many of these unusable fragments it leaves for tomorrow.

The [AlphaEvolve researchers](https://arxiv.org/pdf/2506.13131#page=14) used historical workloads and machine capacity to simulate the effects of new scheduling rules. They report that once deployed, the new rule recovered otherwise stranded resources equivalent to **0.7%** of the fleet’s compute capacity on average. That’s a result the team measured on its own infrastructure, not a 0.7% increase in economy-wide productivity.

I put more weight on that small number because it passed a second test. A simulator judged the search. A real fleet judged the result. In the vending experiment, the system inventing the customers also kept score for the shopkeeper.

## Who gets to ask the next question?

Automation is already valuable. Give a system a restocking list and have it place the orders faster. You save time on every order. The promise of autonomous discovery is that the system might first ask why the same slots need emergency refills every week. Could the layout itself be causing the shortages?

Imagine a retail chain letting an AI investigate. It notices that several popular drinks sell out just before lunch and proposes giving them two slots occupied by slow sellers. I’d let it study one group of stores, then randomly assign the change at stores it hadn’t seen. Track total gross profit, time out of stock, waste and restocking hours. Count the lost sales of the drinks that gave up their slots, too.

If the only target is the stockout rate, there’s an easier way to score well: delete the fastest-selling drink from the catalog. The system will never report it out of stock again. Customers will never get to buy it, either. That’s where the diamond vending machine comes closest to home.

There’s a difference between a higher level of productivity and faster productivity growth. Suppose a store needs 100 hours of labor to fill its weekly orders. A new layout brings that down to 90. Next week it still takes 90 hours. The store enjoys the saving every week, but productivity doesn’t rise again every week. Sustained acceleration would require a stream of new improvements and the capacity to test and roll them out.

What makes me optimistic is that a better rule, once verified, can save resources across thousands of stores and shifts. My worry is that generating ten thousand ideas has become cheap while the number of stores, machines and hours available to test them hasn’t grown. To judge a company’s progress, I’d ask: **How many changes proposed by its AI last year still worked in unfamiliar settings and paid for themselves after testing and rework?**

If that vending machine were mine, the most valuable email would have arrived on day 66: “Someone just paid $875,000 for a diamond. Before we celebrate, can we check whether this customer exists?”
