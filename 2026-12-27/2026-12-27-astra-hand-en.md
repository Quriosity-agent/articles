# Astra Hand: Why Changing the Ball Makes the Hand Look More Real

[中文](2026-12-27-astra-hand.md) · [Source](https://github.com/petergpt/astra-hand) · [Rotate the model](https://hand-movement.petergostev.chatgpt.site/#3d/6/4/44/auto)

Cover the wrists in the animation below. The hand on the left looks like it's holding a ball. The one on the right looks like it's working hard to squeeze it. One of the best clues is a strip of teal foam poking through a gap between two fingers.

![The author's synchronized comparison of the first and sixth grips](imgs/astra-hand/grip.webp)

[petergpt's Astra Hand](https://github.com/petergpt/astra-hand/tree/7be9becab8ea78a50ce5594f9100606ff50e9790) preserves six independently compilable C++20 implementations. The author credits GPT-6.3-Astra with building the first hand and revising it five times. Each version performs eight actions, including a finger snap, a pen spin and a coin walk across the knuckles. Each action lasts four seconds at 24 frames per second.

The wrist angle, nails and lighting all change between versions one and six. That makes it hard to isolate what sells the effort. With the source in hand, we could reshoot the scene.

## One hand, one line changed

We paused version six at frame index 44, displayed as frame 45 in the player. In a separate copy we changed the return value in [foam.h](https://github.com/petergpt/astra-hand/blob/7be9becab8ea78a50ce5594f9100606ff50e9790/versions/06/foam.h#L43-L63), leaving the pose, camera, materials and lights alone.

```cpp
// Original
return (surface-strain*push)*factor;
// Control: remove the outward displacement under load
return surface*factor;
```

| Control: outward push removed | Original: outward push intact |
|---|---|
| ![The foam recedes behind the fingers](imgs/astra-hand/v6-no-push.png) | ![Teal ridges rise between the fingers](imgs/astra-hand/v6-original.png) |

The fingertips still sink into the ball on the left. On the right, two ridges curl around the sides of the fingers, changing even the shadows near the nails. **An indentation tells us the finger touched the ball. The ridge beside it tells us how soft the ball is.**

Here's a rough image measurement. In both 1280 × 720 renders, we counted pixels where `min(G, B) - R > 50` in 8-bit RGB, within `490 ≤ x < 760` and `200 ≤ y < 460` from the top left. The control had **3,783** teal pixels. The original had **7,528**. The ratio stayed close to two at thresholds of 40 and 70. This measures visible color area from one camera, not grip force or foam volume.

## Where does a fingerprint go after release?

![Our local render of version one at the same frame index, 44](imgs/astra-hand/v1-original.png)

This is the actual first version. It [already made room for fingers](https://github.com/petergpt/astra-hand/blob/7be9becab8ea78a50ce5594f9100606ff50e9790/versions/01/main.cpp#L174-L190) by starting with an ellipsoid and smoothly pushing its surface back near the hand. Version six addresses three more questions.

1. **Which finger moves first?** The [motion code](https://github.com/petergpt/astra-hand/blob/7be9becab8ea78a50ce5594f9100606ff50e9790/versions/06/move.h#L793-L906) gives compression and release different speeds. Four fingers have individual timing offsets. The little finger gets extra curl and spread, and the wrist rocks back as the grip lets go.
2. **Where does the foam go?** The [surface function](https://github.com/petergpt/astra-hand/blob/7be9becab8ea78a50ce5594f9100606ff50e9790/versions/06/foam.h) assigns widths and amplitudes to six directions, three aimed at gaps between fingers. The push term scales with the square of the squeeze parameter. Going from 0.5 to 1 quadruples that term. A separate [contact calculation](https://github.com/petergpt/astra-hand/blob/7be9becab8ea78a50ce5594f9100606ff50e9790/versions/06/field.h#L258-L296) keeps the foam from curling over the nails.
3. **What happens when the fingers lift?** The [recovery code](https://github.com/petergpt/astra-hand/blob/7be9becab8ea78a50ce5594f9100606ff50e9790/versions/06/foam.h#L8-L42) anchors five dents to the ball, each with its own depth and timing. The fingers can lift while their impressions linger for a few frames. Anchor each dent to its fingertip instead and the retreating hand would seem to drag the surface along without touching it.

The trade-off is specificity. Knowing the size of the ball and the shape of the grip lets the programmer place those ridges and dents in advance. Substitute a paper cup and someone still has to decide where the rim buckles and whether it springs back.

## What did $500 buy?

![The author's six finger snaps at frame index 10](imgs/astra-hand/six-snaps.jpg)

Look at the contact between thumb and middle finger in each snap. The price labels could easily suggest that generating the bottom-right hand costs $500 every time.

The author's [usage log](https://github.com/petergpt/astra-hand/blob/7be9becab8ea78a50ce5594f9100606ff50e9790/reference/usage.csv) and [pricing notes](https://github.com/petergpt/astra-hand/blob/7be9becab8ea78a50ce5594f9100606ff50e9790/REFERENCE.md#development-time-and-tokens) describe a Codex subscription experiment. The labels are rounded API equivalents for **cumulative development work**. The first version accounted for about $9.95. The sixth pass added $212.05, bringing the total to $499.92 over roughly 52 hours and 48 minutes. That's neither an invoice nor a rendering fee.

What we get at the end is a program. Its native renderer computes the shape, skin, props and lighting on the CPU. Rendering another frame requires no model call. Six checkpoints on one development path also tell us little about what a fiftyfold budget increase would buy on another project.

## Reproducing the comparison

On macOS or Linux, with Python 3.9 or newer and a C++20 compiler, run these commands at the [repository](https://github.com/petergpt/astra-hand) root:

```sh
python3 hand.py check
python3 hand.py render 1 squeeze 44 --width 1280
python3 hand.py render 6 squeeze 44 --width 1280
```

For the control, make the one-line change in a separate copy and repeat the last command. The result is in `renders/v06/04/044.png`. On a Mac, all 48 combinations passed the [quick check](https://github.com/petergpt/astra-hand/blob/7be9becab8ea78a50ce5594f9100606ff50e9790/hand.py#L140-L155). Each check renders three frames at 160 pixels wide: the endpoints must match and the action sample must differ from the first frame. We did not verify all 4,608 frames at 4K.

![Local six-way comparison running in Chrome](imgs/astra-hand/local-compare.jpg)

The [browser viewer](https://github.com/petergpt/astra-hand/tree/7be9becab8ea78a50ce5594f9100606ff50e9790/viewer) needs the [v1.0.0 offline bundle](https://github.com/petergpt/astra-hand/releases/tag/v1.0.0). We verified 143 asset checksums and tested orbiting, playback and version switching in desktop and phone-sized Chrome viewports.

Use **Compare** for timing. It plays synchronized, pre-rendered footage. To look behind the fingers, switch to **3D model**. WebGL draws a mesh while you drag; WebAssembly workers can refine the paused view in tiles. For a good test of the grip, turn the ball slightly and step through the release. Watch whether the dents stay on the ball as the fingers move away.
