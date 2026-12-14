"""Bake the high-poly collection onto LP: normal.png, ao.png and diff_<n>.png per color variant.

blender -b lowpoly.blend --python bake.py -- <out_dir> n1 ao d1 [d2 d3] [--variant 2=militar.blend] [--hide 2=Prefix,Prefix]
Jobs: n<variant> = normal, d<variant> = diffuse, ao = ambient occlusion (textures.py blends it into the diffuse).
A variant blend only donates materials with the same names. Only LP and the collection are rendered,
so the ped body does not darken the back of the item. Bake large; textures.py downsizes.
"""
import argparse
import os
import sys

import bpy

parser = argparse.ArgumentParser()
parser.add_argument("out")
parser.add_argument("jobs", nargs="+")
parser.add_argument("--collection", default="Mochila")
parser.add_argument("--size", type=int, default=2048)
parser.add_argument("--variant", action="append", default=[])
parser.add_argument("--hide", action="append", default=[])
parser.add_argument("--ao-distance", type=float, default=0.05, help="meters")
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])

out = os.path.join(os.path.abspath(args.out), "")
variants = dict(v.split("=", 1) for v in args.variant)
hidden = {k: tuple(v.split(",")) for k, v in (h.split("=", 1) for h in args.hide)}
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 8
bake = scene.render.bake
bake.use_selected_to_active = True
bake.cage_extrusion = 0.012
bake.max_ray_distance = 0.04
bake.margin = max(16, args.size // 64)  # still 8 px after downsizing to 512
lp = bpy.data.objects["LP"]
high = [o for o in bpy.data.collections[args.collection].objects if o.type == "MESH"]
for o in scene.objects:
    o.hide_render = o is not lp and o not in high
if scene.world is None:
    scene.world = bpy.data.worlds.new("bake")
scene.world.light_settings.distance = args.ao_distance


def target(name, non_color):
    image = bpy.data.images.new(name, args.size, args.size, alpha=False)
    image.colorspace_settings.name = "Non-Color" if non_color else "sRGB"
    mat = bpy.data.materials.new("bake_" + name)
    mat.use_nodes = True
    lp.data.materials.clear()
    lp.data.materials.append(mat)
    node = mat.node_tree.nodes.new("ShaderNodeTexImage")
    node.image = image
    mat.node_tree.nodes.active = node
    return image


def apply_variant(key):
    if key not in variants:
        return
    with bpy.data.libraries.load(os.path.abspath(variants[key])) as (source, loaded):
        loaded.materials = list(source.materials)
    replacement = {m.name.rsplit(".", 1)[0]: m for m in loaded.materials if m}
    for o in high:
        for slot in o.material_slots:
            if slot.material and slot.material.name in replacement:
                slot.material = replacement[slot.material.name]


for job in args.jobs:
    kind, key = ("ao", "") if job == "ao" else (job[0], job[1:])
    apply_variant(key)
    bpy.ops.object.select_all(action="DESELECT")
    for o in high:
        o.hide_render = False
        if not o.name.startswith(hidden.get(key) or ("\0",)):
            o.select_set(True)
    lp.select_set(True)
    bpy.context.view_layer.objects.active = lp
    # LP sits on top of the high poly: keep it out of the AO rays
    lp.visible_diffuse = lp.visible_shadow = kind != "ao"
    scene.cycles.samples = 64 if kind == "ao" else 8
    if kind == "ao":
        image = target("ao", True)
        bpy.ops.object.bake(type="AO")
    elif kind == "n":
        image = target("normal", True)
        bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT")
    else:
        image = target("diff_" + key, False)
        bake.use_pass_direct = bake.use_pass_indirect = False
        bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"})
    image.filepath_raw = out + image.name + ".png"
    image.file_format = "PNG"
    image.save()
    print("BAKED", image.name)
