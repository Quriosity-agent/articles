---
source: https://x.com/CY160909/status/2138864739199361139
project: https://github.com/RyensX/UnrealFabAssistant
revision: bb433695fb9762a9ac9d61c62796dd63ca1a6d5b
date: 2027-01-01
---

# Can One Click Claim Every Free Fab Asset? Why UnrealFabAssistant Missed Page Four

[中文](2027-01-01-unreal-fab-assistant.md) · January 1, 2027 · [Post by @CY160909](https://x.com/CY160909/status/2138864739199361139) · [RyensX / UnrealFabAssistant](https://github.com/RyensX/UnrealFabAssistant) · [Revision tested](https://github.com/RyensX/UnrealFabAssistant/tree/bb433695fb9762a9ac9d61c62796dd63ca1a6d5b)

I gave UnrealFabAssistant four pages of listings. The account already had everything on the first three. Page four held a free roof kit it hadn't claimed. I clicked `Start work` and the panel soon announced: **All done! 0 items added.**

The roof was still on page four. The script never got there.

I tried the other button with the same four pages of test data. This time the counter went up by one. Both outcomes match the code. The trouble is what a person reading “All done!” might reasonably think the program has finished checking.

![The original userscript panel in offline Chromium, with general and Quixel Megascans buttons](imgs/unreal-fab-assistant/panel.png)

*All three screenshots come from local, offline tests. The panel and execution logic came from the repository. Listings, ownership states and server responses were simulated. I didn't sign in to Fab, acquire or download assets, or measure success rates on the live marketplace.*

## Which click does the script save?

[Our previous article](../2026-12-31/2026-12-31-quixel-megascans-free-en.md) looked at a Quixel concrete roof tile with a 294.23 MB source archive. You could add it to your account today and wait until next month's roof close-up to download it. [Fab's documentation](https://dev.epicgames.com/documentation/fab/purchasing-and-downloading-assets-in-fab) distinguishes two actions for free products:

| Action | What you get |
|---|---|
| Add to My Library | Sign in and acquire the product under the applicable terms. You can find it in your account library later. |
| Download | Choose a file format and get the files locally. Some UE formats require the launcher or editor integration. |

UnrealFabAssistant handles the first action. It checks which listings the signed-in account hasn't acquired and submits library requests for those with eligible zero-price offers. **It doesn't transfer entire collections of meshes, textures and engine projects to disk.** Fetching listings and details still uses bandwidth. An entry in a library isn't an offline backup.

For an art department about to start production, two kinds of free listings deserve different priorities. [Quixel announced](https://quixel.com/news/update-megascans-are-going-free-again) that the full Megascans library was free again on Fab. Separately, [Fab's limited-time program](https://www.unrealengine.com/fabfreecontent) rotates a selection of normally paid items every two weeks. With limited time, I'd check the current promotion's deadline first. Sorting a catalog by creation date won't necessarily bring yesterday's price cuts to the top.

## What happened to page four?

The [search definitions](https://github.com/RyensX/UnrealFabAssistant/blob/bb433695fb9762a9ac9d61c62796dd63ca1a6d5b/run.js#L151-L164) show that the general button queries Unreal Engine, Unity, UEFN and Quixel separately. The first three order free results by creation date, newest first. Quixel uses a different sort. The dedicated button narrows the search to the seller named Quixel Megascans.

The decisive part is the [pagination condition](https://github.com/RyensX/UnrealFabAssistant/blob/bb433695fb9762a9ac9d61c62796dd63ca1a6d5b/run.js#L166-L221). After each page, the script checks whether the count of successful additions increased. No change increments a streak. Even one success resets it. In the default fast mode, **three consecutive pages without a successful addition end that category's scan**. The script moves on to the next category. None of those three pages need be empty.

| Offline case | Pages visited in the test list | Roof on page four | Added |
|---|---|---|---:|
| General button, default fast mode | 1, 2, 3 | Never seen | 0 |
| Dedicated Megascans button | 1, 2, 3, 4 | Free offer found; simulated submission succeeded | 1 |

![General mode finishes its last Quixel query and reports zero additions overall](imgs/unreal-fab-assistant/regular.png)

*In general mode the four test pages were in the UE category. The three other searches returned empty lists. The panel shows the final total; the JSON below records the pages visited.*

![Dedicated mode reaches page four, finds Fixture roof and reports one addition](imgs/unreal-fab-assistant/seller.png)

*The dedicated search received the same four pages. “Fixture: roof” is fictional. The items-per-minute figure reflects mock responses, not live marketplace throughput.*

The dedicated scan ignores the three-page condition. Normally it follows pagination until that seller's results end. A failed request or repeated cursor can still interrupt it. The screenshot doesn't imply that the dedicated button will catch promotions offered by other sellers.

There's a catch for longtime users. The more up to date your collection is, the more likely you are to own everything on the first few pages. An early exit designed to avoid repeated checks can miss an old listing that went free today. This experiment shows **how a miss can happen**, not how often it happens on Fab.

## What does the counter call a success?

For the third test I put five items on one page to exercise [offer selection](https://github.com/RyensX/UnrealFabAssistant/blob/bb433695fb9762a9ac9d61c62796dd63ca1a6d5b/run.js#L92-L127) and the [success counter](https://github.com/RyensX/UnrealFabAssistant/blob/bb433695fb9762a9ac9d61c62796dd63ca1a6d5b/run.js#L180-L210). The mock store gave the two submissions different replies.

| Simulated product | What the program did |
|---|---|
| Already acquired | Skipped it, leaving the existing license alone |
| Paid offers only | Checked the details and skipped it |
| Both Personal and Professional free | Preferred Professional; counted one on a simulated HTTP 204 |
| Account state missing | Logged an error without submitting |
| Zero-price offer, simulated HTTP 200 | Submitted, but treated the unexpected response as an error and didn't count it |

The last two rows explain the problem with relying on a single number. **Never submitted, submitted without the expected response, and already owned** can all contribute zero. HTTP 200 was a deliberately constructed test case, not a claim about what Fab returns in production. Check important items individually in My Library.

The word Professional can be misleading too. The [Fab Standard License summary](https://www.fab.com/eula) says Personal and Professional grant the same scope of rights. Under that license, you can incorporate assets into projects subject to its terms, but you can't resell or give away the standalone assets. Check the license on each listing. [GPL-3.0](https://github.com/RyensX/UnrealFabAssistant/blob/bb433695fb9762a9ac9d61c62796dd63ca1a6d5b/LICENSE) covers the script, not the assets it adds to a library.

## The close button closes the panel

In the fourth test, I let the first catalog request go out, then clicked the top-right close button before the mock server returned any listings. Only after the panel disappeared did the test supply the roof. A simulated library request still followed. Its `afterClose` field in the report is `true`.

The [close handler](https://github.com/RyensX/UnrealFabAssistant/blob/bb433695fb9762a9ac9d61c62796dd63ca1a6d5b/tampermonkey.js#L120-L124) clears the display timer and removes the panel. It never tells the running scan to stop. **Dismissing the interface doesn't cancel the task or reverse a submitted action.**

The [start handler](https://github.com/RyensX/UnrealFabAssistant/blob/bb433695fb9762a9ac9d61c62796dd63ca1a6d5b/tampermonkey.js#L182-L206) is also worth reading. When clicked, it retrieves the current `run.js` from the GitHub `main` branch and executes it in the page. The version you read today needn't be the one you run next time. For these tests I pinned both files to one commit and checked their hashes.

[Section 1.8 of Fab's terms](https://www.fab.com/terms-of-service) addresses which interfaces may be used and restricts automated scraping for specified purposes. I couldn't establish that Epic has approved this third-party bulk tool. I also have no basis for predicting an account ban from a single run. For an account holding a team's production assets, I'd review each promotion on the official site rather than schedule unattended claims.

## The three rows I'd keep for a production

For a rainy street scene, I'd start with a tile for the eaves close-up, a tiling material for distant roofs and a damp-stain decal for the corner of a wall. For each, record the listing, account, license, available formats and intended shot. Download one representative file and check scale, texture channels and import compatibility before committing it to the scene.

A month later, a new editor can tell which tile to use, whose account has it and which shot it was tested in. Those three rows answer more of the questions that matter on day one than a counter showing thousands of additions.

**Reproduction:** [Offline browser test](sources/unreal-fab-assistant/check.cjs) · [Four case records](sources/unreal-fab-assistant/results.json). Tested with Node.js 22, Playwright 1.60.0 and Chromium. Pass a local checkout of the pinned revision to `node check.cjs /path/to/UnrealFabAssistant`. It uses isolated offline contexts and in-memory responses, without a browser account.
