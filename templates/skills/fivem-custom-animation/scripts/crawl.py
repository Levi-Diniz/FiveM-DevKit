"""Base generator: poses a cycle, samples it and writes the .ycd.xml in the layout of the original GTA animations.

Runs inside Blender with the Sollumz add-on enabled (bone tags come from it).
New animation: write frame_fn(arm, phase, mode), then
    samples = sample_cycle(frames, mode, frame_fn, bones)
    write_clips(out_dir, dict_name, [(clip, anim, samples), ...])
body_frame() is the four-point crawl, kept as a worked example; write_xml() writes its fwd/bwd/idle clips.
"""
import math
import os
import xml.etree.ElementTree as ET

import bpy
from mathutils import Matrix, Quaternion, Vector

import pose

FPS = 30
CYCLE = 20
IDLE_FRAMES = 60
GROUND = -1.0
VECTOR3, QUATERNION = 0, 1

P = {
    "hip_drop": 0.9,
    "hand_stride": 0.30,
    "knee_stride": 0.30,
    "hand_lift": 0.11,
    "knee_lift": 0.08,
    "hand_x": 0.215,
    "knee_x": 0.115,
    "hand_front": 0.04,
    "knee_front": 0.0,
    "palm_z": 0.022,
    "knee_z": 0.085,
    "neck_up": 28.0,
    "head_up": 24.0,
    "chest_up": 4.0,
    "twist": 3.5,
    "swing": 88.0,
    "r_pole": (-0.9, 0.45, 0.35),
    "l_pole": (0.9, 0.45, 0.35),
}

SIDES = ("R", "L")
ANIMATED = [
    "SKEL_ROOT", "SKEL_Pelvis", "SKEL_Spine_Root", "SKEL_Spine0", "SKEL_Spine1", "SKEL_Spine2", "SKEL_Spine3",
    "SKEL_Neck_1", "SKEL_Head",
] + [f"SKEL_{s}_{b}" for s in SIDES for b in ("Clavicle", "UpperArm", "Forearm", "Hand", "Thigh", "Calf", "Foot", "Toe0")]


def rest_local(arm, name):
    bone = arm.data.bones[name]
    if bone.parent:
        return bone.parent.matrix_local.inverted() @ bone.matrix_local
    return bone.matrix_local.copy()


def head(arm, name):
    return pose.head(arm, name)


def aim(arm, bone, child, direction):
    current = head(arm, child) - head(arm, bone)
    pose.rotate_about_head(arm, bone, current.rotation_difference(Vector(direction).normalized()))


def pitch(arm, bone, degrees):
    pose.rotate_about_head(arm, bone, Quaternion((1, 0, 0), math.radians(-degrees)))


def yaw(arm, bone, degrees):
    pose.rotate_about_head(arm, bone, Quaternion((0, 0, 1), math.radians(degrees)))


def smooth(v):
    return v * v * (3 - 2 * v)


def limb_path(phase, center_y, stride, lift):
    phase = phase % 1.0
    if phase < 0.5:
        u = phase / 0.5
        return center_y - stride / 2 + stride * u, 0.0, 0.0
    v = (phase - 0.5) / 0.5
    return center_y + stride / 2 - stride * smooth(v), lift * math.sin(math.pi * v), math.sin(math.pi * v)


def place_leg(arm, side, knee, shin_up, foot_up, splay=0.0):
    thigh, calf, foot, toe = (f"SKEL_{side}_{n}" for n in ("Thigh", "Calf", "Foot", "Toe0"))
    for name in (thigh, calf, foot, toe):
        arm.pose.bones[name].rotation_quaternion = Quaternion((1, 0, 0, 0))
    bpy.context.view_layer.update()
    hip = head(arm, thigh)
    length = (head(arm, calf) - hip).length
    dx = knee[0] - hip.x
    dy = knee[1] - hip.y
    limit = math.sqrt(max(length * length - 0.09 * length * length, 0.0))
    reach = math.sqrt(dx * dx + dy * dy)
    if reach > limit:
        dy = math.copysign(math.sqrt(max(limit * limit - dx * dx, 0.0)), dy)
    dz = -math.sqrt(max(length * length - dx * dx - dy * dy, 0.0))
    aim(arm, thigh, calf, (dx, dy, dz))
    aim(arm, calf, foot, (splay, math.cos(shin_up), math.sin(shin_up)))
    aim(arm, foot, toe, (splay, math.cos(foot_up), math.sin(foot_up)))


