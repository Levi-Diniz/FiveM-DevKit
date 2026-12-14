"""Render check views of the scene. Cheapest way to verify geometry without opening the UI.

blender -b file.blend --python vista.py -- <out_prefix> <views> [--tex image.png --object LP --hide-collection Name]
views: comma list of side,back,front,q,q2. A GTA ped faces -Y: "front" looks from -Y, "back" from +Y.
"""
import argparse
import sys

import bpy
from mathutils import Vector

VIEWS = {"side": (1, 0, 0), "back": (0, 1, 0), "front": (0, -1, 0), "q": (1, 0.8, 0.3), "q2": (-1, -0.9, 0.3)}

parser = argparse.ArgumentParser()
parser.add_argument("out")
parser.add_argument("views")
parser.add_argument("--tex")
parser.add_argument("--object")
parser.add_argument("--hide-collection")
parser.add_argument("--target", type=float, nargs=3, default=(0, 0, 0.3))
parser.add_argument("--scale", type=float, default=1.1)
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])

scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = "STUDIO"
scene.display.shading.color_type = "MATERIAL"
scene.render.resolution_x, scene.render.resolution_y = 700, 900
if args.hide_collection:
    for o in bpy.data.collections[args.hide_collection].objects:
        o.hide_render = True
if args.tex:
    target = bpy.data.objects[args.object]
    mat = bpy.data.materials.new("check")
    mat.use_nodes = True
    node = mat.node_tree.nodes.new("ShaderNodeTexImage")
    node.image = bpy.data.images.load(args.tex)
    mat.node_tree.nodes.active = node
    target.data.materials.clear()
    target.data.materials.append(mat)
    scene.display.shading.color_type = "TEXTURE"

camera = bpy.data.objects.new("CheckCam", bpy.data.cameras.new("CheckCam"))
scene.collection.objects.link(camera)
scene.camera = camera
camera.data.type = "ORTHO"
camera.data.ortho_scale = args.scale
for view in args.views.split(","):
    direction = Vector(VIEWS[view]).normalized()
    camera.location = Vector(args.target) + direction * 3
    camera.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = f"{args.out}_{view}.png"
    bpy.ops.render.render(write_still=True)
