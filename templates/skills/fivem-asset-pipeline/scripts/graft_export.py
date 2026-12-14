"""Turn LP into a skinned ped component by grafting it onto a vanilla drawable, then export binary GEN8.

blender -b fit.blend --python graft_export.py -- <out_dir> <tex_dir> --template hand_001_u --weights-from jbib_000_u
        --component hand [--rigid-behind 0.16] [--rigid-z 0.10 0.45]
--template      vanilla drawable dictionary object whose hierarchy is reused (same component)
--weights-from  drawable dictionary whose mesh donates skin weights
--rigid-behind  vertices with y >= value (behind the back) follow only Spine2/Spine3, blended by z
LODs: Med = 50% of High up to 2500 tris, Low = 20% up to 800. LOD distances stay as in the template:
vanilla ped drawables use 9998 on all four.
"""
import argparse
import os
import sys

import bpy
from bl_ext.user_default.sollumz.sollumz_properties import LODLevel
from bl_ext.user_default.sollumz.tools.drawablehelper import convert_obj_to_model
from bl_ext.user_default.sollumz.ydr.shader_materials import create_shader

parser = argparse.ArgumentParser()
parser.add_argument("out")
parser.add_argument("textures")
parser.add_argument("--template", required=True)
parser.add_argument("--weights-from", required=True)
parser.add_argument("--component", required=True)
parser.add_argument("--drawable", default="000")
parser.add_argument("--bones", nargs="+", default=["SKEL_Spine1", "SKEL_Spine2", "SKEL_Spine3", "SKEL_L_Clavicle",
                                                  "SKEL_R_Clavicle", "RB_L_ArmRoll", "RB_R_ArmRoll"])
parser.add_argument("--rigid-behind", type=float)
parser.add_argument("--rigid-z", type=float, nargs=2, default=(0.10, 0.45))
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
tex = os.path.join(os.path.abspath(args.textures), "")
FALLBACK = {"SKEL_Spine0": "SKEL_Spine1", "SKEL_Spine_Root": "SKEL_Spine1", "SKEL_Pelvis": "SKEL_Spine1",
            "SKEL_L_UpperArm": "RB_L_ArmRoll", "SKEL_R_UpperArm": "RB_R_ArmRoll",
            "SKEL_Neck_1": "SKEL_Spine3", "RB_Neck_1": "SKEL_Spine3"}


def mesh_under(obj):
    if obj.type == "MESH":
        return obj
    for child in obj.children:
        found = mesh_under(child)
        if found:
            return found
    return None


dictionary = bpy.data.objects[args.template]
model = mesh_under(dictionary)
drawable = model.parent
source = mesh_under(bpy.data.objects[args.weights_from])
lp = bpy.data.objects["LP"]
old = model.data
model.data = lp.data
bpy.data.objects.remove(lp)
bpy.data.meshes.remove(old)
model.vertex_groups.clear()
transfer = model.modifiers.new("dt", "DATA_TRANSFER")
transfer.object = source
transfer.use_vert_data = True
transfer.data_types_verts = {"VGROUP_WEIGHTS"}
transfer.vert_mapping = "POLYINTERP_NEAREST"
transfer.layers_vgroup_select_src = "ALL"
transfer.layers_vgroup_select_dst = "NAME"
bpy.ops.object.select_all(action="DESELECT")
model.select_set(True)
bpy.context.view_layer.objects.active = model
bpy.ops.object.datalayout_transfer(modifier="dt")
while model.modifiers[0].name != "dt":
    bpy.ops.object.modifier_move_up(modifier="dt")
bpy.ops.object.modifier_apply(modifier="dt")

names = {g.index: g.name for g in model.vertex_groups}
weights = []
for vertex in model.data.vertices:
    current = {}
    for element in vertex.groups:
        name = names[element.group]
        name = name if name in args.bones else FALLBACK.get(name)
        if name and element.weight > 0:
            current[name] = current.get(name, 0) + element.weight
    total = sum(current.values()) or 1
    mixed = {n: w / total for n, w in current.items()}
    if args.rigid_behind is not None:
        co = model.matrix_world @ vertex.co
        low, high = args.rigid_z
        t = min(1, max(0, (co.z - low) / (high - low)))
        k = min(1, max(0, (co.y - (args.rigid_behind - 0.005)) / 0.03)) if current else 1
        mixed = {n: (1 - k) * w for n, w in mixed.items()}
        for name, value in (("SKEL_Spine3", t), ("SKEL_Spine2", 1 - t)):
            mixed[name] = mixed.get(name, 0) + k * value
    top = sorted(((w, n) for n, w in mixed.items() if w > 0.01), reverse=True)[:4]
    total = sum(w for w, _ in top) or 1
    weights.append([(n, w / total) for w, n in top] or [(args.bones[0], 1.0)])
