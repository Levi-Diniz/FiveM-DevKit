"""Upper-body clips: copy the torso of an original animation and freeze arms, hands and fingers.

python graft.py in.ycd.xml out.ycd.xml --vanilla "vanilla/anim@heists@box_carry@.ycd.xml" [--anim hash_47FE89B5]

- Torso (spine, neck, head, clavicles): channels copied untouched from the original animation.
- Every other bone: StaticQuaternion with the value of its first frame.
Copied channels carry one value per frame, so the input needs the same FrameCount as the original (202 for box_carry idle).
The input must animate the torso bones; keep legs, root, IK_ and PH_ bones out of it.
"""
import argparse
import sys
import xml.etree.ElementTree as ET

# Spine_Root, Spine0-3, Neck_1, Head, R_Clavicle, L_Clavicle
TORSO = {57597, 23553, 24816, 24817, 24818, 39317, 31086, 10706, 64729}
ROTATION = 1


def bone_items(anim):
    bones = [(int(b.find("BoneId").get("value")), int(b.find("Track").get("value"))) for b in anim.find("BoneIds")]
    return bones, list(anim.find("Sequences")[0].find("SequenceData"))


def frame_count(anim):
    return int(anim.find("FrameCount").get("value"))


def find_animation(path, name):
    for anim in ET.parse(path).getroot().find("Animations"):
        if anim.find("Hash").text == name:
            return anim
    sys.exit(f"{name} not found in {path}")


def first_value(channel):
    kind = channel.find("Type").get("value")
    if kind == "StaticFloat":
        return float(channel.find("Value").get("value"))
    values = [float(v) for v in channel.find("Values").text.split()]
    if kind == "IndirectQuantizeFloat":
        return values[int(channel.find("Frames").text.split()[0])]
    return values[0]


def first_quaternion(item):
    """First frame of a rotation item as (x, y, z, w)."""
    channels = list(item.find("Channels"))
    kind = channels[-1].find("Type").get("value")
    if kind == "StaticQuaternion":
        value = channels[0].find("Value")
        return tuple(float(value.get(k)) for k in "xyzw")
    if kind == "CachedQuaternion1":
        parts = [first_value(c) for c in channels[:3]]
        rest = max(1 - sum(v * v for v in parts), 0.0) ** 0.5
        parts.insert(int(channels[-1].find("QuatIndex").get("value")), rest)
    elif len(channels) == 4 and kind != "CachedQuaternion2":
        parts = [first_value(c) for c in channels]
    else:
        sys.exit(f"unsupported rotation channels ending in {kind}")
    norm = sum(v * v for v in parts) ** 0.5
    return tuple(v / norm for v in parts)


def torso_frame(path, name):
    """{bone tag: (x, y, z, w)} of the torso on the first frame, in raw file space. Use it to pose the arms over it."""
    bones, items = bone_items(find_animation(path, name))
    return {tag: first_quaternion(item) for (tag, track), item in zip(bones, items) if tag in TORSO and track == ROTATION}


def static_quaternion(item):
    if len(item.find("Channels")) == 1:
        return item
    x, y, z, w = first_quaternion(item)
    new = ET.Element("Item")
    chans = ET.SubElement(new, "Channels")
    entry = ET.SubElement(chans, "Item")
    ET.SubElement(entry, "Type", value="StaticQuaternion")
    ET.SubElement(entry, "Value", x=f"{x:.7f}", y=f"{y:.7f}", z=f"{z:.7f}", w=f"{w:.7f}")
    return new


def graft(src, dst, vanilla, name):
    original = find_animation(vanilla, name)
    torso = dict(zip(*bone_items(original)))
    tree = ET.parse(src)
    for anim in tree.getroot().find("Animations"):
        label = anim.find("Hash").text
        if frame_count(anim) != frame_count(original):
            sys.exit(f"{label} has {frame_count(anim)} frames and {name} has {frame_count(original)}: they must match")
        bones, items = bone_items(anim)
        missing = TORSO - {tag for tag, track in bones if track == ROTATION}
        if missing:
            sys.exit(f"{label} does not animate the torso bones {sorted(missing)}")
        others = [key for key in bones if key[1] != ROTATION]
        if others:
            sys.exit(f"{label} has tracks other than rotation {others}: upper-body clips must not move the root")
        data = anim.find("Sequences")[0].find("SequenceData")
        for index, (key, item) in enumerate(zip(bones, items)):
            data.remove(item)
            data.insert(index, torso[key] if key[0] in TORSO else static_quaternion(item))
        print(label, "ok", len(bones), "bones")
    tree.write(dst, encoding="UTF-8", xml_declaration=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("src")
    parser.add_argument("dst")
    parser.add_argument("--vanilla", required=True, help="XML from extract_ycd.ps1")
    parser.add_argument("--anim", default="hash_47FE89B5", help="hash printed by extract_ycd.ps1 with \"torso True\" (default: box_carry idle)")
    args = parser.parse_args()
    graft(args.src, args.dst, args.vanilla, args.anim)
