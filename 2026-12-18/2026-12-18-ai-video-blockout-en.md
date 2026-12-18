# Is the Key Still There After a 180° Orbit? Let a Language Model Block Out the Shot

[中文](2026-12-18-ai-video-blockout.md) · December 18, 2026 · Opinion

I want a ten-second shot, all in one take. Here’s the entire brief:

> Start on the family photo on the table. Circle around the frame. Wait until Dad finishes saying “I lost that key years ago” before we see the key taped to the back.

An extra second makes a difference here. Show the key early and we’re watching a man lie. Show it late and we realize we just believed him. Both shots work. I want the second one.

A video generator could get the timing exactly right by making the key materialize on the back of the frame as Dad finishes his line. Now I’ve got a magic trick.

**I want the model to know that the key was there from the first frame. The camera just couldn’t see it.**

## A shorter prompt and a set that stays put

With language models, a good example and “do it like this” can sometimes replace a page of instructions about steps, formatting and exceptions. I think video will get there too. The interesting question is what happens between that short request and the first take.

Consider “turn the camera 180 degrees.” Pan in place and you’re looking at the room behind you. Walk halfway around the photo with the lens trained on it and you can see the back. Even after you specify an orbit, the moment the key comes into view depends on the camera’s distance from the table, how long it lingers at the side and how close the key is to the edge.

You could put all those numbers in the prompt. Then the director asks for another half second of hesitation, and you have to reconcile them all over again.

I’d rather have a language model write a small, executable scene. A slab for the table. A box with a little thickness and distinct front and back faces for the frame. A thin piece of geometry standing in for the key. Filmmakers call this rough layout a **3D blockout**. Put a camera in it and play the animation. Long before anyone has to worry about wood grain or the glint of adhesive tape, you can see whether you’re giving the lie away too soon.

![Simple 3D proxies alongside generated shots of street dancers, pedestrians carrying drinks and a runner in the woods](imgs/ai-video-blockout/previsworld.png)

