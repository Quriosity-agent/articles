# How to Drop a Stitch in GLSL: Inside a Procedural Shader

[中文](2026-12-01-glsl-studies.md) · [Original post](https://x.com/gokayfem/status/2126732102112841964) · December 1, 2026

Look inside the gap in the right-hand swatch. It isn't an empty slit: short lengths of yarn still cross it. The strand that used to reach up and interlock with the row above has gone slack, not disappeared. Those surviving bars are what make the gap read as a dropped stitch rather than a cut.

![Two knit swatches: intact loops on the left, a ladder of loose horizontal strands on the right](imgs/glsl-studies/knit-comparison.jpg)

*Local WebGL 2 renders, 512 × 384 pixels per panel. Right: the original shader. Left: the special stitch column moved out of frame. The lighting, dye, framing and resolution are unchanged.*

## Which strand goes in front?

Gökay Aydoğan's [November 28 post](https://x.com/gokayfem/status/2126732102112841964) announced 307 procedural shader examples, covering subjects from water to clouds. The [repository revision examined here](https://github.com/gokayfem/glsl-studies/blob/eedc89ba80088e3037cd4b8c739bc658a9e850db/README.md) lists **454 studies**. “Studies” is a useful distinction: some files draw an entire frame, while others supply functions that need a host shader.

The [dropped-stitch study](https://github.com/gokayfem/glsl-studies/blob/eedc89ba80088e3037cd4b8c739bc658a9e850db/textiles/lib/11_unraveling_knit_with_a_dropped_stitch.glsl) starts with control points that trace the path of a knitted loop. A spline connects them. Where two loops cross, proximity alone cannot tell you which strand to draw: both occupy the same patch of screen. The shader also calculates how far the front of each rounded segment extends toward the viewer. That depth test keeps the over-and-under pattern legible even where both strands are the same color.

Column zero gets a different path. Instead of curving up into loops, the yarn crosses the gap and sags between its ends. The loop immediately below the ladder grows broader and taller. To test the explanation, we changed all three occurrences of `id.x==0.` to `id.x==9999.` and rendered again in Chrome. Moving the exceptional column offscreen gave us the left panel. This is a picture of what a dropped stitch **looks like**, not a simulation of a running stitch working its way down a garment. The shader takes a resolution, not a time input.

## What “no meshes” leaves out

There is no wool photograph here and no imported mesh for each individual loop. The host still draws a triangle covering the screen. For every pixel it covers, the GPU runs the fragment shader to decide whether we see background, yarn or shadow. What disappears from the workflow is the *cloth model*, not the triangle. The twist and fine fibres on the yarn are calculated rather than stamped from a repeating image.

That distinction matters when an art director asks for a revision. Move the ladder sideways? Change which column gets the exceptional path. Make the yarn thicker? Change the radius used to calculate a strand’s coverage. Show the ladder growing as someone pulls the fabric? That requires a changing state the current study does not have.

Aydoğan frames the collection as building blocks for agents. The useful part of that idea is quite concrete: a collaborator can edit one rule, hold the composition steady and inspect exactly what changed. It is not a demonstration that an agent can already direct the whole animation. A good first exercise is to follow the [standalone rendering instructions](https://github.com/gokayfem/glsl-studies/blob/eedc89ba80088e3037cd4b8c739bc658a9e850db/README.md#running-a-study), reproduce one frame and change one condition.

*Shader by Gökay Aydoğan. The adapted hash function is credited in the [third-party notices](https://github.com/gokayfem/glsl-studies/blob/eedc89ba80088e3037cd4b8c739bc658a9e850db/THIRD_PARTY_NOTICES.md). See the [project license](https://github.com/gokayfem/glsl-studies/blob/eedc89ba80088e3037cd4b8c739bc658a9e850db/LICENSE).*
