"""Measure three editable materials from the MatDuet gallery. No generative calls.

Run in a fresh directory with Python 3.13 and bpy==5.2.0:
    python replay.py
Reads only checksum-pinned gallery .blend files (downloads if missing).
Writes PNG previews, floating-point rust masks and report.json to ./renders.
The originals are never saved over. Do not enable embedded scripts.
"""
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

import bpy
import numpy as np

ROOT = "https://matduet-agent.github.io/assets/video-gallery"
OUT = Path("renders").resolve()
CASES = {
    "rust": ("ab9bfab7767200b2", "abce5aef5fac78b4c50e7cd48de8280b7bd8ff4fdac18b2648d287b2a56264e3",
             "PARAM rust coverage", [0.42, None, 0.62, 0.62]),
    "leather": ("0e15cea2548d6302", "15613ef53ffb19b8aecf93278c82a0c0e05841ca05d399ee99495648342424aa",
                "PARAM leather base color", [None, (0.22, 0.014, 0.023, 1.0)]),
    "weave": ("d296d38f25e83c50", "2332d7b8d6565f30defd3c2f82250c61263239d82f614dc49950bd680e343897",
              "PARAM weave scale (threads per tile)", [None, 21.0]),
}


def source_file(name, slug, digest):
    path = Path(name + ".blend").resolve()
    if not path.exists():
        with urlopen(f"{ROOT}/{slug}/material.blend", timeout=45) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"{name}: gallery file has changed; inspect it before using")
        with path.open("xb") as handle:
            handle.write(data)
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"{path}: unexpected input")
    return path


def inspect(tree, label):
    output = next(n for n in tree.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output)
    connected = set()
    stack = [output]
    while stack:
        node = stack.pop()
        if node not in connected:
            connected.add(node)
            stack.extend(link.from_node for sock in node.inputs for link in sock.links)
    control, = [n for n in connected if n.label == label]
    stats = {
        "nodes": len(tree.nodes), "links": len(tree.links),
        "reachable": len(connected),
        "params": sum(n.label.startswith("PARAM ") for n in connected),
        "image_textures": sum(n.type == "TEX_IMAGE" for n in tree.nodes),
        "node_groups": sum(n.type == "GROUP" for n in tree.nodes),
        "images": len(bpy.data.images), "control": label,
    }
    return output, control.outputs[0], stats


def render(scene, filename, mask=False):
    image = scene.render.image_settings
    image.file_format = "OPEN_EXR" if mask else "PNG"
    image.color_depth = "32" if mask else "8"
    image.color_mode = "RGB"
    scene.render.filepath = str(OUT / filename)
    scene.cycles.samples = 8 if mask else 24
    scene.cycles.use_denoising = not mask
    bpy.ops.render.render(write_still=True)


def rust_mask(scene, tree, output, filename):
    # The mixing factor between the paint and oxide colours, before downstream effects.
    mix = tree.nodes["Mix (Legacy).006"]
    assert [i.links[0].from_node.name for i in mix.inputs[:3]] == [
        "Map Range.015", "Mix (Legacy).003", "Mix (Legacy).005"]
    factor = mix.inputs[0].links[0].from_socket
    emission = tree.nodes.new("ShaderNodeEmission")
    tree.links.new(factor, emission.inputs["Color"])
    tree.links.new(emission.outputs[0], output.inputs["Surface"])
    scene.cycles.max_bounces = 0
    render(scene, filename, mask=True)
    img = bpy.data.images.load(str(OUT / filename), check_existing=False)
    pixels = np.empty(len(img.pixels), dtype=np.float32)
    img.pixels.foreach_get(pixels)
    signal = pixels[::4]
    if not np.isfinite(signal).all() or signal.min() < -0.001 or signal.max() > 1.001:
        raise ValueError("Mask values outside [0, 1]")
    return {"mean": float(signal.mean()), "pixels_gt_half": int((signal > 0.5).sum()),
            "pixels": int(signal.size)}


def disable_beam_edge(tree):
    # At a fixed 0.62 threshold, remove only the two position-based floors.
    for gate, ramp in [("Math.022", "Map Range.002"), ("Math.023", "Map Range.003")]:
        node = tree.nodes[gate]
        wire, = node.inputs[1].links
        if node.operation != "MAXIMUM" or wire.from_node.name != ramp:
            raise ValueError("Unknown edge branch")
        tree.links.remove(wire)
        node.inputs[1].default_value = 0.0


def replay(name, path, label, edits):
    rows = []
    for index, value in enumerate(edits):
        bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
        scene = bpy.context.scene
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.seed = 17
        scene.cycles.use_animated_seed = False
        scene.cycles.use_adaptive_sampling = False
        scene.render.resolution_x = scene.render.resolution_y = 640
        scene.render.resolution_percentage = 100
        scene.render.use_compositing = scene.render.use_sequencer = False
        tree = scene.objects["videoneu_plane"].active_material.node_tree
        output, control, stats = inspect(tree, label)
        if value is not None:
            control.default_value = value
        item = {"file": f"{name}-{index}.png"}
        if name == "rust":
            item["beam_edge"] = index != 3
            if not item["beam_edge"]:
                disable_beam_edge(tree)
        actual = control.default_value
        item["value"] = list(actual) if control.type == "RGBA" else actual
        render(scene, item["file"])
        if name == "rust":
            item["mask"] = rust_mask(scene, tree, output, f"mask-{index}.exr")
        rows.append(item)
        print(name, item, flush=True)
    return {**stats, "trials": rows}


if __name__ == "__main__":
    OUT.mkdir(exist_ok=False)
    report = {"blender": bpy.app.version_string, "engine": "Cycles CPU", "width": 640,
              "height": 640, "seed": 17, "samples": 24, "mask_samples": 8,
              "mask_cutoff": 0.5, "counts": "Unmodified material graphs"}
    for key, (slug, digest, label, variations) in CASES.items():
        path = source_file(key, slug, digest)
        report[key] = {"url": f"{ROOT}/{slug}/material.blend", "sha256": digest,
                       **replay(key, path, label, variations)}
        (OUT / "report.json").write_text(json.dumps(report, indent=2) + "\n")
