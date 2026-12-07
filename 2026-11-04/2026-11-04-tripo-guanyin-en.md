# Who Finished Guanyin’s Fingers? From a Tripo Mesh to a Snowy Temple in UE5

[中文](2026-11-04-tripo-guanyin.md) · [Tripo’s cookbook](https://developers.tripo3d.ai/zh/cookbook/heritage-digital-restoration) was published November 4, 2026; sources checked December 7.

Look at the hand before the face. Tripo’s team reports that H3.1 produced a two-million-face base mesh in about a minute. The same team puts the damaged fingers on the list of details an artist had to sculpt in ZBrush. There is no contradiction: a mesh can have plenty of room for a knuckle without containing any evidence of how the missing finger once bent.

| Project reference photograph | H3.1 base mesh |
| --- | --- |
| ![Reference photograph of the wooden Guanyin](imgs/tripo-guanyin/guanyin-reference.webp) | ![Untextured generated mesh](imgs/tripo-guanyin/tripo-base-mesh.webp) |

*Images from [the Tripo cookbook](https://developers.tripo3d.ai/zh/cookbook/heritage-digital-restoration). The mesh on the right is a generated intermediate, not a scan.*

## Get the knee right before painting the wood

One knee rises and the torso settles off-center. Put the knee lower in the side view than in the front and a generator can still produce a continuous leg. What it loses is the relationship between knee, elbow and shoulder that makes the pose convincing. The team used Banana AI to infer front, three-quarter and side views from selected references, then inspected the silhouette with neutral Matcap shading. A misplaced shoulder is cheaper to fix before the wood grain goes on.

Three views inferred from photographs aren't three independent observations. They can agree because they share the same guess. For a production handoff, I'd keep the source photos separate from the generated views and mark which fingers, hair ornaments and strands of jewelry have close-up support. The sculptor's decisions remain useful even when they're identified as decisions.

## Where the two million faces went

After the ZBrush detail pass, the team used Tripo to retopologize the model to about **150,000 triangles** and generate **4K textures**. Substance Painter transferred fine surface relief from the dense sculpt to the lighter mesh. A normal map can make a shallow incision catch the light as the camera moves. It can't restore a missing fingertip in silhouette. That work belongs in the geometry.

The project's commemorative stele makes the division of labor particularly clear. The team generated a blank stone body, projected a prepared image of the inscription onto it in ZBrush, then baked the relief. The designer retained control of every character instead of asking a model to invent both the stone and the writing. The inscription commemorates the digital project; it isn't an ancient text found with the statue.

![The project's snowy temple scene rendered in Unreal Engine 5](imgs/tripo-guanyin/scene-temple-light.webp)

*The UE5 setting is an exhibition design. Its snow, architecture and evening light are not evidence of where the original stood.*

## Which coat of paint would you restore?

The [Nelson-Atkins Museum of Art's sculpture](https://art.nelson-atkins.org/objects/597/guanyin-of-the-southern-sea) is object **34-10**. Studying the object itself, John Twilley and Kathleen M. Garland found [evidence of an original color scheme and at least three subsequent redecorations](https://doi.org/10.1557/opl.2011.748). Two patches of color next to each other in a current photograph need not belong to the same historical moment. Making a texture resemble worn wood is a different assignment from establishing what a particular area looked like in the twelfth century.

For an interactive exhibit, I'd keep two views. In one, visitors could compare the mesh with the photographs under neutral light and see where the sculptor supplied missing form. In the other, they could walk into the snowy courtyard. One invites inspection; the other gives people a reason to linger. The production timings above are the team's, not an independent rerun or a measure of the hours spent sculpting, texturing and staging the scene.
