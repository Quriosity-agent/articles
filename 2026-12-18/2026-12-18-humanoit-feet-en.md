# Humanoit 1.1: What Gives Away an Animated Foot When the Heel Lands?

[中文](2026-12-18-humanoit-feet.md) · December 18, 2026 · [Avetis Zakharyan’s release post](https://x.com/azakhary/status/2133998121222836352) · [Source code](https://github.com/azakhary/humanoit)

Open [Humanoit’s 17-second motion loop](https://tabsnack.io/play/6fc263bc7dede1dd) and leave the skin on. Drag the camera around to the side. Watch the few frames when the heel has met the floor but the body is still settling. If the heel stops and its outline never changes, it looks like a piece of hard plastic hitting the ground. The ankle angle can be exactly right and the weight can still feel wrong.

Now switch off **Skin** in the lower right. Bones, tendons and cushioning pads follow the same performance. It’s tempting to imagine that the program calculated how hard each muscle pulled, moved the bones and let the skin settle over them. The surprise in the 1.1 source is that **part of the anatomy view works from the outside in**.

## Three problems in a single footfall

![A pad above the floor, its compression and lateral spread on contact, and the rigid and soft structures fitted to the result](imgs/humanoit-feet/contact.svg)

*Original schematic based on the public code. The arrows show processing order and deformation, not measured forces.*

**Find the parts carrying weight.** When the heel lifts, the ball of the foot may still be planted. A single switch marked “grounded” for the whole foot could squash a heel hanging in midair. The [contact code](https://github.com/azakhary/humanoit/blob/29ef3b4d429ff6211194d36fe369158e784d0e1c/src/extremities/foot-contact.js) takes separate load shares for the left and right feet and checks how far local vertices are from the floor. Orbiting the camera doesn’t move that floor.

**Give the displaced tissue somewhere to go.** The [plantar response model](https://github.com/azakhary/humanoit/blob/29ef3b4d429ff6211194d36fe369158e784d0e1c/src/dynamics/plantar.js) divides the sole into 11 regions: one heel, five metatarsal heads and five toe tips. The heads share a sheet of fat, so the model blends displacement across adjacent regions. Otherwise the ball of the foot would develop a ridge under each toe. Pads flatten and spread sideways under load. Recovery has its own speed. A useful distinction in the code: tissue can retain a trace of earlier compression, but the floor can’t keep pulling a raised heel down.

**Bring the anatomy along.** The [binding code](https://github.com/azakhary/humanoit/blob/29ef3b4d429ff6211194d36fe369158e784d0e1c/src/extremities/foot-anatomy.js) stores a set of surface vertex indices and weights for each internal sample. Once posing and contact are done, it uses those weights to locate the sample again. A rigid fit keeps bones from getting shorter when the sole compresses. Soft structures can deform. Changes in the lengths of muscle and tendon paths provide visual cues for contraction and tension. They don’t tell us how many newtons a muscle exerted.

That distinction matters when the foot shape changes. The system can refit an adapted [BodyParts3D atlas](https://github.com/azakhary/humanoit/blob/29ef3b4d429ff6211194d36fe369158e784d0e1c/public/licenses/index.html#L28-L32) and separately modeled pressure pads to the new shape. It hasn’t acquired a scan of the person whose foot it resembles.

## When a two-second close-up earns the extra work

Imagine a character rising onto tiptoe to put something back on a high shelf. During ordinary gameplay the foot might occupy a few dozen pixels. Cut to floor level and suddenly the viewer can see whether the big toe holds its ground, whether the forefoot widens and whether the heel pad rebounds on the way up.

In the release post, Zakharyan suggests **baking only the part that gets the close-up**. Baking means calculating changes in advance and storing the result for playback. It suits a performance with fixed timing. There’s a storage cost, and a change of shoes, a sloping floor or a player shifting stance can invalidate the contact. Orbiting the camera in a browser demonstrates new views of one performance. It doesn’t demonstrate live adaptation to arbitrary terrain.

Before budgeting for a bake, I’d lock the lighting, camera and motion and vary only the pad response. Show both versions at final playback size and ask which one makes it feel as though the ground has taken the character’s weight. A consistent answer would justify spending time on that shot. The demo offers no comparative frame timings for a complete game.

## What ran locally

Using [revision 29ef3b4](https://github.com/azakhary/humanoit/blob/29ef3b4d429ff6211194d36fe369158e784d0e1c/README.md), I ran `npm ci` and `npm run dev`, then started `npm run companion` in a second terminal. Chrome at `http://localhost:5848/editor` detected the running Companion. First-time users still need to check the origin, approve the connection and follow the [package setup instructions](https://github.com/azakhary/humanoit/blob/29ef3b4d429ff6211194d36fe369158e784d0e1c/docs/packages.md). I didn’t recreate the character from private source assets.

I ran the author’s separate interactive player locally, orbited with the mouse, double-clicked to reset the view and switched to the anatomy layer with **Skin**. The public suite reported 264 passes and 10 skips. Twelve additional anatomy and motion-track tests passed, including checks for constant bone length during soft deformation and an unloaded heel during a lift. Two other foot test files couldn’t run without the private asset directory.

The [license notes](https://github.com/azakhary/humanoit/blob/29ef3b4d429ff6211194d36fe369158e784d0e1c/LICENSES.md) make an important distinction. MIT covers the original code and documentation. The [Footsie 2 notice](https://github.com/azakhary/humanoit/blob/29ef3b4d429ff6211194d36fe369158e784d0e1c/public/licenses/index.html#L25) lists separate restrictions on distributing the photographs, fit, performance and previews. **Viewing a demo, modifying the editor and shipping the original character in a game are three different permissions.**
