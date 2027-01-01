"""Reproduce the Wardrobe article renders with Blender 5.1.2.

From a directory containing downloads from https://wardrobe-physika.floralbox256.chatgpt.site/:
  blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P show.py -- samples

samples: neutral.glb (Vesper at rest), two_moons.glb and acetate.glb
maps:    two_moons.glb
poses:   neutral.glb and wind.glb (Vesper exported while Wind is active)
Each mode writes its own PNG in the current directory. Motion poses depend on timing.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

test = sys.argv[-1]
if not bpy.app.background or test not in {"samples", "maps", "poses"}:
    raise SystemExit(__doc__)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 10
scene.cycles.use_denoising = True
scene.render.resolution_x = 1500
scene.render.resolution_y = 710
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.world = bpy.data.worlds.new("Studio")
scene.world.color = (0.34, 0.35, 0.37)

models = [
    ("neutral", -1.22, -17, 1.62),
    ("two_moons", 0.0, 4, 1.47),
    ("acetate", 1.18, 0, 0.80),
]
if test == "maps":
    models = [("two_moons", x, -3, 1.59) for x in (-0.61, 0.61)]
    scene.render.resolution_x = 1240
    scene.render.resolution_y = 900
if test == "poses":
    models = [("neutral", -0.60, -16, 1.65), ("wind", 0.60, -16, 1.65)]
    scene.render.resolution_x = 1240
    scene.render.resolution_y = 900
for file, x, yaw, height in models:
    path = Path(file + ".glb").resolve()
    bpy.ops.import_scene.gltf(filepath=str(path))
    obj = bpy.context.object
    mesh = obj.data
    print(file, len(mesh.polygons), "triangles,", len(mesh.uv_layers), "UV layers,",
          len(mesh.materials), "materials,", len(obj.modifiers), "modifiers")
    if test == "maps" and x > 0:
        removed = 0
        for mat in mesh.materials:
            for node in list(mat.node_tree.nodes):
                if node.type == "TEX_IMAGE":
                    mat.node_tree.nodes.remove(node)
                    removed += 1
        print("Removed", removed, "image texture nodes on second skirt")
    obj.scale *= height / (1.4231 if test == "poses" else obj.dimensions.z)
    obj.rotation_euler.z += math.radians(yaw)
    bpy.context.view_layer.update()
    corners = [obj.matrix_world @ Vector(p) for p in obj.bound_box]
    if test == "poses":
        obj.location = (x, 0, 0.135)
    else:
        obj.location += Vector((x, 0, 0.96)) - sum(corners, Vector()) / 8

def aim(obj, point=(0, 0, 0.96)):
    obj.rotation_euler = (Vector(point) - obj.location).to_track_quat("-Z", "Y").to_euler()

bpy.ops.object.camera_add(location=(0, -8.2, 1.72))
cam = scene.camera = bpy.context.object
aim(cam)
cam.data.type = "ORTHO"
cam.data.ortho_scale = 2.65 if test in ("maps", "poses") else 3.98
for pos, energy, size in [((-3, -4, 4.6), 480, 3.8), ((3, -2, 2), 180, 3), ((1, 1, 4), 420, 2)]:
    bpy.ops.object.light_add(type="AREA", location=pos)
    lamp = bpy.context.object
    lamp.data.energy = energy
    lamp.data.shape = "DISK"
    lamp.data.size = size
    aim(lamp)

bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 1.45, 1), rotation=(math.pi / 2, 0, 0))
backdrop = bpy.data.materials.new("Backdrop")
backdrop.diffuse_color = (0.20, 0.225, 0.255, 1)
bpy.context.object.data.materials.append(backdrop)
scene.render.filepath = str(Path(test + ".png").resolve())
bpy.ops.render.render(write_still=True)
