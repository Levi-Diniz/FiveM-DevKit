"""Fluid wounded crawl: left hand on the ground, right hand on the belly, dragging knees, hip and shoulder sway, breathing.

crawl_ref2.write_xml(out_dir, dict_name) writes fwd, bwd and idle. speed() is the script speed that keeps the hand planted.
"""
import math

import bpy
from mathutils import Matrix, Quaternion, Vector

import crawl
import pose

GAIT_FRAMES = 27
GAITS = 2
CYCLE = GAIT_FRAMES * GAITS
IDLE_FRAMES = 90
GROUND = crawl.GROUND

P = {
    "pitch": 72.0,
    "roll": 11.0,
    "hunch": 26.0,
    "neck_up": 26.0,
    "head_up": 22.0,
    "duty_hand": 0.556,
    "duty_knee": 0.7,
    "hand_stride": 0.50,
    "knee_stride": 0.36,
    "hand_lift": 0.12,
    "knee_lift": 0.045,
    "tangent": 0.55,
    "hand_out": 0.09,
    "hand_front": 0.07,
    "bob_keep": 0.5,
    "knee_x": 0.17,
    "knee_z": 0.075,
    "palm_z": 0.022,
    "splay": 0.22,
    "start_hand": 0.0,
    "start_r_knee": 0.333,
    "start_l_knee": 0.667,
    "l_pole": (0.9, 0.5, 0.45),
    "belly_front": 0.15,
    "belly_side": -0.02,
    "belly_down": 0.05,
    "hip_roll": 4.5,
    "hip_yaw": 5.0,
    "hip_shift": 0.018,
    "shoulder_yaw": 7.0,
    "shoulder_roll": 3.0,
    "spine_lag": 0.06,
    "clav_reach": 9.0,
    "clav_push": 5.0,
    "head_keep": 0.65,
    "nod": 2.0,
    "breath_chest": 1.6,
    "breath_clav": 1.8,
    "breath_belly": 0.008,
}


def speed():
    return P["hand_stride"] / (P["duty_hand"] * GAIT_FRAMES / crawl.FPS)


def hermite(y0, y1, m0, m1, t):
    t2, t3 = t * t, t * t * t
    return (2 * t3 - 3 * t2 + 1) * y0 + (t3 - 2 * t2 + t) * m0 + (-2 * t3 + 3 * t2) * y1 + (t3 - t2) * m1


def swing(g, start, duty):
    p = (g - start) % 1.0
    if p < duty:
        return 0.0
    return math.sin(math.pi * (p - duty) / (1 - duty)) ** 2


def limb(g, start, duty, center, stride, lift, idle):
    p = duty / 2 if idle else (g - start) % 1.0
    back, front = center + stride / 2, center - stride / 2
    if p < duty:
        return front + stride * (p / duty), 0.0, 0.0
    v = (p - duty) / (1 - duty)
    m = stride / duty * (1 - duty) * P["tangent"]
    s = math.sin(math.pi * v) ** 2
    return hermite(back, front, m, m, v), lift * s, s


def hip_need(arm, side, knee):
    hip = crawl.head(arm, f"SKEL_{side}_Thigh")
    length = (arm.data.bones[f"SKEL_{side}_Calf"].head_local - arm.data.bones[f"SKEL_{side}_Thigh"].head_local).length
    dx, dy = knee[0] - hip.x, knee[1] - hip.y
    return knee[2] + math.sqrt(max(length * length - dx * dx - dy * dy, 0.01 * length * length)) - hip.z


def bone_delta(arm, name):
    pb = arm.pose.bones[name]
    return pb.matrix.to_3x3() @ pb.bone.matrix_local.to_3x3().inverted()


def rotate_world(arm, name, axis, degrees):
    pose.rotate_about_head(arm, name, Quaternion(Vector(axis).normalized(), math.radians(degrees)))


