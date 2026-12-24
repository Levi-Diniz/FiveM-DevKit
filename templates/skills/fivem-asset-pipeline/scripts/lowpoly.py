"""Join a high-poly collection into one decimated, UV-unwrapped game mesh named LP.

blender -b high.blend --python lowpoly.py -- <out.blend> [--collection Name] [--tris 5000] [--tex-size 512] [--skip Prefix ...]
--tris      High LOD budget: measure the vanilla part of the same component (references/optimization.md); 5000 is only a default
--collection includes its child collections
--tex-size  final diffuse size, sets the UV padding so mips do not bleed
--skip      name prefixes of hidden or tiny parts that stay out of the game mesh (bake keeps their detail)
"""
import argparse
import os
import sys

import bmesh
import bpy

parser = argparse.ArgumentParser()
parser.add_argument("out")
parser.add_argument("--collection", default="Mochila")
parser.add_argument("--tris", type=int, default=5000)
parser.add_argument("--tex-size", type=int, default=512)
parser.add_argument("--skip", nargs="*", default=[], help="name prefixes of tiny parts left to the normal map")
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])

parts = []
for o in bpy.data.collections[args.collection].all_objects:
    if o.type != "MESH" or o.name.startswith(tuple(args.skip) or ("\0",)):
        continue
    copy = o.copy()
    copy.data = o.data.copy()
    bpy.context.scene.collection.objects.link(copy)
    parts.append(copy)
bpy.ops.object.select_all(action="DESELECT")
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
lp = bpy.context.active_object
lp.name = "LP"
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bm = bmesh.new()
bm.from_mesh(lp.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.0004)
bm.to_mesh(lp.data)
bm.free()
before = sum(len(p.vertices) - 2 for p in lp.data.polygons)
dec = lp.modifiers.new("dec", "DECIMATE")
dec.ratio = min(1.0, args.tris / before)
dec.use_collapse_triangulate = True
bpy.ops.object.modifier_apply(modifier="dec")
after = sum(len(p.vertices) - 2 for p in lp.data.polygons)
print("TRIS", before, "->", after)
while lp.material_slots:
    lp.active_material_index = 0
    bpy.ops.object.material_slot_remove()
for uv in list(lp.data.uv_layers):
    lp.data.uv_layers.remove(uv)
lp.data.uv_layers.new(name="UVMap 0")
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=1.4, island_margin=0.002, area_weight=0.0, scale_to_bounds=True)
bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=4 / args.tex_size)
bpy.ops.object.mode_set(mode="OBJECT")
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args.out))
