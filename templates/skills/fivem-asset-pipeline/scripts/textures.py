"""PNG bakes -> GTA DDS set (DXT1 with mips). Normal map green channel is inverted.

python textures.py <bake_dir> <component> [--count 3] [--drawable 000]
Reads diff_1.png..diff_N.png and normal.png; writes <component>_diff_<drawable>_<a..>_uni.dds, _normal_, _spec_.
"""
import argparse
import os

from PIL import Image, ImageOps

import dds

parser = argparse.ArgumentParser()
parser.add_argument("folder")
parser.add_argument("component")
parser.add_argument("--count", type=int, default=1)
parser.add_argument("--drawable", default="000")
args = parser.parse_args()


def path(name):
    return os.path.join(args.folder, name)


prefix = args.component
for index in range(args.count):
    letter = chr(ord("a") + index)
    dds.to_dds(path(f"diff_{index + 1}.png"), path(f"{prefix}_diff_{args.drawable}_{letter}_uni.dds"))
r, g, b = Image.open(path("normal.png")).convert("RGB").split()
Image.merge("RGB", (r, ImageOps.invert(g), b)).save(path("normal_dx.png"))
dds.to_dds(path("normal_dx.png"), path(f"{prefix}_normal_{args.drawable}.dds"))
Image.new("RGB", (256, 256), (48, 48, 48)).save(path("spec.png"))
dds.to_dds(path("spec.png"), path(f"{prefix}_spec_{args.drawable}.dds"))
print("ok")