*Image: [PrevisWorld](https://arxiv.org/abs/2612.02018). At the top right, two colored blocks stand in for the pedestrians. Even the drinks have assigned positions. The photo and the hidden key are my own example.*

## What I’d ask the language model to do

**Separate evidence from design decisions.** A multimodal model can read a storyboard, inspect a location photo and listen for the end of Dad’s line. A front view of the frame contains no record of its back. For fiction, the model can propose a backing, get approval and save it. To reproduce a real object faithfully, ask for another photo. A plausible guess is still a guess.

**Write down how the props relate to each other.** Define the key’s position relative to the backing. Slide the frame ten centimeters to the left and the key goes with it. Screen left and right may flip in a reverse angle, but the key stays on the same corner of the backing. When someone finally peels it off, attach it to that person’s hand instead. Start the next shot from that state.

**Rehearse the reveal.** Say Dad’s last syllable ends six seconds in. Assign the key a unique object ID. Alongside each frame, have the renderer output a map in which each visible object gets its own flat color. Count the pixels belonging to the key. If a sliver is visible at five seconds, adjust the speed of the camera as it passes the edge. If it’s still a hairline at eight seconds, find an angle where we can read its shape.

There are two tests here. The ID map tells me when the key becomes visible. A viewer who hasn’t read the script tells me when it becomes recognizable.

**Hand the rehearsal to the video generator.** For a model that accepts reference video, start with a plain animation shot from the chosen camera at the intended pace. Some systems can also take depth, camera paths or segmentation maps. Keep any unsupported data for checking the shot. Supply character references, views of both sides of the frame and a few words about materials, lighting and performance.

So far, the only thing we’ve checked geometrically is the rehearsal. The generator might still erase the tape or put a second key on the front. Check the finished shot again. At least we can now tell whether the camera move was wrong to begin with or the generator strayed from it.

## Two studies, two different scorecards

[ProxyGenBench](https://arxiv.org/abs/2611.34457) separates three jobs: preserve the intended structure, fill in what the rough animation leaves out, and match people, objects, sounds and actions to one another. Did the camera reach the back? Does the tape look real? Is Dad the one speaking? Each deserves its own check.

The benchmark covers 312 cases from 60 scenes and tests five video generators. The most relevant comparison is in [Table 2](https://arxiv.org/html/2611.34457v1#S3.T2). The researchers held text, other references and generation settings fixed while adding or removing the proxy. Of 50 matched video pairs, **14 pairs from five scenes** qualified for the cross-shot spatial consistency measure. The score rose from **0.833 to 0.952** with proxy guidance.

That’s a reason to try it on a scene with several camera setups. It’s not a test of our continuous orbit, and it doesn’t mean 95 out of 100 takes will make the cut.

[PrevisWorld](https://arxiv.org/abs/2612.02018) also evaluates the work of building the set. The researchers tested eight coding agents and six video generators across 205 tasks. They kept the creative brief fixed while varying the level of detail in the rehearsal. Here are the five-point scores from [Section 5.2](https://arxiv.org/html/2612.02018v2#S5.SS2), averaged over six video generators with the same coding agent producing the proxies.

| Rehearsal detail | Fidelity to the proxy | Perceptual realism |
| --- | ---: | ---: |
| L1: Simple shapes, positions and paths | 3.97 | 3.95 |
| L2: Articulated motion | 4.11 | 3.53 |
| L3: Detailed geometry for individual parts | 4.17 | 2.96 |

The result that gives me pause comes from a separate [end-to-end test in Section 5.3](https://arxiv.org/html/2612.02018v2#S5.SS3). Across 50 tasks and four video generators, the simplest blockout won among the three proxy levels on the seven-dimension average for every generator. Yet direct text-only generation beat even that blockout by **0.23 to 0.73 points**. The authors observed that the camera moves and timing produced by coding agents could feel mechanical. The generators picked up that stiffness, too.

There’s no contradiction. **Following the camera plan and making a good shot are different achievements.** I’d specify the thickness of the frame, the position of the key and the timing of the reveal quite carefully. Whether Dad purses his lips afterward or lets out a little breath, I’d like to see a few interpretations. I’m not going to animate his jaw first.

This is also why a shorter brief for the director needn’t mean less information for the generator. In the first study, all five models scored higher on the strict metric with detailed text than with minimal text alongside a coarse proxy. In the second, expanding a prompt could introduce camera directions that fought the animation. Spend the words on what the rehearsal can’t show.

## What goes from Three.js into the video model?

Duplicate the picture frame and peel the key off the back of the copy. From the front, the two pictures can be identical. Walk around to the back and they have to differ.

That’s why I’d keep more than the rehearsal video. **In Three.js, a hidden key and a missing key are different states. From the front, they produce the same image.**

I’d run the Three.js code written by the language model first. There are three ways to pass the result on. They can work together, but they make very different demands on the video model.

### Route 1: Send the rehearsal as reference footage

At 24 frames per second, the ten-second orbit gives us 240 frames of animation. Send the clip, views of both sides of the photo and the director’s note to a model that supports those inputs. The film crew needn’t train anything or upload JavaScript.

One subtlety: the second half of the **full** rehearsal already shows the key. That gives the generator a clue about the first half. But shoot only the front today and start a separate generation for the back tomorrow, and the second job won’t automatically inherit yesterday’s set. Render a new rehearsal from the saved scene.

### Route 2: Feed the model geometry for each frame

Start on the engine side. Assume the perspective camera and key are both in the scene graph and the animation has advanced to time `t`. This is enough to read the camera view, projection and the key’s pose at that instant:

```js
function sampleFrame(scene, camera, key, t) {
  scene.updateMatrixWorld(true);
  camera.updateProjectionMatrix();
  return {
    time: t,
    view: camera.matrixWorldInverse.toArray(),
    projection: camera.projectionMatrix.toArray(),
    keyToWorld: key.matrixWorld.toArray()
  };
}
```

The [object’s world matrix](https://threejs.org/docs/pages/Object3D.html) tells us where the key ended up when the frame moved. The [two camera matrices](https://threejs.org/docs/pages/Camera.html) transform points from the world into camera space and project them onto the image. We can read the key’s position even when it occupies zero pixels.

The snippet only reads matrices. To tell the model which surfaces are visible, render extra passes from that same camera. A depth map records the first surface along each line of sight. An object ID map tells us who owns that surface. Normals and motion vectors can have their own passes if needed. Agree on frame numbers, axes, units and depth conventions before export. A raw [depth buffer](https://threejs.org/docs/pages/DepthTexture.html) value generally isn’t a distance in meters.

Suppose we use just depth and a validity mask. Our ten-second shot gives us two stacks of images, each shaped `[240, height, width]`. **The trick is to teach the model to use the right geometry for the right part of the image at the right time.** Uploading two more files to an interface that only understands ordinary reference footage won’t teach it that skill.

### A working example: how DepthDirector was trained

[DepthDirector](https://arxiv.org/abs/2601.10214) takes an existing video and shoots it again from a different angle. It doesn’t read Three.js code. It estimates depth and camera parameters from the original footage, builds a mesh for each frame and renders depth from the new camera. A mask marks gaps where the original view supplied no reliable geometry. That’s a different question from the ID pass we used to find the key: “Do we have data here?” versus “Which prop is this?”

![Two paths into the video model: original footage above, target-view depth and masks below](imgs/ai-video-blockout/depthdirector.png)

*Source: [DepthDirector, Figure 3](https://arxiv.org/html/2601.10214v1#S3.F3). Start at the lower left. The colored depth images and black-and-white masks are compressed and combined. The orange blocks carry the new viewpoint’s geometry.*

[Section 3.3](https://arxiv.org/html/2601.10214v1#S3.SS3) spells out what “feeding it in” means. A video encoder (VAE) compresses the depth and mask sequences separately. The system stacks their features along the channel dimension. A trainable linear layer maps them to vectors the same width as the target video features, then adds them to the noisy target features at matching positions. The original clip is encoded separately and appended along the time axis so the model can refer back to the performance. When the authors [removed that clip](https://arxiv.org/html/2601.10214v1#S4.F8), subtle changes in facial expression became harder to preserve.

**Where does the answer come from during training?** The researchers used a 3D engine to film the same action simultaneously along eight camera paths. That gave them 8,000 videos from 1,000 dynamic scenes. Pick two cameras to see how a [training example](https://arxiv.org/html/2601.10214v1#S3.SS5) works:

| Data in one example | Job |
| --- | --- |
| Color footage from camera A | Show who is doing what |
| Depth and mask obtained by reprojecting A’s geometry into B | Guide layout in the new view and identify gaps |
| Synchronized color footage from camera B | Supply the training target, unavailable and unnecessary at inference |

During training, the system compresses B’s footage and mixes it with noise in a random proportion. Since it knows both the clean representation and the noise, it can calculate the direction between them. The model predicts that direction given the conditions above, and its error drives the update. That’s the paper’s [flow matching objective](https://arxiv.org/html/2601.10214v1#S3.SS4). “Velocity” here describes a change in the compressed representation, not the speed of a key on screen. Low-rank adapters (LoRA) let the system learn the task while the original video backbone stays frozen.

On our virtual set, we already have the geometry. We could render depth directly from B. But that changes what the model gets: complete depth includes information about the back that A couldn’t supply. I’d use the same export process for training and testing, holding out entire sets for evaluation. **The paper doesn’t establish that swapping in a new depth file gives an existing model access to the whole set.**

What if there’s no original footage at all? I’d render each take twice on the same clock: once as a blockout with depth and masks, once with the finished lighting and materials. Train with the first set of passes and the appearance references as conditions, the second as the target. Leave camera A out of training as well as production. That’s a different task from changing the viewpoint of an existing performance.

### Route 3: Let the model look up off-screen props

Here’s a design I’d try. Give every prop a stable ID across shots. Store its shape, appearance references, parent object and pose over time. For the key, save the shape once and record its position relative to the backing. Point the camera out the window and the record is still there.

A scene encoder could turn each prop into a group of vectors called scene tokens. As it generates a frame, the model could use cross-attention to look up relevant objects for that camera and image region. The renderer would also supply visibility information to distinguish **what exists on set** from **what belongs on screen right now**. Emphasizing the key’s existence without that distinction could give the game away early.

I’d deliberately train on pairs of shots that differ only in whether the key is taped to the back. Each scene record gets its own matching orbit as a target. At test time, hold the text, camera path and random seed fixed. Delete just the key’s record. The front should look the same; the difference should emerge only as we come around the back. If both versions still show a key, the model may just be guessing how the story goes.

## When is a set worth building?

For a close-up of someone taking a phone call by a window, I’d try direct generation first. But suppose we’ll shoot this table ten times and next episode the daughter turns the frame around and takes the key. Now I want to keep the set, along with approved looks, prop states and previous camera setups. I can pick up an overhead shot without guessing the width of the table all over again.

The economics depend on retakes. Suppose a generation costs 10 yuan and it takes 15 attempts to get a usable shot. That’s 150 yuan. Suppose the blockout and rehearsal cost another 2 yuan, but we get the shot in three attempts at the same unit price. That’s 32 yuan, about 79% less. These are hypothetical figures, excluding labor. If both routes take 15 attempts, the rehearsal costs extra. Processing a reference video might even make each generation more expensive.

I’d test this with the same generator, duration, resolution and attempt budget for both groups. Give both the same dialogue and prop description. Only one gets the animated blockout. Then add a return trip to the starting position. Is it still the same family photograph? Mix the takes together for a blind screening. Count early reveals, ask which word viewers heard just before they recognized the key, rate the performance and tally the cost per accepted shot including setup and revisions. None of the three papers has run that test for us.

I suspect plenty of directors will never see a blockout. Software might build it in the background, or a future video model might remember the whole set on its own. The test I care about comes after we’ve seen the take. Can I give just one more note?

> Keep everything else. Let us believe him for another half second.
