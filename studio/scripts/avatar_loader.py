"""Reusable R6 avatar importer for Blender.

Adapted from Town Story Engine / Story Kit `blender/rbx_import.py` (MIT License).
Reads characters read-only from `third_party/story-kit/assets/avatars_classic/<name>`.
Roblox space (x right, y up, -z forward, studs) -> Blender (x, -z, y). 1 stud = 1 unit.
Avatar faces Blender +Y by default.
"""
import json
import math
import os

import bpy
from mathutils import Vector


def conv(p):
    return Vector((p[0], -p[2], p[1]))


def lin(c):
    """sRGB 0..1 -> linear."""
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c[:3])


def _image(path):
    return bpy.data.images.load(path, check_existing=True)


def _principled(name, roughness=0.58):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = roughness
    return mat, nt, bsdf


def _tex_node(nt, path, interpolation="Linear"):
    node = nt.nodes.new("ShaderNodeTexImage")
    node.image = _image(path)
    node.interpolation = interpolation
    node.extension = "EXTEND"
    return node


def body_material(name, tex_path):
    mat, nt, bsdf = _principled(name, 0.58)
    tex = _tex_node(nt, tex_path)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def head_material(name, face_path, color):
    """Skin colour with the 2D face decal alpha-blended on top."""
    mat, nt, bsdf = _principled(name, 0.58)
    color = lin(color)
    tex = _tex_node(nt, face_path, "Cubic")
    tex.extension = "CLIP"
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (color[0], color[1], color[2], 1.0)
    nt.links.new(tex.outputs["Alpha"], mix.inputs[0])
    nt.links.new(tex.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    return mat


def accessory_material(name, tex_path, tint):
    mat, nt, bsdf = _principled(name, 0.65)
    tint = lin(tint)
    if tex_path:
        tex = _tex_node(nt, tex_path)
        if tuple(round(t, 3) for t in tint) != (1, 1, 1):
            mul = nt.nodes.new("ShaderNodeMix")
            mul.data_type = "RGBA"
            mul.blend_type = "MULTIPLY"
            mul.inputs[0].default_value = 1.0
            mul.inputs[7].default_value = (tint[0], tint[1], tint[2], 1.0)
            nt.links.new(tex.outputs["Color"], mul.inputs[6])
            nt.links.new(mul.outputs[2], bsdf.inputs["Base Color"])
        else:
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    else:
        bsdf.inputs["Base Color"].default_value = (tint[0], tint[1], tint[2], 1.0)
    return mat


def make_mesh(name, g, material, collection):
    me = bpy.data.meshes.new(name)
    me.from_pydata([conv(v) for v in g["verts"]], [], g["faces"])
    uv = me.uv_layers.new(name="UVMap")
    uvs = g["uvs"]
    for loop in me.loops:
        u, v = uvs[loop.vertex_index]
        uv.data[loop.index].uv = (u, 1.0 - v)
    for p in me.polygons:
        p.use_smooth = True
    me.validate()
    me.update()
    if len(me.vertices) == len(g.get("normals", [])):
        try:
            me.normals_split_custom_set_from_vertices([conv(n).normalized() for n in g["normals"]])
        except Exception:
            pass
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    collection.objects.link(ob)
    return ob


def _empty(name, collection, size=0.3):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = size
    collection.objects.link(e)
    return e


def import_avatar(story_kit_root, avatar_id, name=None, face_override=None, collection_parent=None):
    """Import an R6 avatar from story-kit into Blender.

    Returns dict: {"root": obj, "joints": {...}, "parts": {...}, "face_tex_node": node_or_none}
    """
    avatar_dir = os.path.join(story_kit_root, "assets", "avatars_classic", avatar_id)
    with open(os.path.join(avatar_dir, "avatar.json"), "r", encoding="utf8") as f:
        data = json.load(f)
    name = name or data.get("name", avatar_id)

    col = bpy.data.collections.new(f"char_{name}")
    parent = collection_parent or bpy.context.scene.collection
    parent.children.link(col)

    root = _empty(f"{name}_root", col, 1.0)
    parts, joints = {}, {}
    body_mats = {}
    head_tex_node = None

    def body_mat_for(tex):
        if tex not in body_mats:
            body_mats[tex] = body_material(f"{name}_{tex[:-4]}", os.path.join(avatar_dir, tex))
        return body_mats[tex]

    order = sorted(data["parts"], key=lambda k: data["parts"][k]["parent"] is not None)
    for pname in order:
        p = data["parts"][pname]
        if p["texture"] == "body.png" or p["texture"].startswith("limb_"):
            mat = body_mat_for(p["texture"])
        else:
            fpath = os.path.join(avatar_dir, p["texture"])
            if face_override:
                cand = os.path.join(story_kit_root, "assets", "generated", "faces", f"{face_override}.png")
                if not os.path.exists(cand):
                    cand = os.path.join(story_kit_root, "assets", "generated", "faces_classic", f"{face_override}.png")
                if os.path.exists(cand):
                    fpath = cand
            mat = head_material(f"{name}_head", fpath, p["color"])
            head_tex_node = next((n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE"), None)

        joint = _empty(f"{name}_{pname}_joint", col)
        ob = make_mesh(f"{name}_{pname}", p, mat, col)
        if p["parent"] is None:
            joint.parent = root
            joint.location = conv(p["center"]) + Vector((0, 0, 3.0))
            ob.parent = joint
        else:
            joint.parent = parts[p["parent"]]
            joint.location = conv(p["pivot"])
            ob.parent = joint
            ob.location = conv(p["center"]) - conv(p["pivot"])
        parts[pname], joints[pname] = ob, joint

    for a in data.get("accessories", []):
        tex = os.path.join(avatar_dir, a["texture"]) if a.get("texture") else None
        mat = accessory_material(f"{name}_acc_{a['id']}", tex, a.get("tint", [1, 1, 1]))
        ob = make_mesh(f"{name}_{a['name']}", a, mat, col)
        ob.parent = parts[a["part"]]
        if a.get("offset"):
            ob.location = conv(a["offset"])

    return {"root": root, "joints": joints, "parts": parts, "face_tex_node": head_tex_node}


def set_pose(rig, pose_dict):
    """Apply Euler degree rotations {joint_name: (rx, ry, rz)} to an imported R6 rig."""
    for jname, deg in pose_dict.items():
        if jname in rig["joints"]:
            rx, ry, rz = deg
            rig["joints"][jname].rotation_mode = "XZY"
            rig["joints"][jname].rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz))


def place_avatar(rig, pos, yaw_deg=0.0, scale=1.0):
    """Place avatar feet at pos=(x, y, z) facing yaw_deg around Z (0 = facing +Y)."""
    rig["root"].location = Vector(pos)
    rig["root"].rotation_euler = (0.0, 0.0, math.radians(yaw_deg))
    rig["root"].scale = (scale, scale, scale)