def signals(g, idle):
    if idle:
        return {"sr": 0.0, "sl": 0.0, "sh": 0.0, "sh_lag": 0.0, "sr_lag": 0.0, "sl_lag": 0.0}
    lag = P["spine_lag"]
    return {
        "sr": swing(g, P["start_r_knee"], P["duty_knee"]),
        "sl": swing(g, P["start_l_knee"], P["duty_knee"]),
        "sh": swing(g, P["start_hand"], P["duty_hand"]),
        "sh_lag": swing(g - lag, P["start_hand"], P["duty_hand"]),
        "sr_lag": swing(g - lag, P["start_r_knee"], P["duty_knee"]),
        "sl_lag": swing(g - lag, P["start_l_knee"], P["duty_knee"]),
    }


NEUTRAL = {}


def neutral(arm):
    if NEUTRAL:
        return NEUTRAL
    pose.TORSO = {}
    pose.reset_pose(arm)
    pose.rotate_about_head(arm, "SKEL_ROOT", Quaternion((0, 1, 0), math.radians(P["roll"])) @ Quaternion((1, 0, 0), math.radians(P["pitch"])))
    hip_y = (crawl.head(arm, "SKEL_R_Thigh").y + crawl.head(arm, "SKEL_L_Thigh").y) / 2
    knees = {side: (sign * P["knee_x"], hip_y, GROUND + P["knee_z"]) for side, sign in (("R", -1.0), ("L", 1.0))}
    NEUTRAL["hip_y"] = hip_y
    NEUTRAL["shoulder"] = crawl.head(arm, "SKEL_L_UpperArm").copy()
    NEUTRAL["rise"] = sum(hip_need(arm, side, knee) for side, knee in knees.items()) / 2
    return NEUTRAL