def body_frame(arm, phase, mode="walk"):
    pose.TORSO = {}
    pose.reset_pose(arm)
    root = arm.pose.bones["SKEL_ROOT"]
    pose.rotate_about_head(arm, "SKEL_ROOT", Quaternion((1, 0, 0), math.radians(90)))

    thigh_len = (arm.data.bones["SKEL_R_Calf"].head_local - arm.data.bones["SKEL_R_Thigh"].head_local).length
    hip_target_z = GROUND + P["knee_z"] + P["hip_drop"] * thigh_len
    hip_now = head(arm, "SKEL_R_Thigh").z * 0.5 + head(arm, "SKEL_L_Thigh").z * 0.5
    root.matrix = Matrix.Translation((0, 0, hip_target_z - hip_now)) @ root.matrix
    bpy.context.view_layer.update()

    twist = math.sin(2 * math.pi * phase) * P["twist"] if mode == "walk" else 0.0
    breath = math.sin(2 * math.pi * phase) * 1.2 if mode == "idle" else 0.0
    yaw(arm, "SKEL_Spine1", twist * 0.5)
    yaw(arm, "SKEL_Spine2", twist * 0.5)
    yaw(arm, "SKEL_Spine3", twist * 0.5)
    pitch(arm, "SKEL_Spine2", P["chest_up"] * 0.5 + breath)
    pitch(arm, "SKEL_Spine3", P["chest_up"] * 0.5 + breath)
    pitch(arm, "SKEL_Neck_1", P["neck_up"])
    pitch(arm, "SKEL_Head", P["head_up"])

    hip_y = (head(arm, "SKEL_R_Thigh").y + head(arm, "SKEL_L_Thigh").y) / 2
    phases = {"R_hand": 0.0, "L_knee": 0.0, "L_hand": 0.5, "R_knee": 0.5}
    for side in SIDES:
        sign = -1.0 if side == "R" else 1.0
        shoulder_y = head(arm, f"SKEL_{side}_UpperArm").y
        hand_ph = phases[f"{side}_hand"] + phase
        knee_ph = phases[f"{side}_knee"] + phase
        if mode == "idle":
            hand_ph, knee_ph = 0.25, 0.25
        y, lift, k = limb_path(hand_ph, shoulder_y - P["hand_front"], P["hand_stride"], P["hand_lift"])
        a = math.radians(38.0 * k)
        f_des = (sign * 0.12, -math.cos(a), -math.sin(a))
        n_des = (0, math.sin(a), -math.cos(a))
        palm = (sign * P["hand_x"], y, GROUND + P["palm_z"] + lift)
        pose.place_hand(arm, side, palm, f_des, n_des, P[f"{side.lower()}_pole"], P["swing"])

        y, lift, k = limb_path(knee_ph, hip_y - P["knee_front"], P["knee_stride"], P["knee_lift"])
        knee = (sign * P["knee_x"], y, GROUND + P["knee_z"] + lift)
        place_leg(arm, side, knee, math.radians(4.0) + math.radians(26.0) * k, math.radians(-12.0) + math.radians(14.0) * k)
    bpy.context.view_layer.update()


def finger_bones(arm, side):
    names = [f"SKEL_{side}_Finger{f}{j}" for f in range(5) for j in range(3)]
    return [n for n in names if n in arm.pose.bones]


