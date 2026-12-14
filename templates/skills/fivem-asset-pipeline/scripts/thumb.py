"""Inventory icon: transparent 512x512 webp from a blend that already has a camera and lights.

blender -b model.blend --python thumb.py -- <out.webp> [--target x y z] [--distance 2.15]
"""
import argparse
import sys

import bpy
from mathutils import Vector

parser = argparse.ArgumentParser()
parser.add_argument("out")
parser.add_argument("--target", type=float, nargs=3, default=(0, 0.07, 0.36))
parser.add_argument("--direction", type=float, nargs=3, default=(-0.62, -1, 0.2))
parser.add_argument("--distance", type=float, default=2.15)
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])

scene = bpy.context.scene
scene.render.film_transparent = True
scene.render.resolution_x = scene.render.resolution_y = 512
scene.render.image_settings.file_format = "WEBP"
scene.render.image_settings.color_mode = "RGBA"
scene.render.image_settings.quality = 92
scene.cycles.samples = 48
direction = Vector(args.direction).normalized()
scene.camera.location = Vector(args.target) + direction * args.distance
scene.camera.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
scene.render.filepath = args.out
bpy.ops.render.render(write_still=True)
