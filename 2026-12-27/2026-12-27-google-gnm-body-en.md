---
source: https://mp.weixin.qq.com/s/M55kMMRZrnAjZeW1TivHqg
canonical: https://github.com/google/GNM/blob/main/gnm/shape/README_BODY.md
date: 2026-12-27
---

# Google GNM Body Can Transfer a Smile. Why Is the Face Harder?

[中文](2026-12-27-google-gnm-body.md) · [Original WeChat article](https://mp.weixin.qq.com/s/M55kMMRZrnAjZeW1TivHqg) · [Interactive Body demo](https://google.github.io/GNM/body/index.html) · [Previously: blinking and gaze](../2026-12-21/2026-12-21-google-gnm-head-en.md)

An actor sits at a table, smiles with his lips closed and picks up a cup. Cut from a close-up to a wide shot. The corners of his mouth lift at exactly the right moment, but the audience thinks someone else has taken his place. Freeze the shot. His chin is shorter.

That continuity error gets at an odd property of Google's GNM release. **You can hand the full-body model the smile from the close-up. You can't hand it the actor's face the same way.**

Two entries four days apart in the [release log](https://github.com/google/GNM#news) describe operations that run in opposite directions. Head Prediction, released December 17, takes a photo or monocular video and estimates head parameters. The December 21 Body preview takes human parameters and generates a complete 3D mesh. To connect the two, we still have to work out how that particular face fits onto a particular skeleton.

## Watch the knees, then the waist

![Google's animation compares skeleton changes, body shape changes on a fixed skeleton, and the posed full model](imgs/google-gnm-body/gnm_body_demo.gif)

*Source: [GNM Body guide](https://github.com/google/GNM/blob/69a73d4e70c0daacdb2af9e71cc8e52260868781/gnm/shape/README_BODY.md). Watch the knees on the left and the waist in the middle.*

On the left the bones change length. In the middle the skeleton stays fixed and the surface changes around it. Two actors can find the sleeves of the same jacket too short for different reasons: one has longer forearms, the other has thicker upper arms. An animator trying to keep a hand on a cup handle needs to know which measurement changed.

Body has **37,105 vertices** in one topology spanning the head, hands, eyeballs, teeth, tongue and the rest of the body. Its 930 degrees of freedom describe what the model accepts as input. They aren't 930 measurements you can extract from a selfie.

| Input | How Body uses it | What a close-up supplies |
|---|---|---|
| Identity, 352 | 61 bone scales plus 100 body, 100 face, 80 dental, 8 hand and 3 eyeball coefficients | Head geometry to fit against. Leg length needs other evidence. |
| Expression, 383 | 100 per eye region, 150 lower face, 32 tongue, 1 pupil | The complete Head expression vector transfers directly. |
| Pose, 195 | Three rotation values per control joint across 64 joints, plus three root translations | Head, neck and eye rotations need matching coordinate frames. The reach for the cup needs separate animation. |

## Same 17,821 vertices, different face

![GNM Head's controls separate identity, expression and pose](imgs/google-gnm-body/gnm_head_demo.gif)

*Source: [GNM Head controls](https://github.com/google/GNM/blob/69a73d4e70c0daacdb2af9e71cc8e52260868781/gnm/shape/README_HEAD.md).*

The standalone head has 17,821 vertices. Body has a head group with the same topology. That gives us a common reference for comparing the positions of the nose, chin and corners of the mouth.

The formulas that put them there differ. Head uses 170 coefficients for head shape and another 83 for eyeballs and teeth. Body starts with a skeleton and a build that already account for some of the head's shape. Its 100 face coefficients describe **what still needs to change relative to that starting point**. Imagine one tailor writing down the full length of a pair of trousers and another recording how many centimeters to add to a pattern. Trimming the first order form to fit the second won't make the measurements interchangeable.

The [compatibility notes](https://github.com/google/GNM/blob/69a73d4e70c0daacdb2af9e71cc8e52260868781/gnm/shape/README_BODY.md#compatibility-with-gnm-head) single out expression as an exception. Both models use the same 383 expression components in the same order, with the same names and basis. The way the actor smiles can travel intact. Which teeth the smile reveals still depends on the target's dental arch and lips.

## A quiet way to lose the intended identity

The WeChat walkthrough generates a smiling face from an expression, then another face from an identity, and exports the first mesh. The [model implementation](https://github.com/google/GNM/blob/69a73d4e70c0daacdb2af9e71cc8e52260868781/gnm/shape/gnm_xnp.py#L535-L584) fills omitted inputs with zeros. The second call never changes the vertices returned by the first.

Given a loaded standalone model called `head` and the two samples from the example, put both inputs in one call to export the intended person smiling:

```python
import trimesh

vertices = head(identity=identity_sample, expression=happy_expression)
mesh = trimesh.Trimesh(vertices=vertices, faces=head.triangles, process=False)
mesh.export("smiling_head.obj")
```

That fixes the combination **within Head**. Substituting `body` for `head` won't produce a suitable 352-dimensional identity. And the OBJ captures just that instant. Keep the expression sequence if the director might want the smile to start half a second later.

## How I'd test the cup shot

I'd establish the actor's height and approximate proportions first. Then I'd align the reconstructed neutral head with Body's head, check vertex correspondence, and compare the bridge of the nose, cheekbones and jaw. I'd adjust Body's face coefficients to bring those points closer together, reserving a profile photo for an independent check of the forehead-to-chin silhouette. That's a proposed fitting procedure, not a one-click feature of the selfie pipeline.

With the identity fixed, I'd feed the expression sequence to the full-body character. Once the hand grips the handle, turn the wrist outward. This is a good test of a feature hidden behind the 64 control joints: 24 additional twist joints computed by the rig.

The [deformation code](https://github.com/google/GNM/blob/69a73d4e70c0daacdb2af9e71cc8e52260868781/gnm/shape/gnm_deformation_rig.py#L851-L862) distributes rotation along the long axis of a limb. For an extracted twist of 80 degrees, three helpers take 20, 40 and 60 degrees respectively, letting the forearm turn gradually along its length. The animator doesn't have to key another 24 tracks.

As the cup reaches the mouth, watch the inside of the elbow. Does it cave in under a deep bend? Do fingers pass through the cup? The [preview ships without trained pose correctives](https://github.com/google/GNM/blob/69a73d4e70c0daacdb2af9e71cc8e52260868781/gnm/shape/README_BODY.md#limitations). Extreme bends can still cause volume loss or self-intersection, and contact with the prop needs a separate check. Skin materials, hair, wardrobe and lighting are still production work.

**I'd use Body first as a reusable model for rehearsals.** Put the same performance on two different builds and a director can compare the timing of a pause that afternoon. But before cutting between a close-up and a wide shot, I'd freeze both just before the smile. If the actor doesn't look like the same person at rest, perfect timing won't save the cut.

---

This analysis draws on the WeChat walkthrough, official specifications and source code. I did not run the full fitting or rendering pipeline locally. Both animations come from Google GNM, with the [original license](imgs/google-gnm-body/LICENSE.txt) included.