def capture(arm, bones=None):
    out = {}
    for name in bones or ANIMATED:
        pb = arm.pose.bones[name]
        raw_q = (rest_local(arm, name).to_quaternion() @ pb.rotation_quaternion).normalized()
        out[name] = {"q": raw_q}
    if "SKEL_ROOT" in out:
        root = arm.pose.bones["SKEL_ROOT"]
        rl = rest_local(arm, "SKEL_ROOT")
        out["SKEL_ROOT"]["t"] = (rl @ Matrix.Translation(root.location)).translation.copy()
    return out


def sample_cycle(frames, mode, frame_fn=None, bones=None):
    """frames + 1 samples; the last one repeats the first so the loop closes."""
    arm = bpy.data.objects[pose.ARM_NAME]
    frame_fn = frame_fn or body_frame
    result = []
    for f in range(frames + 1):
        frame_fn(arm, (f % frames) / frames, mode)
        result.append(capture(arm, bones))
    return result


def joaat(text):
    h = 0
    for ch in text.lower().encode("utf-8"):
        h = (h + ch) & 0xFFFFFFFF
        h = (h + (h << 10)) & 0xFFFFFFFF
        h ^= h >> 6
    h = (h + (h << 3)) & 0xFFFFFFFF
    h ^= h >> 11
    return (h + (h << 15)) & 0xFFFFFFFF


def tag_of(arm, name):
    return int(arm.data.bones[name].bone_properties.tag)


def continuous(quats):
    out = [quats[0].copy()]
    for q in quats[1:]:
        q = q.copy()
        if out[-1].dot(q) < 0:
            q.negate()
        out.append(q)
    return out


def quant_channel(values, quantum=5e-5):
    lo, hi = min(values), max(values)
    step = quantum
    decoded = [lo + round((v - lo) / step) * step for v in values]
    return lo, step, decoded


def add_value(parent, name, value):
    e = ET.SubElement(parent, name)
    e.set("value", str(value))
    return e


def fmt(x):
    return f"{x:.9g}"


def quantize_item(parent, values):
    lo, step, decoded = quant_channel(values)
    item = ET.SubElement(parent, "Item")
    add_value(item, "Type", "QuantizeFloat")
    add_value(item, "Quantum", fmt(step))
    add_value(item, "Offset", fmt(lo))
    vals = ET.SubElement(item, "Values")
    vals.text = " ".join(fmt(v) for v in decoded)
    return decoded


def rotation_item(seq_data, quats):
    quats = continuous(quats)
    spread = max(max(abs(a.x - b.x), abs(a.y - b.y), abs(a.z - b.z), abs(a.w - b.w)) for a in quats for b in quats[:1])
    if spread < 2e-4 and all(q.dot(quats[0]) > 0.99999 for q in quats):
        q = quats[0].normalized()
        item = ET.SubElement(seq_data, "Item")
        chans = ET.SubElement(item, "Channels")
        ch = ET.SubElement(chans, "Item")
        add_value(ch, "Type", "StaticQuaternion")
        v = ET.SubElement(ch, "Value")
        for k, c in zip("xyzw", (q.x, q.y, q.z, q.w)):
            v.set(k, fmt(c))
        return
    comps = [[q.x for q in quats], [q.y for q in quats], [q.z for q in quats], [q.w for q in quats]]
    best = None
    for index in range(4):
        sign = 1.0 if sum(comps[index]) >= 0 else -1.0
        if min(sign * c for c in comps[index]) <= 0.05:
            continue
        score = min(sign * c for c in comps[index])
        if best is None or score > best[0]:
            best = (score, index, sign)
    if best is None:
        raise RuntimeError("no stable quaternion component: the bone turns too far in one clip, split it")
    _, index, sign = best
    item = ET.SubElement(seq_data, "Item")
    chans = ET.SubElement(item, "Channels")
    kept = [i for i in range(4) if i != index]
    for i in kept:
        quantize_item(chans, [sign * c for c in comps[i]])
    ch = ET.SubElement(chans, "Item")
    add_value(ch, "Type", "CachedQuaternion1")
    add_value(ch, "QuatIndex", index)


