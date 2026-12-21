---
source: https://x.com/EeAkkzdtv/status/2134810535090921483
canonical: https://github.com/google/GNM
date: 2026-12-21
---

# Google GNM: Why Can a 3D Character Blink but Still Miss Your Gaze?

[中文](2026-12-21-google-gnm-head.md) · December 21, 2026 · [Original post](https://x.com/EeAkkzdtv/status/2134810535090921483) · [Google GNM](https://google.github.io/GNM/)

Look at the top row. A man sticks out his tongue and casts a sideways glance. The blue head in the third column catches the expression. By the fourth column his hair, face and clothes have all changed, but the mischief survives.

![Input footage, 2D landmarks, a fitted 3D head and a different character performing the same expression](imgs/google-gnm-head/teaser.png)

*Source: [Google GNM Prediction](https://github.com/google/GNM/tree/main/gnm/prediction). The characters on the right come from the Android XR Unity samples.*

The last arrow is easy to misread. **Column three shows reconstruction. Column four shows performance transfer.** A selfie gives the system enough evidence to estimate a head with eyeballs, teeth and a tongue. To make a different character glance sideways and stick out its tongue, you need to translate that performance into controls its rig understands. The braids and jacket came with the character.

Two dates in the [project history](https://github.com/google/GNM) explain what changed. On July 28, 2026, the team published the GNM Head technical report describing how a set of numbers can represent a head. GNM Prediction, released on December 17, tackles the inverse problem: how do you estimate those numbers from an ordinary photograph or a single camera’s footage?

## How much wider is a smile?

Put a neutral portrait next to a picture of the same person grinning. The corners of the mouth pull apart and the cheeks fill out. Reconstruct each head independently and the model might mistake the fullness of a smile for a permanent feature. Play the results in sequence and the actor seems to become a different person mid-grin.

The [GNM Head technical report](https://arxiv.org/abs/2607.23687) describes how high-resolution 3D scans and artist-built samples of specific anatomical structures inform the range of shapes the model can produce. The [full head model](https://github.com/google/GNM/tree/main/gnm/shape) splits a performance into several groups of parameters:

| Parameters | What the full model contains | What happens during a take |
|---|---|---|
| Identity, 253 dimensions | 170 for the head, 3 for eyeballs, 80 for teeth | One underlying shape can carry through a photo set or video |
| Expression, 383 dimensions | 100 per eye region, 150 for the lower face, 32 for the tongue, 1 for the iris | Each frame can differ, down to a wink on one side |
| Joint rotations and global translation | Head and eye rotations, plus overall position | The eyes can turn toward a door before the head follows |

Identity here means underlying geometry. Having 80 coefficients for teeth doesn’t give the system 80 measurements of someone’s teeth from a closed-mouth portrait. The model has to infer what it can’t see. For a close-up with a toothy grin, I’d shoot a smiling reference so the fit has something to check against.

## Using a flat image to correct a 3D head

![Two branches estimate landmarks and an initial mesh, then feed a fitter and an OpenXR mapper](imgs/google-gnm-head/pipeline.png)

*Source: [GNM Prediction pipeline overview](https://github.com/google/GNM/tree/main/gnm/prediction#pipeline-overview).*

Follow the arrows. The image supplies two kinds of evidence. The landmark regressor (GLR) predicts **729 two-dimensional points on the face and inside the mouth**, with an uncertainty estimate for each. The mesh regressor (GMR) estimates an initial set of 3D head parameters. The 729 points are landmarks, not a count of vertices in the mesh.

Suppose the corner of the blue mouth sits too low. The fitter projects the 3D mouth corner back through the camera, measures its distance from the landmark in the image and adjusts the parameters. Anatomical constraints, penalties for surfaces passing through each other and continuity across frames all matter. Move a mouth corner into perfect alignment at any cost and you might distort the rest of the face.

The part I’d most want for a shoot is the video constraint: **one identity for the take, separate expressions and poses for each frame.** When a profile turns back toward the camera, the fit can draw on details that were easier to see at other points in the shot. A single photo works too, but it lacks that extra evidence.

## The blink works. Why is the stare fixed?

Suppose the character blinks on cue but keeps looking straight ahead. Check for a missing set of controls first. The [official rigging instructions](https://github.com/google/GNM/tree/main/gnm/prediction#driving-an-openxr-character) describe two separate connections:

1. Map the fitted expression to 68 OpenXR blendshape channels and bind them to the corresponding shapes on the character. For instance, `eyes_closed_l` closes the left eye.
2. Apply the head and eyeball rotations from `rotations` to the corresponding bones. How far the lid closes and where the eyeball points are different questions.

If the gaze is right but the eyes still look like glass beads set into the face, inspect the materials and the contact between lids and eyes. This diagram unfolds the model’s surfaces to show where each gets its texture.

![Seven UDIM tiles separate the skin, inner and outer surfaces of both eyes, teeth and gums, and tongue](imgs/google-gnm-head/uv_flow_quads_udim.png)

*Source: [GNM Head’s UDIM layout](https://github.com/google/GNM/tree/main/gnm/shape#udim-coordinates).*

Tile 1002 holds the left sclera, pupil and iris. Tile 1003 is reserved for the cornea over them. The right eye gets 1004 and 1005. A rendering artist can keep fine detail in the iris while the cornea reflects a bright window. The diagram supplies texture coordinates. It tells you neither the pattern of this particular actor’s iris nor how to light the room.

## What to keep before rendering

Open the official [fit_gnm_to_video.py](https://github.com/google/GNM/blob/main/gnm/prediction/examples/fit_gnm_to_video.py) example. Here’s the line where I’d pause:

```python
observations, fitted_parameters = pipeline.process(...)
```

The script then uses Mitsuba to render a mesh overlay on the footage and writes `fit.mp4` by default. That’s a useful review copy. To edit the gaze on another character, capture `fitted_parameters` before the render and keep the frame rate and frame indices with them. Save only the MP4 and the animator gets pixels again.

Here’s a five-second test I’d run, not a result from a local benchmark. Have the actor look into the lens, glance at the door, wait half a second, turn their head to follow and blink once. Step through the source, the blue mesh and the final character side by side. If the mesh loses that half-second lead, check tracking and temporal smoothing. If the mesh gets it right but the character’s eyes and head turn together, check the bone mapping. If the motion is right but the window reflection sticks to the pupil, check the corneal material and lighting.

The [project site](https://google.github.io/GNM/) lists the code and model assets under [Apache 2.0](https://github.com/google/GNM/blob/main/LICENSE), which permits commercial use. The repository also credits Salvador Medina’s MIT-licensed work for part of the tongue animation meshes. Check permissions for the actor’s footage and third-party characters separately. The three project illustrations are accompanied by the [original license](imgs/google-gnm-head/LICENSE.txt).

The most valuable thing in that shot is the half-second lead the eyes have on the head. Keep it in editable form and when the director says, “Let him hesitate a little longer,” the animator knows which curve to move.
