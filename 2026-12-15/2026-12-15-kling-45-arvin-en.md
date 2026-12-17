# Writing 45 Seconds for Kling 4.5: How Arvin Connects Shots 9 and 10

[中文](2026-12-15-kling-45-arvin.md) · [Arvin's X post](https://x.com/Arvin010717/status/2132812405474500880) · [Full article](https://x.com/i/article/2132809376989908993) · December 15, 2026

Shot 9 gets one second. A blow catches a giant creature in the side. Its body bends before it flies out of frame. Shot 10 changes the camera angle. Already hurtling backward, the creature skips across the water, spreads its wings and finally brakes. Its tail keeps swinging.

Of all the details in Arvin's account of directing Kling 4.5, I'd keep the tail. **It lets the audience see the force of the previous shot outlast the moment the body stops.**

[Our earlier piece](../2026-12-14/2026-12-14-kling-45-preview-en.md) examined the clock in a launch reel. This time we're looking at how a creator budgets that time. This reading draws on Arvin's published prompts and screenshots. I haven't seen the full generation logs or independently reproduced the films.

## Can you tell who hit whom?

![In Arvin's example, a fist on the left meets a golden barrier on the right](imgs/kling-45-arvin/contact.jpg)

*Source: [Arvin's article](https://x.com/i/article/2132809376989908993). This is a separate example involving a fist and a shield. Cover the comments and you can still tell which side supplies the force and which resists it.*

Back at sea, a prompt can specify a sweep, a launch and a stop, yet produce something that looks like a cutout sliding across the frame. Arvin gives each verb a visible consequence:

| Script time | What the shot establishes | What to look for in review |
|---|---|---|
| 10.5–11.5 s, shot 9 | A turning body drives the sweep. The target's flank buckles before it leaves the point of contact. | If the target recoils before contact, the hit loses its weight. |
| 11.5 s, edit | The camera moves close to the target, which is already in motion. | Compare the frames on either side. Does the target stop and launch a second time? |
| 11.5–13.0 s, shot 10 | Repeated skips across the water, wings opening before the last one, a delayed swing of the tail. | Does the wake trace a path? Does the speed change after the wings open? |

Arvin advocates completing an action within each shot. Why split a single blow across two? Shot 9 answers **whether the force transferred**. Shot 10 answers **how the target shed that momentum**. Each shot resolves a question and hands its consequences to the next.

![Orange and green light collide at the center of another image from Arvin's article](imgs/kling-45-arvin/impact.jpg)

*Another screenshot from the same article, not the next frame after the shield. The colors are legible at the peak of the flash. To tell who was thrown back, we need to see what happened on either side of it.*

## Leave room for the next action

Arvin likes to start in Midjourney, working out the line quality, depth, placement, distance between subjects and color contrast. His preferred version is a personal choice. [Midjourney's style reference documentation](https://docs.midjourney.com/hc/en-us/articles/32180011136653-Style-Reference) distinguishes qualities such as palette and texture from specific people and objects. Consistent brushwork and useful blocking deserve separate checks.

Picture a dramatic poster with two figures pressed against opposite edges and the middle already filled with fire. As an opening frame, it spends the moment of impact before the shot can begin. Back up a beat. Show the arm still drawn back, the target and the distance between them. Now the audience has room to see acceleration and contact.

I'd ask the artist to trace three things with a finger on the still: where the movement starts, where it lands and who goes where afterward. If that last answer is unclear, reframe before changing image generators.

## A quiet scene has a point of contact, too

Arvin translates emotion into hand movements, eye lines and sounds. Try that approach on an original scene. A daughter is backstage after a performance. She thinks her father missed the show.

> Her father stands on the right, blue lockers behind him. On the left, she packs her costume without looking up. He slides a crumpled ticket stub across the table. Paper scrapes wood. Still folding a sleeve, she glances at the ticket. Cut to her hands. She smooths the already folded cuff once more before pinning the ticket under a finger.

The ticket arriving on the table does the work of the blow. That extra pass over the cuff gives us time to read her response. Mute the dialogue. Can you see when her attitude begins to change? Then listen for the scrape of paper. Does it precede her glance? Two reviewers can agree on those questions more easily than on whether the acting feels natural.

## Put the reasoning model on continuity duty

Arvin favors GPT-6.3 on High for a five-act, 32-shot prompt. Divide 45 seconds by 32 and each shot gets **1.41 seconds on average**. At 24 fps that works out to roughly 34 frames per shot. A two-frame hold lasts about 83 milliseconds. [Higgsfield's product page](https://higgsfield.ai/kling/4-5) specifies clip duration. That tells us little about whether a written hold will land on those exact frames.

I'd first ask the writing model to compare the end of each shot with the beginning of the next. Here's a review prompt that leaves the script intact:

> Preserve dialogue, total duration and shot numbers. For each shot, list opening positions, the trigger, the first visible change and anything still moving at the cut. Compare that state with the next shot. Report only discontinuities and the smallest proposed fixes. Mark anything the text can't settle as “check footage.”

To test whether a higher reasoning setting earns its keep, fix the opening image, shot budget and video settings. Get a script at each setting, allow equal retries and review all takes blind. Count correctly ordered contacts, edits that work as generated and seconds kept. Arvin shares successes and preferences, without a matched comparison or a log of failed attempts. For a production team the most revealing question is simple: **when the hit in shot 9 carries into shot 10, do we have to shoot it again?**