def translation_item(seq_data, vectors):
    item = ET.SubElement(seq_data, "Item")
    chans = ET.SubElement(item, "Channels")
    for axis in range(3):
        quantize_item(chans, [v[axis] for v in vectors])


def build_animation(root, name, samples, dict_name):
    arm = bpy.data.objects[pose.ARM_NAME]
    anim = ET.SubElement(root, "Item")
    ET.SubElement(anim, "Hash").text = name
    add_value(anim, "Unknown10", 0)
    add_value(anim, "FrameCount", len(samples))
    add_value(anim, "SequenceFrameLimit", len(samples) + 30)
    add_value(anim, "Duration", fmt((len(samples) - 1) / FPS))
    ET.SubElement(anim, "Unknown1C").text = f"hash_{(joaat(dict_name + '_' + name) + 1) & 0xFFFFFFFF:08X}"
    ids = ET.SubElement(anim, "BoneIds")
    seqs = ET.SubElement(anim, "Sequences")
    seq = ET.SubElement(seqs, "Item")
    ET.SubElement(seq, "Hash").text = "hash_00000000"
    add_value(seq, "FrameCount", len(samples))
    data = ET.SubElement(seq, "SequenceData")

    def bone_id(tag, track, kind):
        item = ET.SubElement(ids, "Item")
        add_value(item, "BoneId", tag)
        add_value(item, "Track", track)
        add_value(item, "Unk0", kind)

    if "SKEL_ROOT" in samples[0]:
        bone_id(0, 0, VECTOR3)
        translation_item(data, [s["SKEL_ROOT"]["t"] for s in samples])
    for bone in sorted(samples[0], key=lambda n: tag_of(arm, n)):
        bone_id(tag_of(arm, bone), 1, QUATERNION)
        rotation_item(data, [s[bone]["q"] for s in samples])


def clip_item(clips, name, anim_name, duration):
    item = ET.SubElement(clips, "Item")
    ET.SubElement(item, "Hash").text = name
    ET.SubElement(item, "Name").text = f"pack:/{name}"
    add_value(item, "Type", "Animation")
    add_value(item, "Unknown30", 0)
    ET.SubElement(item, "AnimationHash").text = anim_name
    add_value(item, "StartTime", 0)
    add_value(item, "EndTime", fmt(duration))
    add_value(item, "Rate", "1.0")


def write_clips(out_dir, dict_name, clips):
    """clips: (clip name, animation name, samples). The file name is the dictionary name, as the game requires."""
    root = ET.Element("ClipDictionary")
    clip_list = ET.SubElement(root, "Clips")
    anim_list = ET.SubElement(root, "Animations")
    for clip, anim, samples in clips:
        clip_item(clip_list, clip, anim, (len(samples) - 1) / FPS)
        build_animation(anim_list, anim, samples, dict_name)
    ET.indent(root, space=" ")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, dict_name + ".ycd.xml")
    ET.ElementTree(root).write(path, encoding="UTF-8", xml_declaration=True)
    return path


def write_xml(out_dir, dict_name, frames=CYCLE, frame_fn=None, idle_frames=IDLE_FRAMES, extra=(), bones=None):
    forward = sample_cycle(frames, "walk", frame_fn, bones)
    idle = sample_cycle(idle_frames, "idle", frame_fn, bones)
    backward = list(reversed(forward))
    clips = (("fwd", "crawl_fwd", forward), ("bwd", "crawl_bwd", backward), ("idle", "crawl_idle", idle))
    return write_clips(out_dir, dict_name, clips + tuple(extra))


def preview(phase, mode="walk"):
    body_frame(bpy.data.objects[pose.ARM_NAME], phase, mode)
