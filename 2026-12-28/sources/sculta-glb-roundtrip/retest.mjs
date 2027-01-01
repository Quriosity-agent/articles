// Run in an empty directory, with Node 22:
// npm install --ignore-scripts --no-save old@npm:sculta-3d@0.5.1 new@npm:sculta-3d@0.6.0
// node retest.mjs
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { readFileSync, writeFileSync } from "node:fs";

const gear = 'x = gear(22, module=0.64, h=0.14) | bevel("all", 0.24) | bevel("all", 0.22) | bevel("top_rim", 0.29)';
const plate = `units("mm")
plate = box(80, 40, 4)
  | cut(cyl(10, 8))
  | cut(cyl(3, 8), at=[(-30,-12,0), (-30,12,0), (30,-12,0), (30,12,0)])`;
const versions = { old: "0.5.1", new: "0.6.0" };

// These fixtures have one untransformed, indexed triangle primitive. Reject other layouts.
function readMesh(path) {
  const b = readFileSync(path);
  assert.equal(b.toString("ascii", 0, 4), "glTF");
  assert.equal(b.readUInt32LE(4), 2);
  const end = 20 + b.readUInt32LE(12);
  const doc = JSON.parse(b.subarray(20, end));
  assert.deepEqual(doc.nodes.map(n => Object.keys(n).sort()), [["mesh", "name"]]);
  assert.equal(doc.meshes.length, 1);
  const [p] = doc.meshes[0].primitives;
  assert.equal(doc.meshes[0].primitives.length, 1);
  assert.equal(p.mode ?? 4, 4);
  function accessor(i, type, kind, stride) {
    const a = doc.accessors[i], v = doc.bufferViews[a.bufferView];
    assert.equal(a.type, type);
    assert.equal(a.componentType, kind);
    assert.equal(v.byteStride ?? stride, stride);
    assert.ok(!a.sparse && !v.buffer);
    const start = end + 8 + (v.byteOffset ?? 0) + (a.byteOffset ?? 0);
    return Array.from({length: a.count}, (_, j) => start + j * stride);
  }
  const positions = accessor(p.attributes.POSITION, "VEC3", 5126, 12)
    .map(i => [0, 4, 8].map(off => b.readFloatLE(i + off)));
  const indices = accessor(p.indices, "SCALAR", 5123, 2).map(i => b.readUInt16LE(i));
  assert.equal(indices.length % 3, 0);
  assert.ok(indices.every(i => i < positions.length));
  return { positions, indices };
}

// Match by position across shading seams. With grid=true, instead simulate the
// importer's rounded position keys for this gear (bounds diagonal > 1 metre).
function countEdges({positions, indices}, grid = false) {
  const ids = new Map(), edges = new Map(), points = [];
  const round = x => Math.sign(x) * Math.round(Math.abs(x) * 1e5);
  const idsByIndex = positions.map(point => {
    const key = (grid ? point.map(round) : point).join(",");
    if (!ids.has(key)) {
      ids.set(key, points.length);
      points.push(point);
    }
    return ids.get(key);
  });
  let collapsed = 0;
  for (let k = 0; k < indices.length; k += 3) {
    const t = indices.slice(k, k + 3).map(i => idsByIndex[i]);
    if (new Set(t).size < 3) { collapsed++; continue; }
    for (let j = 0; j < 3; j++) {
      const a = t[j], b = t[(j+1)%3];
      const key = a < b ? a + ":" + b : b + ":" + a;
      edges.set(key, (edges.get(key) ?? 0) + 1);
    }
  }
  const counts = [...edges.values()];
  return {
    positions: ids.size, triangles: indices.length / 3 - collapsed, collapsed,
    boundary: counts.filter(n => n === 1).length,
    overused: counts.filter(n => n > 2).length
  };
}

function fields(x) {
  const { verts, tris, genus, boundary_edges, non_manifold_edges,
          degenerate_faces, consistent_winding, watertight } = x;
  return { verts, tris, genus, boundary_edges, non_manifold_edges,
           degenerate_faces, consistent_winding, watertight };
}

function test(alias, name, input) {
  const file = alias + "-" + name;
  const cli = "node_modules/" + alias + "/bin/sculta.mjs";
  const run = (args, script) => JSON.parse(execFileSync(process.execPath,
    [cli, ...args], { input: script, encoding: "utf8" }));
  const opts = ["eval", "--strict", "--json", "--out", file + ".glb"];
  if (name === "gear3") opts.push("--out", file + ".stl", "--render", file + ".png", "--size", "960");
  const evaluation = run(opts, input);
  const item = { ok: evaluation.ok, warnings: evaluation.warnings,
    model: fields(Object.values(evaluation.parts)[0]) };
  if (!name.startsWith("gear")) return item;
  const mesh = readMesh(file + ".glb");
  item.exact = countEdges(mesh);
  item.grid = countEdges(mesh, true);
  const inspect = ext => {
    const report = run(["inspect", file + ext, "--json"]);
    return { ok: report.ok, ...fields(report.invariants) };
  };
  item.glb = inspect(".glb");
  if (name === "gear3") item.stl = inspect(".stl");
  return item;
}

const output = { node: process.version, platform: process.platform, arch: process.arch, versions, runs: {} };
for (const [alias, version] of Object.entries(versions)) {
  const pkg = JSON.parse(readFileSync("node_modules/" + alias + "/package.json", "utf8"));
  assert.equal(pkg.version, version);
  const runs = output.runs[version] = {};
  for (let i = 0; i <= 3; i++) {
    const input = gear.split(" | ").slice(0, i + 1).join(" | ");
    runs["gear" + i] = test(alias, "gear" + i, input);
  }
  runs.plate = test(alias, "plate", plate);
  runs.notches = test(alias, "notches", plate.replaceAll("30,", "38,"));
}
writeFileSync("results.json", JSON.stringify(output, null, 2) + "\n");
console.log("Wrote results.json and local previews and meshes.");