def body_frame(arm, phase, mode="walk"):
    idle = mode == "idle"
    g = (phase * GAITS) % 1.0
    breath = math.sin(2 * math.pi * phase)
    drift = 0.0 if not idle else math.sin(2 * math.pi * phase + 1.3)
    s = signals(g, idle)

    base = neutral(arm)
    pose.TORSO = {}
    pose.reset_pose(arm)
    root = arm.pose.bones["SKEL_ROOT"]
    hip_roll = P["roll"] + P["hip_roll"] * (s["sr"] - s["sl"]) + 1.2 * drift
    hip_yaw = P["hip_yaw"] * (s["sr"] - s["sl"])
    rot = Quaternion((0, 0, 1), math.radians(hip_yaw)) @ Quaternion((0, 1, 0), math.radians(hip_roll)) @ Quaternion((1, 0, 0), math.radians(P["pitch"]))
    pose.rotate_about_head(arm, "SKEL_ROOT", rot)

    hip_y = base["hip_y"]
    knees = {}
    for side, start in (("R", P["start_r_knee"]), ("L", P["start_l_knee"])):
        sign = -1.0 if side == "R" else 1.0
        y, lift, k = limb(g, start, P["duty_knee"], hip_y, P["knee_stride"], P["knee_lift"], idle)
        knees[side] = ((sign * P["knee_x"], y, GROUND + P["knee_z"] + lift), k)
    weights = {side: (1 - k) ** 2 + 0.05 for side, (_, k) in knees.items()}
    rise = sum(weights[side] * hip_need(arm, side, target) for side, (target, _) in knees.items()) / sum(weights.values())
    rise = base["rise"] + P["bob_keep"] * (rise - base["rise"])
    shift = P["hip_shift"] * (s["sr"] - s["sl"]) + 0.006 * drift
    root.matrix = Matrix.Translation((shift, 0, rise)) @ root.matrix
    bpy.context.view_layer.update()

    shoulder_yaw = -P["shoulder_yaw"] * s["sh_lag"] - 0.7 * P["hip_yaw"] * (s["sr_lag"] - s["sl_lag"])
    shoulder_roll = P["shoulder_roll"] * s["sh_lag"] - 0.5 * P["hip_roll"] * (s["sr_lag"] - s["sl_lag"])
    for index, name in enumerate(("SKEL_Spine1", "SKEL_Spine2", "SKEL_Spine3")):
        share = (0.25, 0.35, 0.4)[index]
        crawl.pitch(arm, name, -P["hunch"] / 3 + P["breath_chest"] * breath * (0.2, 0.4, 0.4)[index])
        crawl.yaw(arm, name, shoulder_yaw * share)
        rotate_world(arm, name, (0, 1, 0), shoulder_roll * share)

    for side, sign in (("L", 1.0), ("R", -1.0)):
        d = bone_delta(arm, "SKEL_Spine3")
        front, up = d @ Vector((0, -1, 0)), d @ Vector((0, 0, 1))
        elevate = P["breath_clav"] * breath
        if side == "L":
            elevate += P["clav_push"] * (1 - s["sh"]) * 0.5
            rotate_world(arm, f"SKEL_{side}_Clavicle", up, -P["clav_reach"] * s["sh"])
        rotate_world(arm, f"SKEL_{side}_Clavicle", front, sign * elevate)

    total_roll = hip_roll - P["roll"] + shoulder_roll
    total_yaw = hip_yaw + shoulder_yaw
    nod = P["nod"] * math.sin(2 * math.pi * (g - P["start_hand"] - P["duty_hand"] * 0.1)) if not idle else 0.6 * breath
    crawl.pitch(arm, "SKEL_Neck_1", P["neck_up"] + nod * 0.5)
    crawl.pitch(arm, "SKEL_Head", P["head_up"] + nod * 0.5)
    rotate_world(arm, "SKEL_Neck_1", (0, 1, 0), -P["head_keep"] * total_roll * 0.5)
    crawl.yaw(arm, "SKEL_Neck_1", -P["head_keep"] * total_yaw * 0.5)
    rotate_world(arm, "SKEL_Head", (0, 1, 0), -P["head_keep"] * total_roll * 0.5)
    crawl.yaw(arm, "SKEL_Head", -P["head_keep"] * total_yaw * 0.5)

    shoulder = base["shoulder"]
    y, lift, k = limb(g, P["start_hand"], P["duty_hand"], shoulder.y - P["hand_front"], P["hand_stride"], P["hand_lift"], idle)
    a = math.radians(40.0 * k)
    f_des = (0.3 * math.cos(a), -math.cos(a), -math.sin(a))
    n_des = (0, math.sin(a), -math.cos(a))
    palm = (shoulder.x + P["hand_out"], y, GROUND + P["palm_z"] + lift)
    pose.place_hand(arm, "L", palm, f_des, n_des, P["l_pole"], 88.0)

    d = bone_delta(arm, "SKEL_Spine1")
    front, left, up = d @ Vector((0, -1, 0)), d @ Vector((1, 0, 0)), d @ Vector((0, 0, 1))
    belly_front = P["belly_front"] + P["breath_belly"] * breath
    belly = crawl.head(arm, "SKEL_Spine1") + front * belly_front + left * P["belly_side"] - up * P["belly_down"]
    fingers = (left * 0.85 - up * 0.35).normalized()
    elbow_pole = belly_pole(front, left)
    pose.place_hand(arm, "R", belly, fingers, -front, elbow_pole, 60.0)
    pose.curl_fingers(arm, "R", pose.hand_frame(arm, "R")[1], 0.35 + 0.05 * breath)

    for side, (knee, k) in knees.items():
        sign = -1.0 if side == "R" else 1.0
        crawl.place_leg(arm, side, knee, math.radians(5.0) + math.radians(18.0) * k, math.radians(-10.0) + math.radians(10.0) * k, sign * P["splay"])
    bpy.context.view_layer.update()


def belly_pole(front, left):
    side, chest, down = P.get("belly_pole", (0.35, 0.25, 1.0))
    return (-left * side + front * chest + Vector((0, 0, -down))).normalized()


def preview(phase, mode="walk"):
    arm = bpy.data.objects[pose.ARM_NAME]
    body_frame(arm, phase, mode)


def bones(arm):
    return crawl.ANIMATED + crawl.finger_bones(arm, "R")


def write_xml(out_dir, dict_name, extra=()):
    arm = bpy.data.objects[pose.ARM_NAME]
    return crawl.write_xml(out_dir, dict_name, CYCLE, body_frame, IDLE_FRAMES, extra, bones(arm))
