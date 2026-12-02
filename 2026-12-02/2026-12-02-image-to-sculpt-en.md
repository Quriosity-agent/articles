# From One Photo to a Sculpt: What If the 30° View Is Really 72°?

[中文](2026-12-02-image-to-sculpt.md) · December 2, 2026 · [Original post](https://x.com/gokayfem/status/2127917340348043542) · [Project source](https://github.com/gokayfem/image-to-sculpt/tree/454381c13f2506b12d392e9286a8d32fc9549566)

Hand a sculptor a front photograph of a glazed figurine. They can give it a convincing back, but the photograph won't tell them whether the potter cut a groove there. That distinction got a little lost in the joke that brought attention to Image 2 Sculpt. Its author, gokayfem, said on X that people were making things with his repo and crediting “Opus 5.6 Next.” He didn't identify a particular work, and the post wasn't a model announcement. What he linked was more interesting: a way to ask which parts of a sculpt you can check against a photograph, and which parts merely look plausible.

![The project's three development inputs: a character render, a photograph of a glazed figurine and a bronze bust render](imgs/image-to-sculpt/inputs.jpg)

*The author's input gallery. The middle image is a photograph; the others are renders. These are not before-and-after results.*

## How a bad side view can cost a figure its hand

Image 2 Sculpt gives a coding agent scripts and a sequence of decisions. It isolates the subject in the original image, estimates depth and the direction each visible surface faces, then uses other views to constrain the volume. Think of carving with silhouettes: from any one camera, clay that covers what should be empty background has to go. But suppose the generator raised the figure's hand while drawing a side view. Carving to that silhouette could remove the clay where the hand actually belongs.

The toolkit first searches for a camera that aligns the projected shape with the image's outline and surface directions. An angle in a prompt is a starting guess, not a camera measurement. The tool screens views that disagree and holds one view out: its camera is fixed before fitting and its image cannot move the surface. Checking that angle afterwards can expose a sculpt that looks good only from its fitting views. If the held-out view was itself generated, though, a match still tells you nothing certain about a groove on the real figurine.

## Two checks we ran locally

The project's [registration tests](https://github.com/gokayfem/image-to-sculpt/blob/454381c13f2506b12d392e9286a8d32fc9549566/tests/test_register.py) use synthetic objects and cameras, so the answers are known. In the first, the camera was actually at **72° azimuth and 9° elevation**, but the routine was told to start at **30° azimuth**. Our run recovered **72.0° and 8.8°**. The second test kept the viewing angle but raised a figure's arms. With the original pose, silhouette overlap scored **0.98**; with arms raised, it fell to **0.68**. The score is the area shared by the two silhouettes divided by their combined area. A perfect match scores 1.

The first result shows the routine correcting a mislabeled angle. The second shows a measurable warning sign, not that the program will automatically reject every bad image. We ran those two offline tests, not paid view generation or a complete Blender reconstruction of a physical object.

## What to ask for besides the turntable

For a first sculpt of a concept character, an artist is free to choose what goes on the back. I'd ask for the per-view comparison sheets alongside the 360° turntable. Seen from the original camera, does the bridge of the nose still stand proud? Is there daylight between the arm and the torso? The recorded Blender steps let an artist trace a lost detail back to the cut or fitting pass that removed it.

For a replica of an existing object, I'd ask for something cheaper: turn the figurine around, take a real photograph, and keep it out of the build. Once the sculpt is ready, look for the groove. That extra photograph answers a question ten generated views cannot: does the result resemble the object, or just a consistent guess about it?
