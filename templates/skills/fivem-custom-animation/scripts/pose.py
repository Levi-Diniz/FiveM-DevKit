"""Pose helpers for a GTA V ped rig inside Blender: arm IK, hand orientation, finger curl, bone rotation, render.

Import it inside Blender (see references/posing.md). Set pose.ARM_NAME when the armature has another name.
pose.TORSO maps bone name -> pose quaternion that reset_pose() reapplies; use it to pose arms over a fixed torso.
"""
import math

import bpy
from mathutils import Matrix, Quaternion, Vector

ARM_NAME = "mp_f_freemode_01"
TORSO = {}


def reset_pose(arm):
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.location = (0, 0, 0)
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.scale = (1, 1, 1)
    for name, quat in TORSO.items():
        arm.pose.bones[name].rotation_quaternion = quat
    bpy.context.view_layer.update()


def head(arm, name):
    return arm.matrix_world @ arm.pose.bones[name].head


def rotate_about_head(arm, name, quat):
    pb = arm.pose.bones[name]
    h = pb.head.copy()
    m = pb.matrix.copy()
    t = Matrix.Translation(h)
    pb.matrix = t @ quat.to_matrix().to_4x4() @ t.inverted() @ m
    bpy.context.view_layer.update()


def solve_arm(arm, side, target, pole):
    up, fore, hand = f"SKEL_{side}_UpperArm", f"SKEL_{side}_Forearm", f"SKEL_{side}_Hand"
    bones = arm.data.bones
    l1 = (bones[fore].head_local - bones[up].head_local).length
    l2 = (bones[hand].head_local - bones[fore].head_local).length
    s = head(arm, up)
    d = Vector(target) - s
    dist = min(d.length, (l1 + l2) * 0.999)
    u = d.normalized()
    a = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
    h = math.sqrt(max(l1 * l1 - a * a, 0.0))
    p = Vector(pole)
    perp = (p - u * p.dot(u)).normalized()
    elbow = s + u * a + perp * h
    cur = head(arm, fore) - s
    rotate_about_head(arm, up, cur.rotation_difference(elbow - s))
    e = head(arm, fore)
    cur = head(arm, hand) - e
    rotate_about_head(arm, fore, cur.rotation_difference(Vector(target) - e))
    return elbow


def hand_frame(arm, side):
    h = head(arm, f"SKEL_{side}_Hand")
    f = (head(arm, f"SKEL_{side}_Finger20") - h).normalized()
    lat = (head(arm, f"SKEL_{side}_Finger00") - head(arm, f"SKEL_{side}_Finger40")).normalized()
    n = f.cross(lat).normalized()
    if side == "R":
        n = -n
    return f, n


def orient_hand(arm, side, f_world, n_world, max_swing=28.0, max_twist=100.0):
    fore, hand = f"SKEL_{side}_Forearm", f"SKEL_{side}_Hand"
    axis_a = (head(arm, hand) - head(arm, fore)).normalized()
    f1 = Vector(f_world).normalized()
    limit = math.radians(max_swing)
    if axis_a.angle(f1) > limit:
        f1 = (Quaternion(axis_a.cross(f1).normalized(), limit) @ axis_a).normalized()
    n1 = (Vector(n_world) - f1 * Vector(n_world).dot(f1)).normalized()

    f0, n0 = hand_frame(arm, side)
    flat_now = n0 - axis_a * n0.dot(axis_a)
    flat_want = n1 - axis_a * n1.dot(axis_a)
    if flat_now.length > 1e-4 and flat_want.length > 1e-4:
        twist = flat_now.angle(flat_want)
        if flat_now.cross(flat_want).dot(axis_a) < 0:
            twist = -twist
        twist = max(-math.radians(max_twist), min(math.radians(max_twist), twist))
        rotate_about_head(arm, fore, Quaternion(axis_a, twist))

    f0, n0 = hand_frame(arm, side)
    a = Matrix((f0, n0, f0.cross(n0))).transposed()
    b = Matrix((f1, n1, f1.cross(n1))).transposed()
    rotate_about_head(arm, hand, (b @ a.inverted()).to_quaternion())
    return f1


def place_hand(arm, side, palm, f_des, n_des, pole, max_swing=28.0):
    names = [f"SKEL_{side}_UpperArm", f"SKEL_{side}_Forearm", f"SKEL_{side}_Hand"]
    f_use = Vector(f_des).normalized()
    for _ in range(3):
        for name in names:
            arm.pose.bones[name].rotation_quaternion = Quaternion((1, 0, 0, 0))
        bpy.context.view_layer.update()
        solve_arm(arm, side, Vector(palm) - f_use * 0.075, pole)
        f_use = orient_hand(arm, side, f_des, n_des, max_swing)


def curl_fingers(arm, side, palm_normal, amount):
    n = Vector(palm_normal).normalized()
    for finger in range(5):
        names = [f"SKEL_{side}_Finger{finger}{j}" for j in range(3)]
        names = [x for x in names if x in arm.pose.bones]
        if len(names) < 2:
            continue
        for x in names:
            arm.pose.bones[x].rotation_quaternion = Quaternion((1, 0, 0, 0))
        bpy.context.view_layer.update()
        heads = [arm.matrix_world @ arm.pose.bones[x].head for x in names]
        d = (heads[-1] - heads[0]).normalized()
        axis = d.cross(n)
        if axis.length < 1e-4:
            continue
        axis.normalize()
        gains = (0.35, 0.3, 0.25) if finger == 0 else (0.45, 0.8, 0.6)
        locals_ = []
        for x in names:
            m = (arm.matrix_world @ arm.pose.bones[x].matrix).to_3x3().normalized()
            locals_.append((m.inverted() @ axis).normalized())
        sign = 1.0
        for index, (x, la, g) in enumerate(zip(names, locals_, gains)):
            pb = arm.pose.bones[x]
            angle = amount * g * 1.6
            if index + 1 < len(names):
                child = arm.pose.bones[names[index + 1]]

                def seg():
                    return ((arm.matrix_world @ child.head) - (arm.matrix_world @ pb.head)).normalized()

                before = seg()
                pb.rotation_quaternion = Quaternion(la, angle)
                bpy.context.view_layer.update()
                sign = 1.0 if before.cross(seg()).dot(axis) >= 0 else -1.0
            pb.rotation_quaternion = Quaternion(la, sign * angle)
            bpy.context.view_layer.update()


def shoot(path, target=(0, 0, -0.5), direction=(0, -1, 0.15), dist=2.6, ortho=None, size=560):
    """Workbench render to an absolute .png path. direction points from the target to the camera (front is -Y)."""
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.render.resolution_x = sc.render.resolution_y = size
    cam = bpy.data.objects.get("Cam")
    if not cam:
        cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
        sc.collection.objects.link(cam)
    sc.camera = cam
    t = Vector(target)
    d = Vector(direction).normalized()
    cam.location = t + d * dist
    cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.type = "ORTHO" if ortho else "PERSP"
    if ortho:
        cam.data.ortho_scale = ortho
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
