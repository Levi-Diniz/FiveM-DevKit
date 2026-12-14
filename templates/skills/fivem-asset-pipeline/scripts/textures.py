"""PNG bakes -> GTA DDS set with mips. Normal map green channel is inverted.

python textures.py <bake_dir> <component> [--count 3] [--drawable 000] [--size 512]
                   [--ao 0.25] [--normal-strength 0.8] [--spec 48]
Reads diff_1.png..diff_N.png, normal.png and ao.png (if baked);
writes <component>_diff_<drawable>_<a..>_uni.dds, _normal_, _spec_.
Diffuse: --size (512 default, 1024 max), AO blended in, values kept in #1A1A1A-#DCDCDC, DXT5 only if it has alpha.
Normal: 512. Specular: flat 256.
"""
import argparse
import os

from PIL import Image, ImageChops, ImageOps

import dds

parser = argparse.ArgumentParser()
parser.add_argument("folder")
parser.add_argument("component")
parser.add_argument("--count", type=int, default=1)
parser.add_argument("--drawable", default="000")
parser.add_argument("--size", type=int, default=512, choices=(256, 512, 1024))
parser.add_argument("--ao", type=float, default=0.25, help="AO opacity over the diffuse")
parser.add_argument("--normal-strength", type=float, default=0.8)
parser.add_argument("--spec", type=int, default=48)
args = parser.parse_args()


def path(name):
    return os.path.join(args.folder, name)


def shrink(image, size):
    return image.resize((size, size), Image.LANCZOS) if image.width > size else image


prefix = args.component
shade = None
if os.path.exists(path("ao.png")):
    shade = shrink(Image.open(path("ao.png")).convert("L"), args.size).point(lambda v: round(255 - args.ao * (255 - v)))
else:
    print("WARN ao.png not found, diffuse has no ambient occlusion")
for index in range(args.count):
    letter = chr(ord("a") + index)
    source = shrink(Image.open(path(f"diff_{index + 1}.png")).convert("RGBA"), args.size)
    alpha = source.getchannel("A")
    color = source.convert("RGB")
    if shade:
        color = ImageChops.multiply(color, shade.resize(color.size).convert("RGB"))
    color = color.point(lambda v: min(220, max(26, v)))  # #1A..#DC
    fmt = "DXT1"
    if alpha.getextrema()[0] < 255:
        color.putalpha(alpha)
        fmt = "DXT5"
    color.save(path(f"diff_{index + 1}_final.png"))
    dds.to_dds(path(f"diff_{index + 1}_final.png"), path(f"{prefix}_diff_{args.drawable}_{letter}_uni.dds"), fmt)
r, g, b = shrink(Image.open(path("normal.png")).convert("RGB"), 512).split()


def soften(channel):
    return channel.point(lambda v: round(128 + (v - 128) * args.normal_strength))


Image.merge("RGB", (soften(r), ImageOps.invert(soften(g)), b)).save(path("normal_dx.png"))
dds.to_dds(path("normal_dx.png"), path(f"{prefix}_normal_{args.drawable}.dds"))
Image.new("RGB", (256, 256), (args.spec,) * 3).save(path("spec.png"))
dds.to_dds(path("spec.png"), path(f"{prefix}_spec_{args.drawable}.dds"))
print("ok")
