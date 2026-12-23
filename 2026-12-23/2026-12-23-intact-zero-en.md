---
source: https://roboparty.github.io/INTACT-Zero/
repository: https://github.com/Roboparty/INTACT-Zero
related_paper: https://arxiv.org/abs/2607.26056
date: 2026-12-23
---

# INTACT-Zero: What Happens When You Push the Blue J Away from the Gripper?

[中文](2026-12-23-intact-zero.md) · December 23, 2026 · [RoboParty project page](https://roboparty.github.io/INTACT-Zero/)

A green E, a red P and a yellow A are already in place. A gripper reaches for the blue J. A hand pushes it away. The gripper follows. In the last seconds of [this 32-second clip](https://roboparty.github.io/INTACT-Zero/media/previews/jepa_tracking.mp4), the person lets go and the gripper brings the J back beside the E.

![Four moments from one clip: a person moves J, the gripper approaches and the letter returns beside E](imgs/intact-zero/tracking.jpg)

*Left to right, top row first: 26.25, 28.5, 30.5 and 31.85 seconds. All frames are from RoboParty's public recordings. [The longer test from 16:30](https://roboparty.github.io/INTACT-Zero/media/rollouts/jepa_eval.mp4#t=990) also shows other letters being moved.*

This tells us more than a perfect first attempt. A gripper replaying a fixed set of coordinates would close on empty space once the J had moved. Following the new position shows that the motion can respond to a change on the table. The gripper also doesn't immediately retrieve the letter while the person holds it. A final frame alone would miss that distinction.

## Which number is zero?

RoboParty reports **roughly 18 million policy parameters, 500 to 1,000 simulated trajectories per task and no fine-tuning on physical robot data**. Zero-shot transfer here means practicing the task in simulation and moving to hardware without another round of training. It doesn't mean learning to turn a cube on first sight. Earlier accounts of a dozen or so trajectories don't match the published training volume. The project page offers no experiment connecting the two numbers.

A trajectory is more than a still image. The [simulated letter task](https://roboparty.github.io/INTACT-Zero/media/sim/jepa_sim.mp4) shows synchronized left-wrist, head and right-wrist views, each labeled 320 × 240. The head camera shows where the letters are relative to one another. Wrist views reveal edges near the jaws. A sequence paired with actions can distinguish an approach that carries the block away from one that leaves it on the table.

![Five seconds into the simulation: left wrist, head and right wrist](imgs/intact-zero/sim.jpg)

*Three views of one run. The footage does not establish an RGB-only deployment or rule out joint states, task identifiers or other inputs.*

The team reports about 5 milliseconds for a policy inference on an RTX 5060. The reciprocal is 200 per second. Camera exposure, frame transfer, command delivery and motor response all take time, however. The number that matters for a moving target is the delay between its displacement and the first corrective motion of the gripper.

## How can a small policy change its mind?

[Junhan Sun and colleagues' earlier INTACT paper](https://arxiv.org/abs/2607.26056) offers a useful way into the idea. Take a sequence where the gripper pulls to the right and the block moves with it. The same experience can answer two questions:

- Given the current view and the action just taken, what should the next view look like?
- Given the current view and the desired change, which action produced that change?

The first trains a predictor of consequences. The second turns experience into a way of selecting actions. There is a catch. Putting J beside E describes the destination. The first move might be to open the jaws, lift them and reach farther away. Treating the destination as the next frame skips the very steps the robot needs.

[The lab's explanation](https://lab.roboparty.com/en/projects/intact) distinguishes local change between neighboring states from the gap between the present and a more distant goal. Both can be expressed as differences between vectors of visual features. The recorded action connects the two during training.

In the [original action-generation loop](https://github.com/zju3dv/INTACT-JEPA/blob/69f8a2e96c00417a1df1b321e736d2e2634ebe30/jepa.py#L254-L269), the program computes the gap to the goal. It combines that gap with the present state and an encoding of the previous action to produce the next action segment. A forward model predicts the resulting state. From there, the program recomputes the gap and repeats. This builds a short plan without first sampling and scoring thousands of alternative sequences.

Predicting the next state internally is different from looking at the table again after moving. The earlier code shows the former. The moving J gives us evidence of feedback in the behavior, but cannot identify the module responsible. [The INTACT-Zero release](https://github.com/Roboparty/INTACT-Zero/tree/fe1ee9573e324a710b997a5e193bb4ac4febc4ec) contains a website and recordings, without the training scripts, weights and controller configurations needed to reproduce these hardware results. We can't assume the old implementation shipped unchanged.

## Who changes the task in the six-minute take?

The team describes [this 6:42 recording](https://roboparty.github.io/INTACT-Zero/media/rollouts/cotrain_3tasks.mp4) as repeated trials with one jointly trained policy of about 18M parameters on a dual-arm Piper. Three stretches are worth inspecting:

| Time | Task | What to watch |
|---|---|---|
| 00:02 to 02:17 | Turn one face of a Rubik's Cube | One arm holds while the other applies torque. This is not a full solve. |
| 02:29 to 03:52 | Insert markers upright into a cup | The tip must clear the rim before the gripper releases. |
| 04:05 to 06:42 | Arrange J, E, P and A | The arms must select the right objects and place them next to one another. |

![Cube, marker, human changeover and the first letter arrangement in the shared-policy recording](imgs/intact-zero/three-tasks.jpg)

*01:08, 02:37, 03:57 and 04:37. A person sets up the letters in the third frame. A continuous take can include human resets. It doesn't show the robot choosing its next job.*

In the [cube recovery clip](https://roboparty.github.io/INTACT-Zero/media/previews/cube_recovery.mp4), the cube returns to the table after the first attempt. The gripper picks it up again. The ability to save a call to an operator after a miss is more useful in deployment than a highlight reel of perfect first attempts.

![The cube returns to the table and the gripper lifts it for another attempt](imgs/intact-zero/regrasp.jpg)

*Around 11, 18, 20 and 34 seconds. The retry is visible. Whether a learned policy or an additional controller initiated it is not.*

The fourth task, [putting earbuds in their charging case and closing the lid](https://roboparty.github.io/INTACT-Zero/media/rollouts/airpods_rollout.mp4), appears separately on Luna V3. The release shows two platforms but identifies only the three Piper tasks as sharing a jointly trained policy. We haven't seen evidence that one set of weights spans both robots and all four tasks.

## Which success rate belongs here?

The **95.33%** associated with the earlier paper averages separately trained models on four simulated benchmarks: PushT, Cube, Reacher and TwoRoom. A benchmark named Cube doesn't supply a success rate for twisting a Rubik's Cube with two physical arms.

Another easy number to misplace is **80.7%**. [InSpatio-R2S2R](https://r2s2r.inspatio.com/) tested INTACT on physical tabletop pick-and-place tasks in 88 standard-condition trials. Its rounded rate corresponds to roughly 71 successes. Fine-tuned π0.5 scored 92.0% and a code-based controller 81.8% in that comparison. There is a denominator and a baseline, but neither belongs to the marker or letter experiments here.

My next test would make all four letters grey, then randomly assign blue to a different letter. With J consistently blue in the clip, color and shape are both plausible cues. After changing the colors, move the pieces at random and report first-attempt success, success after one retry and human interventions per hundred trials. That would tell us which skills could travel to a different table.

**The strongest case here is for further investment in compact control policies.** If a contact task can be learned in simulation and corrected on hardware, the first savings may come from fewer hours of human teleoperation. The accounting still needs to include simulation setup, calibration, staging and resets. Spelling JEPA on a table leaves the much broader question of whether JEPA is “solved” wide open.
