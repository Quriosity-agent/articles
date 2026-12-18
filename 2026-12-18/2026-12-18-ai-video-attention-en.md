# If AI Makes Filmmaking Ten Times Faster, Will We See Better Films?

[中文](2026-12-18-ai-video-attention.md) · December 18, 2026 · Opinion

Picture a Lunar New Year's Eve dinner. It's the first one since her father died, and a daughter has come home to eat with her mother.

In the first take, the mother looks at an empty chair. Tears well up. Fireworks light the window. The music comes in.

In the second, the mother comes out of the kitchen carrying three pairs of chopsticks. At the table she looks down and counts them. She says nothing. Her daughter takes the extra pair and uses it to serve them a dumpling each.

Give me the budget for ten takes and I'd happily spend nine looking for that second version. I'd be in less of a hurry to make the tears in the first one look more convincing.

That's my bet on AI filmmaking. **The most valuable thing a tenfold increase in productivity buys a filmmaker is the freedom to throw out the first idea.** Spend all the savings releasing nine more films instead, and the audience may just turn off the screen a little earlier.

## The catalog grows. Nine to ten is still one hour.

Suppose a fixed group of viewers watches 10,000 hours of film every evening. With 100 titles available, that's an average of 100 hours per title. Give them 1,000 titles and hold viewing time steady. The average drops to ten.

That tells us what happens to the mean. It says little about the prospects of a good film. Among those 900 new titles might be the story a small community has waited years to see. The audience used to be too small to cover the production budget. Now someone can afford to make it.

That's why I'm not especially pessimistic about abundance. What worries me is that **a distinctive film could get cheaper to make and harder to find.** When familiar faces, familiar conflicts and familiar twists always come first in the recommendations, viewers can open a catalog ten times as large and still feel there's nothing on.

Three measures of quality can move in different directions:

- **Production standards.** Pick a film at random. How often do you see continuity errors, flicker or awkward movement?
- **The best work.** Among the year's ten best films, are there any that simply couldn't have been made before?
- **The viewer's evening.** How long did it take to choose something? Tomorrow, whose face or gesture will you remember?

I'm optimistic about the first two. The third depends on distribution, selection and how much time we're willing to give a story we don't recognize.

## Ten chances to make the same choice

A [2024 writing experiment](https://pubmed.ncbi.nlm.nih.gov/38996021/) recruited 293 people to write eight-sentence stories. Some could ask AI for ideas. On average, access to those ideas improved ratings, particularly for writers who scored lower on a measure of creativity. The stories also grew more alike.

Eight sentences can't stand in for a feature film. But the study raises a useful question for anyone reviewing ten versions of a scene: how many different ideas are on the screen?

If the mother cries at the empty chair in all ten, and only the camera position, lighting and timing of the tear change, you have ten clips and one decision. Bring in the chopsticks and the scene shifts from the depth of the mother's grief to the daughter's choice to spare her a moment of embarrassment. Even the character driving the scene has changed.

I'd spend the first extra attempts on scripts and rough cuts. In one, the daughter doesn't notice. In another she notices and says exactly the wrong thing. In a third the two never make eye contact. Once we know which version of their relationship moves us, we can work on the fingers, the glances and the sound of a porcelain bowl touching the table.

## Will video get cheaper as fast as language models have?

A producer can turn “the same level of intelligence” into a question someone can quote a price for: **What's the least it will cost next year to deliver the scene we approved today?**

There is some historical evidence for language models. A [study of inference prices](https://arxiv.org/abs/2511.23455) tracked the lowest prices for reaching fixed scores on knowledge, reasoning, math and software engineering benchmarks. Over the period studied, those prices fell to roughly one-fifth to one-tenth of their previous level each year. That's the cost of achieving a particular result on those tests. A second of video is a different unit.

Two models might produce equally sharp pictures. Only one might keep track of the three pairs of chopsticks as the mother enters, the daughter takes one pair and two remain on the table. [Research on video evaluation](https://arxiv.org/abs/2311.17982) separates subject consistency, smooth motion, flicker and spatial relationships, among other dimensions. The hardest requirement can change from shot to shot.

Frontier models can get bigger while yesterday's scene gets cheaper. A smaller model may learn to produce with less computation what a larger one needed many rounds of refinement to achieve. [Research on video distillation](https://arxiv.org/abs/2612.06298) is already exploring how to condense those rounds into a single forward pass. A faster research system doesn't guarantee an equivalent price cut or a convincing performance in your particular scene.

**For next year's budget, I'd model a 50% cut in the generation price of routine short shots and run a second, optimistic scenario at a quarter of today's price.** Those are planning assumptions, not measured industry trends. For sustained performances, precise prop exchanges or synchronized dialogue, I wouldn't spend the expected savings until the cheaper option passed a blind comparison on the same material.

How would I measure that? I'd keep a test set of 30 shots: ten cutaways of still objects, ten two-person conversations and ten complex action shots. Every quarter I'd rerun them with the same references, resolution, duration, audio requirements and retry limit. Shuffle the results for blind review and report acceptance rates and spending separately for each category. A 90% discount on ten street scenes can't make up for ten unusable conversations.

## Half the price, no savings

Suppose ten seconds make the final cut. Every attempt counts, including discarded footage. For now, leave out labor, sound postproduction and fixed costs. The numbers below are illustrative, in yuan.

| Scenario | Price per generated second | Seconds generated | Seconds kept | Generation cost per finished second |
|---|---:|---:|---:|---:|
| Baseline | 1.00 | 100 | 10 | 10 |
| Half price, twice the footage | 0.50 | 200 | 10 | 10 |
| Half price, fewer discards | 0.50 | 40 | 10 | 2 |

The last two rows have identical prices on the rate card and a fivefold difference in the cost of the finished shot.

The last row also leaves the director 80 yuan. Spend it on the next scene and the efficiency numbers look terrific. Spend it trying different reactions between mother and daughter, still deliver ten seconds, and the accounts may show no savings at all. If the audience remembers the chopsticks, it was money well spent.

## Did the audience get a better scene?

I'd run a small blind test. Hold the characters, running time and budget constant. One team spends its extra attempts polishing a chosen shot. Another tries different dramatic choices first. Randomly assign viewers to see just one version each. Don't tell them how many attempts went into it.

That evening, let them leave or keep watching. The next day, without stills or multiple-choice answers, ask: “At dinner last night, who do you remember doing what?” A week later, see whether they came back on their own for another episode.

Completion, recall and return visits each tell an imperfect story. A cliffhanger can lift completion. An absurd continuity error can be unforgettable. But if more viewers finish one version, can explain the next day why the daughter took the chopsticks and want to see these two people again, I'd believe the extra chances improved the work.

Producers have always had to ask, “Can we afford another take?”

As the answer gets closer to an automatic yes, the next question will tell us more about the director: **If you shoot it again, who gets to make a different choice?**
