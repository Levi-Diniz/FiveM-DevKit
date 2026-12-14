"""Build a fitting scene: freemode skeleton + body + template component, all bound to armatures.

blender -b --python import_ped.py -- <gta_dir> <out.blend> [files...]
<gta_dir> must hold mp_m_freemode_01.yft next to the ydd files (skeleton comes from there).
Do NOT pass --factory-startup: it disables the Sollumz extension.
"""
import os
import sys

import bpy

gta, out, *files = sys.argv[sys.argv.index("--") + 1:]
gta = os.path.join(os.path.abspath(gta), "")
files = files or ["mp_m_freemode_01.yft", "head_000_r.ydd", "uppr_000_r.ydd", "lowr_000_r.ydd", "feet_000_u.ydd",
                  "jbib_000_u.ydd", "hand_001_u.ydd"]
settings = bpy.context.preferences.addons["bl_ext.user_default.sollumz"].preferences.import_settings
settings.dwd_import_external_skeleton = "FROM_DIR"
for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj)
bpy.ops.sollumz.import_assets(directory=gta, files=[{"name": name} for name in files])
for obj in bpy.data.objects:
    if obj.type == "MESH" and obj.vertex_groups:
        root = obj
        while root.parent:
            root = root.parent
        print("MESH", obj.name, "from", root.name, "groups", len(obj.vertex_groups))
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
