---
source: https://github.com/wrong-nebula/sculta
release: https://github.com/wrong-nebula/sculta/releases/tag/v0.6.0
revision: b7079ac750f59270f8466f65af9dbf2e28db71de
date: 2026-12-28
tested: 2027-01-01
---

# Sculta 0.6.0 Fixed 1,024 Boundary Edges. Why Does the Gear Still Fail on Import?

[中文](2026-12-28-sculta-glb-roundtrip.md) · [Repository](https://github.com/wrong-nebula/sculta) · [December 28, 2026 release notes](https://github.com/wrong-nebula/sculta/releases/tag/v0.6.0) · Tested January 1, 2027

I asked Sculta the same question twice about the same gear. Is this a closed solid?

Right after modeling it, Sculta said yes. When I handed it the GLB it had just written, it said no. Both commands exited successfully. Both JSON reports began with `ok: true`.

Missing triangles on a gear were one of the bugs this release was supposed to fix. So I bypassed Sculta’s importer and counted the triangles in the file. **The export fix works. To explain the second answer, you have to look at what happens when the program reads the file back.**

![Overhead projections of the measured gear. The old GLB has 1,024 boundary edges, the new one has none, and simulating the import grid exposes eight edges shared by more than two triangles.](imgs/sculta-glb-roundtrip/boundaries.png)

*Left and center: counts from the positions stored in each GLB. Red marks edges used by only one triangle. Right: the new file after simulating the importer’s position grid. Purple marks edges used by more than two triangles. Top and bottom overlap in this projection, so eight edges appear in four places. Lines are thickened for visibility.*

## Same script, 464 triangles missing from the old file

Sculta is a Rust geometry engine. An AI agent can send it a short modeling script through the command line or MCP and get a model, a preview and a geometry report. When you’re generating props by the hundreds, the question is whether a successful report means the file is ready to hand off.

I took this 22-tooth gear from a [regression test in the repository](https://github.com/wrong-nebula/sculta/blob/b7079ac750f59270f8466f65af9dbf2e28db71de/crates/sculta-lang/tests/bevel_open_surface.rs#L20-L32) and ran it through the npm builds of 0.5.1 and 0.6.0. Each bevel cuts a sloping strip into an edge. The last pass selects just the top rim.

```text
x = gear(22, module=0.64, h=0.14)
  | bevel("all", 0.24)
  | bevel("all", 0.22)
  | bevel("top_rim", 0.29)
```

![Four views of the gear rendered directly from the model by Sculta 0.6.0.](imgs/sculta-glb-roundtrip/gear.png)

*This preview comes from the model in memory, before the GLB round trip. The bevels are deliberately crowded. Both versions warned that they had to clamp the widths. The fixture uses the default unit of meters. Treat it as a geometry stress test, not a drawing for a machinist.*

| Where I checked | 0.5.1 | 0.6.0 |
|---|---:|---:|
| Triangles reported by `eval --strict` | 10,644 | 10,644 |
| Boundary edges after modeling | 0 | 0 |
| Triangles counted independently in the GLB index buffer | 10,180 | 10,644 |
| Boundary edges after matching identical stored positions | 1,024 | 0 |
| Edges used by more than two triangles in that count | 0 | 0 |

On the surface of a closed triangular mesh, an ordinary edge joins two triangles. You can walk across it from one to the other. If only one triangle uses that edge, the path ends there. **The 1,024 figure counts edges, not 1,024 visible holes in the gear.**

The [patch](https://github.com/wrong-nebula/sculta/commit/9b5d74bd2cd839ced77494bea521174779d08661) explains what happened to those 464 missing triangles. Before writing a file, the exporter combines vertices that can share an entry. For this gear the old version assigned positions to a one-micrometer grid. Two corners of a very narrow bevel could land in the same cell. If their other attributes also matched, the exporter treated them as a single vertex. A triangle with only two distinct corners no longer made it into the index buffer.

The new exporter [compares positions at the actual 32-bit floating-point precision of the file](https://github.com/wrong-nebula/sculta/blob/b7079ac750f59270f8466f65af9dbf2e28db71de/crates/sculta-core/src/export.rs#L781-L794). If the stored positions are still distinct, that extra rounding step can no longer merge them.

## The file is intact. What happened on import?

Here’s what `inspect --json` returned for the new GLB:

```text
ok: true
watertight: false
boundary_edges: 0
non_manifold_edges: 8
consistent_winding: false
```

The first line says the inspection ran successfully. Zero boundary edges means no edge has just one incident triangle. But eight edges have more than two, like several pages glued to one spine. That also fails the test for a surface enclosing a solid.

The two operations use different rulers. The exporter dropped its position grid. The GLB [importer still selects a grid based on the model’s dimensions](https://github.com/wrong-nebula/sculta/blob/b7079ac750f59270f8466f65af9dbf2e28db71de/crates/sculta-core/src/import.rs#L305-L337). This gear’s bounding box has a diagonal longer than one meter, so the importer uses 100,000 cells per meter. **Each cell spans 10 micrometers.** Two points closer than that need not merge: their rounded coordinates must agree on all three axes.

I wrote a separate reader for the position and index buffers. The first pass matched only identical positions, so a shading seam with different normals wouldn’t be mistaken for a crack. The second pass reproduced the importer’s [position grouping](https://github.com/wrong-nebula/sculta/blob/b7079ac750f59270f8466f65af9dbf2e28db71de/crates/sculta-core/src/import.rs#L2399-L2405) and [skipped triangles left with fewer than three distinct vertices](https://github.com/wrong-nebula/sculta/blob/b7079ac750f59270f8466f65af9dbf2e28db71de/crates/sculta-core/src/import.rs#L2924-L2946).

| Three bevels, 0.6.0 | Distinct positions | Triangles | Boundary edges | Edges used by more than two triangles |
|---|---:|---:|---:|---:|
| Direct GLB count | 5,324 | 10,644 | 0 | 0 |
| Independent simulation of import | 3,692 | 7,388 | 0 | 8 |
| Sculta’s own import | 3,692 | 7,388 | 0 | 8 |

Those **3,256 triangles** are still on disk. They disappear when Sculta reconstructs a mesh in memory. I didn’t import the files into Blender or a game engine. Their importers may make different choices.

## The second bevel is easier to miss

To find the first point of divergence, I added the bevels back one at a time. Each run built the gear from scratch, wrote a GLB and read it back with the same version. Here are the 0.6.0 results.

| Bevel passes | Triangles in GLB | Triangles on import | Watertight after import? |
|---:|---:|---:|---|
| 0 | 1,052 | 1,052 | Yes |
| 1 | 3,076 | 3,076 | Yes |
| 2 | 9,676 | 6,332 | **Yes** |
| 3 | 10,644 | 7,388 | No |

On the second bevel, the imported mesh lost **3,344 triangles** and still passed the watertightness check. That’s the row I’d show anyone building an AI modeling workflow. You can smooth away detail and still have a closed solid. A change in triangle count alone doesn’t prove a shot is ruined either. Programs can triangulate a surface differently, and some details project to less than a pixel. What matters is whether the intended slope and silhouette survived.

I also tried STL as a control. The 0.6.0 round trip preserved 10,644 triangles and reported a watertight mesh, but the checker flagged **588 degenerate faces**. Matching the original count hardly settles the quality of a stress test this thin.

## Three checks before a prop goes on set

I reran [the mounting plate from our first test](../2026-12-17/2026-12-17-sculta-en.md) too. Moving the four small holes from ±30 mm to ±38 mm along the horizontal axis turns them into notches. Strict mode still accepts both plates. Their genera are 5 and 1, respectively. The second plate is a perfectly valid solid that happens to be drilled in the wrong places.

For a batch of cockpit switches, knobs and instrument panels, I’d put checks in three places:

1. **Check the brief when building.** Measure hole centers and edge clearances on the plate. On the gear, look at the actual bevel widths. Send any clamping warnings back to the agent before it signs off.
2. **Check the handoff file.** Count boundary edges and edges shared by more than two faces in the deliverable. Keep the original measurements for comparison. A preview rendered from the script can’t do this job.
3. **Check the shot in the destination application.** Load the model there and sweep a light across the teeth from the side. A break in the silhouette or a missing glint on a narrow bevel will tell you whether the prop can hold up in close-up.

Two more changes matter when upgrading. [Sculta adopted the MIT license with 0.6.0](https://github.com/wrong-nebula/sculta/blob/v0.6.0/LICENSE); earlier releases retain their original licenses. [Automatic UV layouts changed as well](https://github.com/wrong-nebula/sculta/releases/tag/v0.6.0). Recheck and rebake textures made for the previous automatic UVs. Even if every triangle survives, a painted scratch can end up on the other side of the knob.

## Reproduce the measurements

[Retest script](sources/sculta-glb-roundtrip/retest.mjs) · [Measurements and warnings from all 12 runs](sources/sculta-glb-roundtrip/results.json)

Test environment: Apple Silicon Mac, Node.js 22.22.3 and the npm WASM CLI. Run the script in an otherwise empty directory:

```sh
npm install --ignore-scripts --no-save old@npm:sculta-3d@0.5.1 new@npm:sculta-3d@0.6.0
node retest.mjs
```

Each version ran four bevel counts and two plates. Across all eight gear runs, the independent import simulation matched Sculta on position count, triangle count, boundary edges and edges shared by more than two triangles. The reader only supports the single-mesh GLB layout used here. It doesn’t check self-intersections, manufacturing tolerances or the behavior of other applications.
