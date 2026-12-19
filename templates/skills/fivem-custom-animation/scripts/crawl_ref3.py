"""Final version: crawl_ref2 with the elbow out in a V, plus a getup clip that ends exactly on idle phase 0.

crawl_ref3.write_xml(out_dir, dict_name) writes fwd, bwd, idle and getup.
"""
import math

import bpy
from mathutils import Matrix, Quaternion, Vector

import crawl
import crawl_ref2 as ref2
import pose

GETUP_FRAMES = 42
GROUND = crawl.GROUND

P = dict(ref2.P)
P.update({
    "belly_front": 0.20,
    "belly_down": -0.09,
    "belly_pole": (1.0, -0.3, 0.0),
})


def seg(t, a, b):
    return min(max((t - a) / (b - a), 0.0), 1.0)


def ease(x):
    return x * x * x * (x * (x * 6 - 15) + 10)


def lerp(a, b, x):
    return a + (b - a) * x


def vlerp(a, b, x):
    return Vector(a).lerp(Vector(b), x)


def getup_pose(arm, t):
    e_push = ease(seg(t, 0.08, 0.6))
    e_knee = ease(seg(t, 0.3, 0.88))
    e_lh = ease(seg(t, 0.22, 0.5))
    e_rh = ease(seg(t, 0.5, 0.95))
    e_head = ease(seg(t, 0.12, 0.7))
    base = ref2.neutral(arm)

    pose.TORSO = {}
    pose.reset_pose(arm)
    root = arm.pose.bones["SKEL_ROOT"]
    pitch = lerp(90.0, P["pitch"], e_push)
    roll = lerp(0.0, P["roll"], e_push)
    pose.rotate_about_head(arm, "SKEL_ROOT", Quaternion((0, 1, 0), math.radians(roll)) @ Quaternion((1, 0, 0), math.radians(pitch)))

    hip_y = (crawl.head(arm, "SKEL_R_Thigh").y + crawl.head(arm, "SKEL_L_Thigh").y) / 2
    knees = {}
    for side, sign in (("R", -1.0), ("L", 1.0)):
        y = lerp(hip_y + 0.385, base["hip_y"], e_knee)
        knees[side] = (sign * lerp(0.12, P["knee_x"], e_knee), y, GROUND + P["knee_z"] + 0.03 * math.sin(math.pi * e_knee))
    rise = sum(ref2.hip_need(arm, side, knee) for side, knee in knees.items()) / 2
    root.matrix = Matrix.Translation((0, 0, rise)) @ root.matrix
    bpy.context.view_layer.update()

    hunch = lerp(-6.0, P["hunch"], e_push)
    for name in ("SKEL_Spine1", "SKEL_Spine2", "SKEL_Spine3"):
        crawl.pitch(arm, name, -hunch / 3)
    crawl.pitch(arm, "SKEL_Neck_1", lerp(34.0, P["neck_up"], e_head))
    crawl.pitch(arm, "SKEL_Head", lerp(14.0, P["head_up"], e_head))

    shoulder_l = crawl.head(arm, "SKEL_L_UpperArm")
    start_l = (shoulder_l.x + 0.07, shoulder_l.y + 0.03, GROUND + P["palm_z"])
    end_l = (base["shoulder"].x + P["hand_out"], base["shoulder"].y - P["hand_front"], GROUND + P["palm_z"])
    palm_l = vlerp(start_l, end_l, e_lh)
    palm_l.z += 0.07 * math.sin(math.pi * e_lh)
    a = math.radians(30.0 * math.sin(math.pi * e_lh))
    pose.place_hand(arm, "L", palm_l, (0.3 * math.cos(a), -math.cos(a), -math.sin(a)), (0, math.sin(a), -math.cos(a)), P["l_pole"], 88.0)

    d = ref2.bone_delta(arm, "SKEL_Spine1")
    front, left, up = d @ Vector((0, -1, 0)), d @ Vector((1, 0, 0)), d @ Vector((0, 0, 1))
    belly = crawl.head(arm, "SKEL_Spine1") + front * P["belly_front"] + left * P["belly_side"] - up * P["belly_down"]
    shoulder_r = crawl.head(arm, "SKEL_R_UpperArm")
    ground_r = Vector((shoulder_r.x - 0.05, shoulder_r.y + 0.04, GROUND + P["palm_z"]))
    palm_r = ground_r.lerp(belly, e_rh)
    palm_r.z += 0.05 * math.sin(math.pi * e_rh)
    f_r = Vector((-0.3, -1.0, 0.0)).normalized().lerp((left * 0.85 - up * 0.35).normalized(), e_rh).normalized()
    n_r = Vector((0, 0, -1)).lerp(-front, e_rh).normalized()
    pole_ground = Vector((-0.9, 0.5, 0.45)).normalized()
    pole_belly = ref2.belly_pole(front, left)
    pose.place_hand(arm, "R", palm_r, f_r, n_r, pole_ground.lerp(pole_belly, e_rh).normalized(), lerp(88.0, 60.0, e_rh))
    pose.curl_fingers(arm, "R", pose.hand_frame(arm, "R")[1], 0.35 * e_rh)

    for side, knee in knees.items():
        sign = -1.0 if side == "R" else 1.0
        lift = math.sin(math.pi * e_knee)
        crawl.place_leg(arm, side, knee, math.radians(lerp(0.0, 5.0, e_knee) + 14.0 * lift), math.radians(-10.0 + 8.0 * lift), sign * P["splay"] * e_knee)
    bpy.context.view_layer.update()


def blend(a, b, w):
    out = {}
    for name, item in a.items():
        qa, qb = item["q"], b[name]["q"]
        if qa.dot(qb) < 0:
            qb = -qb
        out[name] = {"q": qa.slerp(qb, w)}
        if "t" in item:
            out[name]["t"] = item["t"].lerp(b[name]["t"], w)
    return out


def getup_samples():
    arm = bpy.data.objects[pose.ARM_NAME]
    ref2.body_frame(arm, 0.0, "idle")
    bones = ref2.bones(arm)
    target = crawl.capture(arm, bones)
    samples = []
    for f in range(GETUP_FRAMES + 1):
        t = f / GETUP_FRAMES
        getup_pose(arm, t)
        samples.append(blend(crawl.capture(arm, bones), target, ease(seg(t, 0.78, 1.0))))
    return samples


class Swap:
    """Runs crawl_ref2 with the parameters of this module, then restores them."""

    def __enter__(self):
        self.params = dict(ref2.P)
        self.set(P)

    def __exit__(self, *exc):
        self.set(self.params)

    def set(self, params):
        ref2.P.clear()
        ref2.P.update(params)
        ref2.NEUTRAL.clear()


def preview(phase, mode="walk"):
    arm = bpy.data.objects[pose.ARM_NAME]
    with Swap():
        if mode == "getup":
            getup_pose(arm, phase)
        else:
            ref2.body_frame(arm, phase, mode)


def write_xml(out_dir, dict_name):
    with Swap():
        return ref2.write_xml(out_dir, dict_name, (("getup", "crawl_getup", getup_samples()),))