model.vertex_groups.clear()
groups = {name: model.vertex_groups.new(name=name) for name in args.bones}
used = set()
for index, entries in enumerate(weights):
    for name, value in entries:
        groups[name].add([index], value, "REPLACE")
        used.add(name)
for name in args.bones:
    if name not in used:
        model.vertex_groups.remove(groups[name])

mesh = model.data
for attribute in list(mesh.color_attributes):
    mesh.color_attributes.remove(attribute)
for name, color in (("Color 1", (1.0, 0.22, 0.0, 1.0)), ("Color 2", (0, 0, 0, 0))):
    for data in mesh.color_attributes.new(name, "BYTE_COLOR", "CORNER").data:
        data.color = color
mesh.uv_layers[0].name = "UVMap 0"
mesh.uv_layers.new(name="UVMap 1")

material = create_shader("ped.sps")
material.name = "ped_component"
# matte cloth and leather: vanilla backpack value (ped.sps defaults to 1.0)
material.node_tree.nodes["specularIntensityMult"].outputs[0].default_value = 0.125
suffix = f"{args.component}_{{}}_{args.drawable}"
samplers = {"DiffuseSampler": (f"{suffix.format('diff')}_a_uni", False),
            "BumpSampler": (suffix.format("normal"), True),
            "SpecSampler": (suffix.format("spec"), True)}
for node in material.node_tree.nodes:
    if node.type == "TEX_IMAGE" and node.name in samplers:
        name, embedded = samplers[node.name]
        image = bpy.data.images.load(tex + name + ".dds")
        image.name = name
        if embedded:
            image.colorspace_settings.name = "Non-Color"
        node.image = image
        node.texture_properties.embedded = embedded
mesh.materials.clear()
mesh.materials.append(material)


def decimated(ratio):
    temp = model.copy()
    temp.data = model.data.copy()
    temp.modifiers.clear()
    bpy.context.scene.collection.objects.link(temp)
    modifier = temp.modifiers.new("d", "DECIMATE")
    modifier.ratio = ratio
    modifier.use_collapse_triangulate = True
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = temp
    temp.select_set(True)
    bpy.ops.object.modifier_apply(modifier="d")
    result = temp.data
    bpy.data.objects.remove(temp)
    return result


def triangles(data):
    return sum(len(p.vertices) - 2 for p in data.polygons)


high_tris = triangles(model.data)
convert_obj_to_model(model)
medium = decimated(min(0.5, 2500 / high_tris))
low = decimated(min(0.2, 800 / high_tris))
model.sz_lods.get_lod(LODLevel.MEDIUM).mesh = medium
model.sz_lods.get_lod(LODLevel.LOW).mesh = low
print("LOD TRIS high", high_tris, "med", triangles(medium), "low", triangles(low))
if high_tris > 8000:
    print("WARN High LOD above the 8000 tris limit")
model.sz_lods.get_lod(LODLevel.VERYLOW).mesh = None
model.sz_lods.active_lod_level = LODLevel.HIGH
dictionary.name = f"{args.component}_export"
drawable.name = f"{args.component}_{args.drawable}_u"
model.name = drawable.name + ".model"

settings = bpy.context.preferences.addons["bl_ext.user_default.sollumz"].preferences.export_settings
settings.target_formats = {"NATIVE", "CWXML"}
settings.target_versions = {"GEN8"}
settings.exclude_skeleton = True
settings.limit_to_selected = True
settings.export_ytds = False
settings.apply_transforms = False
bpy.ops.object.select_all(action="DESELECT")
for obj in (dictionary, drawable, model):
    obj.hide_set(False)
    obj.hide_viewport = False
    obj.select_set(True)
bpy.context.view_layer.objects.active = dictionary
os.makedirs(args.out, exist_ok=True)
print("EXPORT", bpy.ops.sollumz.export_assets(directory=os.path.join(os.path.abspath(args.out), ""), direct_export=True))
