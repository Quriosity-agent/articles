# A Zero-Second Shot Failed. A Phone That Switched Hands Passed: Testing AI Film Crew

[中文](2026-12-07-ai-film-crew.md) · [Version 2.2.0](https://github.com/jiayushi1-ux/ai-film-crew/blob/b31b6edf92951adbb4c423b6ad137eb164e2ccbb/README_EN.md), committed December 7, 2026. Local checks run December 8.

A man stands on a rooftop parapet, a black phone in his right hand. A woman walks over from a green metal door and stops two steps away. Cut closer: he looks down, rubbing his thumb along the rim of the phone. It's a more filmable direction than “he feels anxious.” It also gives a script supervisor something concrete to check: **what happens if the phone suddenly appears in his left hand?**

## What the crew hands over

Elio_AIGC's AI Film Crew divides the preparation for a video generation into jobs. The script and art role records facts the production must preserve. The director translates them into opening positions, eyelines, cuts and end positions. An engine-specific compiler then packages the asset descriptions and shot instructions. Most of the “crew” consists of written instructions for an AI assistant; the validators and compilers are executable Python. Installing the package doesn't install a local video model. [Workflow guide](https://github.com/jiayushi1-ux/ai-film-crew/blob/b31b6edf92951adbb4c423b6ad137eb164e2ccbb/WORKFLOW.md)

Why two downstream paths? Consider an empty set reference. The project's MAGI-2 instructions ask for a level wide view from roughly human eye height. Its Seedance 2.5 instructions call for a view looking down at about 45 degrees to establish the layout. **A reference angle isn't a shooting angle.** An overhead can tell the model where the green door is without committing the director to an overhead opening shot. Someone still needs to look at the reference: did the door move to the wrong side? Is there already a person on the supposedly empty roof? The [director's five visual checks](https://github.com/jiayushi1-ux/ai-film-crew/blob/b31b6edf92951adbb4c423b6ad137eb164e2ccbb/skills/director-beat-designer/SKILL.md) explicitly deal with the pictures themselves.

## Two deliberate errors

In temporary directories, I copied each engine's supplied example to `plan.json` and ran its own `scripts/build.py`. No plugin was installed and neither video service was called.

| Local input | Observed result |
|---|---|
| Original Chinese MAGI-2 example | Passed: one group, two shots, eight seconds. Wrote two Markdown files: asset prompts and video shot prompts. |
| Original Seedance 2.5 example | Passed: one group, two shots, 7.5 seconds. Wrote the same two kinds of files. The shots run 3.5 and 4 seconds on paper. |
| Set the first shot to zero seconds in each example | Both validators exited with code 1 and identified the duration error in group one, shot one. |
| Restore the Seedance duration; specify the left hand in shot two | Exit code 0. The opening still specified the right hand, with no action transferring the phone. |

![Local validation: a zero-second shot fails, while a right-to-left hand change passes](imgs/ai-film-crew/continuity-test.svg)

*Diagram of our checks, not generated footage. The [unmodified example](https://github.com/jiayushi1-ux/ai-film-crew/blob/b31b6edf92951adbb4c423b6ad137eb164e2ccbb/skills/seedance25-m2v-director/references/schema-example.json) does not name the left hand in shot two. I introduced the inconsistency.*

This doesn't show that a video model would draw the wrong hand, or that an assistant reviewing the prose couldn't spot it. It establishes something narrower: this compiler enforced the duration constraint but didn't reject that particular contradiction between two passages of text. Its deliverables were prompts, not approved reference images or finished shots.

## Where I'd use it on a shoot

I'd add one continuity note: “The phone stays in his right hand. Show the transfer if he changes hands.” Check the shot descriptions against it, generate the first group, then inspect the phone, the eyelines and the distance between the actors on either side of the cut. If the phone is already in the wrong hand on the character board, fix the board. If the board is right but the second shot says left, change that sentence. Only if both are right and the image still comes back wrong is another generation the obvious next move.

That distinction is worth more than a list of agent roles: a bad cut can send you back to one picture or one sentence instead of sending the whole scene through the generator again. Which video engine would actually make the better scene remains untested here.
