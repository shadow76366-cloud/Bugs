"""Reusable colourful, detailed Town Square builder for Blender (EEVEE).

Matches studio/STYLE.md:
- Warm golden sun key with soft shadows
- Cool blue-violet ambient fill + blue sky gradient + puffy white clouds
- Textured cobblestone plaza (CC0 ambientCG textures from story-kit when present)
- Detailed Town Hall with clock tower, flanking pastel/brick shops with striped awnings
- Central fountain, wooden benches, flower planters, layered blocky trees,
  warm streetlamps, festive bunting flags, and a Town Law signboard.
"""
import math
import os
import random

import bpy
from mathutils import Vector


def hex_to_lin(h):
    h = h.lstrip("#")
    srgb = [int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in srgb)


def get_mat(name, color_hex, roughness=0.65, metallic=0.0, emission=None, emission_strength=1.0, alpha=1.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    col = hex_to_lin(color_hex)
    bsdf.inputs["Base Color"].default_value = (col[0], col[1], col[2], 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission:
        ecol = hex_to_lin(emission)
        bsdf.inputs["Emission Color"].default_value = (ecol[0], ecol[1], ecol[2], 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
        mat.blend_method = "BLEND"
    return mat


def get_textured_mat(name, tex_path, tint_hex="#ffffff", scale=1.0, roughness=0.82):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    if not tex_path or not os.path.exists(tex_path):
        return get_mat(name, tint_hex, roughness=roughness)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = roughness

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    img = nt.nodes.new("ShaderNodeTexImage")
    img.image = bpy.data.images.load(tex_path, check_existing=True)

    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs[0].default_value = 0.72
    tcol = hex_to_lin(tint_hex)
    mul.inputs[7].default_value = (tcol[0], tcol[1], tcol[2], 1.0)

    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], img.inputs["Vector"])
    nt.links.new(img.outputs["Color"], mul.inputs[6])
    nt.links.new(mul.outputs[2], bsdf.inputs["Base Color"])
    return mat


def add_box(col, name, pos, size, mat, yaw_deg=0.0):
    """Add a box whose BOTTOM center sits at pos=(x, y, z)."""
    sx, sy, sz = size
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(pos[0], pos[1], pos[2] + sz * 0.5))
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = (sx, sy, sz)
    ob.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))
    ob.data.materials.append(mat)
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    col.objects.link(ob)
    return ob


def add_cyl(col, name, pos, radius, height, mat, verts=16):
    """Add a cylinder whose BOTTOM center sits at pos=(x, y, z)."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=height,
                                        location=(pos[0], pos[1], pos[2] + height * 0.5))
    ob = bpy.context.active_object
    ob.name = name
    ob.data.materials.append(mat)
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    col.objects.link(ob)
    return ob


def add_text_sign(col, name, text_str, pos, size, mat, rot_euler=(math.pi / 2, 0.0, 0.0)):
    bpy.ops.object.text_add(location=pos)
    ob = bpy.context.active_object
    ob.name = name
    ob.data.body = text_str
    ob.data.align_x = "CENTER"
    ob.data.align_y = "CENTER"
    ob.data.size = size
    ob.data.extrude = 0.04
    ob.rotation_euler = rot_euler
    ob.data.materials.append(mat)
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    col.objects.link(ob)
    return ob


def build_tree(col, name, pos, scale=1.0, tint_idx=0):
    x, y, z = pos
    trunk_mat = get_mat("wood_trunk", "#6e472b", roughness=0.9)
    leaf_colors = ["#4caf50", "#5ec44f", "#3e9b47", "#76c947"]
    leaf_mat = get_mat(f"leaf_{tint_idx}", leaf_colors[tint_idx % len(leaf_colors)], roughness=0.78)
    add_box(col, f"{name}_trunk", (x, y, z), (1.1 * scale, 1.1 * scale, 4.2 * scale), trunk_mat)
    add_box(col, f"{name}_c1", (x, y, z + 3.8 * scale), (4.6 * scale, 4.6 * scale, 2.8 * scale), leaf_mat)
    add_box(col, f"{name}_c2", (x + 0.3 * scale, y - 0.2 * scale, z + 6.0 * scale), (3.4 * scale, 3.4 * scale, 2.2 * scale), leaf_mat)
    add_box(col, f"{name}_c3", (x - 0.1 * scale, y + 0.1 * scale, z + 7.8 * scale), (2.0 * scale, 2.0 * scale, 1.4 * scale), leaf_mat)


def build_bench(col, name, pos, yaw_deg=0.0):
    x, y, z = pos
    wood = get_mat("bench_wood", "#9c6239", roughness=0.72)
    iron = get_mat("bench_iron", "#2e3540", roughness=0.45, metallic=0.6)
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def off(lx, ly, lz):
        return (x + lx * ca - ly * sa, y + lx * sa + ly * ca, z + lz)

    add_box(col, f"{name}_seat", off(0, 0, 1.3), (5.0, 1.7, 0.35), wood, yaw_deg)
    add_box(col, f"{name}_back", off(0, -0.7, 2.0), (5.0, 0.3, 1.4), wood, yaw_deg)
    for lx in (-2.0, 2.0):
        add_box(col, f"{name}_leg_{lx}", off(lx, 0, 0), (0.35, 1.6, 1.3), iron, yaw_deg)
        add_box(col, f"{name}_arm_{lx}", off(lx, 0.05, 1.65), (0.32, 1.5, 0.25), iron, yaw_deg)


def build_lamp(col, name, pos):
    x, y, z = pos
    iron = get_mat("lamp_iron", "#29303b", roughness=0.42, metallic=0.7)
    glow = get_mat("lamp_glow", "#fff0be", roughness=0.2, emission="#ffd77a", emission_strength=3.5)
    add_cyl(col, f"{name}_base", (x, y, z), 0.55, 0.9, iron, 8)
    add_cyl(col, f"{name}_pole", (x, y, z + 0.9), 0.2, 8.2, iron, 8)
    add_box(col, f"{name}_head", (x, y, z + 9.0), (1.15, 1.15, 1.45), glow)
    add_box(col, f"{name}_cap", (x, y, z + 10.45), (1.55, 1.55, 0.4), iron)


def build_planter(col, name, pos, size=(4.2, 2.0), flower_colors=("#ff5c8a", "#ffd166", "#7bdff2")):
    x, y, z = pos
    sx, sy = size
    stone = get_mat("planter_stone", "#d9d2c5", roughness=0.8)
    soil = get_mat("planter_soil", "#5c3d2e", roughness=0.95)
    bush = get_mat("planter_bush", "#4ba84f", roughness=0.8)
    add_box(col, f"{name}_box", (x, y, z), (sx, sy, 1.1), stone)
    add_box(col, f"{name}_soil", (x, y, z + 1.05), (sx - 0.5, sy - 0.5, 0.15), soil)
    n = max(2, int(sx // 1.4))
    for i in range(n):
        fx = x - (sx * 0.34) + (sx * 0.68) * (i / max(1, n - 1))
        fy = y + (0.2 if i % 2 == 0 else -0.2)
        add_box(col, f"{name}_leaf_{i}", (fx, fy, z + 1.15), (0.95, 0.95, 0.65), bush)
        fmat = get_mat(f"flower_{flower_colors[i % len(flower_colors)]}", flower_colors[i % len(flower_colors)], roughness=0.5)
        add_box(col, f"{name}_fl_{i}", (fx, fy, z + 1.8), (0.55, 0.55, 0.45), fmat)


def build_shop(col, name, pos, width, depth, height, wall_hex, trim_hex, awning_hex, yaw_deg=0.0):
    x, y, z = pos
    wall = get_mat(f"wall_{wall_hex}", wall_hex, roughness=0.75)
    trim = get_mat(f"trim_{trim_hex}", trim_hex, roughness=0.6)
    awn = get_mat(f"awn_{awning_hex}", awning_hex, roughness=0.6)
    awn_w = get_mat("awn_white", "#fff8ec", roughness=0.6)
    glass = get_mat("shop_glass", "#a9def9", roughness=0.12, emission="#ffefc2", emission_strength=0.45)
    door_mat = get_mat("shop_door", "#6c462f", roughness=0.6)

    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def off(lx, ly, lz):
        return (x + lx * ca - ly * sa, y + lx * sa + ly * ca, z + lz)

    # Main body
    add_box(col, f"{name}_body", off(0, 0, 0), (width, depth, height), wall, yaw_deg)
    # Roof cornice
    add_box(col, f"{name}_cornice", off(0, 0, height), (width + 1.0, depth + 1.0, 1.0), trim, yaw_deg)
    add_box(col, f"{name}_parapet", off(0, 0, height + 1.0), (width + 0.2, depth + 0.2, 1.2), wall, yaw_deg)
    # Door & ground-floor windows on local -Y front face
    fy = -depth * 0.5
    add_box(col, f"{name}_door", off(0, fy - 0.15, 0), (3.0, 0.4, 5.2), door_mat, yaw_deg)
    add_box(col, f"{name}_door_win", off(0, fy - 0.36, 2.5), (1.8, 0.12, 1.9), glass, yaw_deg)
    for wx in (-width * 0.31, width * 0.31):
        add_box(col, f"{name}_wframe_{wx}", off(wx, fy - 0.14, 1.6), (3.6, 0.35, 3.8), trim, yaw_deg)
        add_box(col, f"{name}_wglass_{wx}", off(wx, fy - 0.34, 2.0), (3.0, 0.12, 3.0), glass, yaw_deg)
        # Upper floor windows
        add_box(col, f"{name}_uwframe_{wx}", off(wx, fy - 0.14, 8.2), (2.9, 0.35, 3.6), trim, yaw_deg)
        add_box(col, f"{name}_uwglass_{wx}", off(wx, fy - 0.34, 8.55), (2.3, 0.12, 2.9), glass, yaw_deg)
    add_box(col, f"{name}_uwframe_c", off(0, fy - 0.14, 8.2), (2.9, 0.35, 3.6), trim, yaw_deg)
    add_box(col, f"{name}_uwglass_c", off(0, fy - 0.34, 8.55), (2.3, 0.12, 2.9), glass, yaw_deg)

    # Striped awning
    stripes = max(4, int(width // 1.8))
    sw = (width - 0.6) / stripes
    for i in range(stripes):
        sx = -(width - 0.6) * 0.5 + (i + 0.5) * sw
        smat = awn if i % 2 == 0 else awn_w
        add_box(col, f"{name}_awn_{i}", off(sx, fy - 1.35, 5.8), (sw, 2.6, 0.65), smat, yaw_deg)


def build_town_hall(col, pos=(0, 34, 0)):
    x, y, z = pos
    brick = get_mat("hall_brick", "#c9624c", roughness=0.78)
    cream = get_mat("hall_cream", "#f5ebd8", roughness=0.65)
    roof = get_mat("hall_roof", "#3a506b", roughness=0.58)
    gold = get_mat("hall_gold", "#f2c14e", roughness=0.28, metallic=0.75)
    door = get_mat("hall_door", "#4a2f1d", roughness=0.58)
    glass = get_mat("hall_glass", "#ffeec0", roughness=0.15, emission="#ffe6a8", emission_strength=0.7)

    # Steps & base
    add_box(col, "hall_step1", (x, y - 8.5, z), (18, 3.5, 0.7), cream)
    add_box(col, "hall_step2", (x, y - 7.8, z + 0.7), (16, 2.2, 0.7), cream)
    # Main building
    add_box(col, "hall_body", (x, y, z), (34, 15, 16), brick)
    add_box(col, "hall_cornice", (x, y, z + 16), (36, 17, 1.4), cream)
    add_box(col, "hall_roof", (x, y, z + 17.4), (33, 14, 3.6), roof)
    # Pillars
    for px in (-6.5, -2.5, 2.5, 6.5):
        add_cyl(col, f"hall_col_{px}", (x + px, y - 8.1, z + 1.4), 0.7, 12.2, cream, 12)
    add_box(col, "hall_portico", (x, y - 8.1, z + 13.6), (17.5, 3.4, 1.8), cream)
    # Doors
    add_box(col, "hall_door", (x, y - 7.6, z + 1.4), (5.0, 0.5, 6.5), door)
    # Side windows
    for wx in (-12.5, -9.2, 9.2, 12.5):
        for wz in (3.0, 9.2):
            add_box(col, f"hall_wf_{wx}_{wz}", (x + wx, y - 7.6, z + wz), (2.7, 0.4, 3.8), cream)
            add_box(col, f"hall_wg_{wx}_{wz}", (x + wx, y - 7.82, z + wz + 0.35), (2.1, 0.12, 3.1), glass)
    # Clock tower
    add_box(col, "hall_tower", (x, y - 1.5, z + 18), (9.5, 9.5, 14.0), cream)
    add_box(col, "hall_tower_trim", (x, y - 1.5, z + 32), (10.8, 10.8, 1.2), cream)
    add_box(col, "hall_tower_roof", (x, y - 1.5, z + 33.2), (8.2, 8.2, 4.2), roof)
    add_cyl(col, "hall_spire", (x, y - 1.5, z + 37.4), 0.35, 3.8, gold, 8)
    # Clock face (centered accurately at z + 23.2 so it fits cleanly inside 9:16 frame)
    cz = z + 23.2
    dark = get_mat("clock_hand", "#1f242c", 0.4)
    add_cyl(col, "hall_clock_rim", (x, y - 6.35, cz), 2.85, 0.45, gold, 28)
    bpy.data.objects["hall_clock_rim"].location = (x, y - 6.35, cz)
    bpy.data.objects["hall_clock_rim"].rotation_euler = (math.pi / 2, 0, 0)
    add_cyl(col, "hall_clock_face", (x, y - 6.55, cz), 2.4, 0.25, get_mat("clock_white", "#fffdf7", 0.3), 28)
    bpy.data.objects["hall_clock_face"].location = (x, y - 6.55, cz)
    bpy.data.objects["hall_clock_face"].rotation_euler = (math.pi / 2, 0, 0)
    # 12 / 3 / 6 / 9 hour tick marks
    for ang_deg in range(0, 360, 30):
        rad_t = math.radians(ang_deg)
        tx = x + math.sin(rad_t) * 1.92
        tz = cz + math.cos(rad_t) * 1.92
        tick_s = (0.2, 0.14, 0.44) if ang_deg % 90 == 0 else (0.12, 0.12, 0.24)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(tx, y - 6.68, tz))
        tk = bpy.context.active_object
        tk.name = f"hall_tick_{ang_deg}"
        tk.scale = tick_s
        tk.rotation_euler = (0.0, rad_t, 0.0)
        tk.data.materials.append(dark)
        for c in list(tk.users_collection):
            c.objects.unlink(tk)
        col.objects.link(tk)
    # Center pin & clock hands (pointing to ~10:10)
    add_cyl(col, "hall_clock_pin", (x, y - 6.72, cz), 0.22, 0.22, dark, 12)
    bpy.data.objects["hall_clock_pin"].location = (x, y - 6.72, cz)
    bpy.data.objects["hall_clock_pin"].rotation_euler = (math.pi / 2, 0, 0)
    # Hour hand
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(x - 0.38, y - 6.76, cz + 0.38))
    hh = bpy.context.active_object
    hh.name = "hall_hand_h"
    hh.scale = (0.24, 0.12, 1.25)
    hh.rotation_euler = (0.0, math.radians(-45), 0.0)
    hh.data.materials.append(dark)
    for c in list(hh.users_collection):
        c.objects.unlink(hh)
    col.objects.link(hh)
    # Minute hand
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(x + 0.56, y - 6.78, cz + 0.42))
    hm = bpy.context.active_object
    hm.name = "hall_hand_m"
    hm.scale = (0.18, 0.12, 1.65)
    hm.rotation_euler = (0.0, math.radians(52), 0.0)
    hm.data.materials.append(dark)
    for c in list(hm.users_collection):
        c.objects.unlink(hm)
    col.objects.link(hm)
    # Sign
    add_text_sign(col, "hall_sign", "TOWN HALL", (x, y - 9.95, z + 14.5), 1.35,
                  get_mat("hall_sign_mat", "#2b2d42", 0.5))


def build_fountain(col, pos=(0, 12, 0)):
    x, y, z = pos
    stone = get_mat("fount_stone", "#e5dfd3", roughness=0.72)
    water = get_mat("fount_water", "#4ecdc4", roughness=0.08, emission="#7ee8e0", emission_strength=0.18)
    add_cyl(col, "fount_rim", (x, y, z), 5.2, 1.35, stone, 16)
    add_cyl(col, "fount_pool", (x, y, z + 0.85), 4.5, 0.55, water, 16)
    add_cyl(col, "fount_ped", (x, y, z + 0.8), 1.1, 3.2, stone, 12)
    add_cyl(col, "fount_bowl", (x, y, z + 3.6), 2.5, 0.7, stone, 16)
    add_cyl(col, "fount_water2", (x, y, z + 4.0), 2.1, 0.35, water, 16)
    add_cyl(col, "fount_top", (x, y, z + 4.1), 0.5, 1.7, stone, 12)


def build_bunting(col, p1, p2, sag=1.6, count=11):
    colors = ["#ff595e", "#ffca3a", "#1982c4", "#8ac926", "#ff924c"]
    cord = get_mat("bunting_cord", "#3d3d3d", roughness=0.8)
    v1, v2 = Vector(p1), Vector(p2)
    yaw = math.degrees(math.atan2(v2.y - v1.y, v2.x - v1.x))
    # Draw connecting rope segments
    segs = max(12, count)
    for i in range(segs):
        t0, t1 = i / segs, (i + 1) / segs
        a = v1.lerp(v2, t0)
        b = v1.lerp(v2, t1)
        a.z -= sag * 4.0 * t0 * (1.0 - t0)
        b.z -= sag * 4.0 * t1 * (1.0 - t1)
        mid = (a + b) * 0.5
        length = (b - a).length
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=mid)
        ob = bpy.context.active_object
        ob.name = f"bunt_cord_{p1[1]:.0f}_{i}"
        ob.scale = (length + 0.08, 0.08, 0.08)
        ob.rotation_euler = (b - a).to_track_quat("X", "Z").to_euler()
        ob.data.materials.append(cord)
        for c in list(ob.users_collection):
            c.objects.unlink(ob)
        col.objects.link(ob)

    # Small pennant flags hanging below the cord
    for i in range(count):
        t = (i + 0.5) / count
        pt = v1.lerp(v2, t)
        pt.z -= sag * 4.0 * t * (1.0 - t)
        mat = get_mat(f"flag_{i % len(colors)}", colors[i % len(colors)], roughness=0.55)
        add_box(col, f"bunt_{p1[1]:.0f}_{i}", (pt.x, pt.y, pt.z - 0.72), (0.72, 0.1, 0.72), mat, yaw_deg=yaw)


def build_law_board(col, pos=(-3.6, 10.6, 0), yaw_deg=10.0):
    x, y, z = pos
    wood = get_mat("board_wood", "#7f5539", roughness=0.78)
    paper = get_mat("board_paper", "#fff5db", roughness=0.85)
    red = get_mat("board_red", "#c1121f", roughness=0.5)
    ink = get_mat("board_ink", "#22223b", 0.5)
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def off(lx, ly, lz):
        return (x + lx * ca - ly * sa, y + lx * sa + ly * ca, z + lz)

    # Tall sturdy posts elevating the sign clear above character shoulders
    add_box(col, "law_post_l", off(-3.1, 0, 0), (0.45, 0.45, 10.4), wood, yaw_deg)
    add_box(col, "law_post_r", off(3.1, 0, 0), (0.45, 0.45, 10.4), wood, yaw_deg)
    add_box(col, "law_frame", off(0, 0, 6.9), (7.2, 0.5, 3.9), wood, yaw_deg)
    add_box(col, "law_paper", off(0, -0.26, 7.25), (6.5, 0.12, 3.2), paper, yaw_deg)
    add_text_sign(col, "law_t1", "TOWN LAW:", off(0, -0.36, 9.65), 0.85, red, (math.pi / 2, 0, rad))
    add_text_sign(col, "law_t2", "3 DATES BY 18", off(0, -0.36, 8.2), 0.82, ink, (math.pi / 2, 0, rad))


def setup_day_lighting_and_world(scene):
    # Sky gradient world
    world = bpy.data.worlds.new("TownDayWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.72

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (*hex_to_lin("#cfe9fa"), 1.0)
    ramp.color_ramp.elements[1].position = 0.55
    ramp.color_ramp.elements[1].color = (*hex_to_lin("#4a90e2"), 1.0)
    e_mid = ramp.color_ramp.elements.new(0.18)
    e_mid.color = (*hex_to_lin("#8ec5f5"), 1.0)

    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Warm golden sun with soft shadows
    sun_data = bpy.data.lights.new("WarmSun", type="SUN")
    sun_data.energy = 3.2
    sun_data.color = hex_to_lin("#fff1d6")
    sun_data.angle = math.radians(3.2)  # soft shadow penumbra
    sun_obj = bpy.data.objects.new("WarmSun", sun_data)
    scene.collection.objects.link(sun_obj)
    sun_obj.rotation_euler = (math.radians(44), math.radians(12), math.radians(-34))

    # Cool blue-violet sky bounce fill (no shadows)
    fill_data = bpy.data.lights.new("CoolFill", type="AREA")
    fill_data.energy = 120.0
    fill_data.color = hex_to_lin("#b7c4ff")
    fill_data.size = 24.0
    fill_data.use_shadow = False
    fill_obj = bpy.data.objects.new("CoolFill", fill_data)
    scene.collection.objects.link(fill_obj)
    fill_obj.location = (12.0, -14.0, 14.0)
    direction = Vector((0, 4, 3)) - fill_obj.location
    fill_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

    # Compositor: subtle bloom + warm vivid grade + gentle distance haze
    scene.use_nodes = True
    scene.view_layers[0].use_pass_mist = True
    world.mist_settings.start = 38.0
    world.mist_settings.depth = 110.0
    world.mist_settings.falloff = "QUADRATIC"

    cnt = scene.node_tree
    cnt.nodes.clear()
    rl = cnt.nodes.new("CompositorNodeRLayers")
    glare = cnt.nodes.new("CompositorNodeGlare")
    glare.glare_type = "FOG_GLOW"
    glare.quality = "HIGH"
    glare.threshold = 0.92
    glare.size = 6
    glare.mix = -0.72  # subtle glow

    # Distance haze blend
    mix_haze = cnt.nodes.new("CompositorNodeMixRGB")
    mix_haze.blend_type = "MIX"
    mix_haze.inputs[2].default_value = (*hex_to_lin("#d2e8f6"), 1.0)
    math_haze = cnt.nodes.new("CompositorNodeMath")
    math_haze.operation = "MULTIPLY"
    math_haze.inputs[1].default_value = 0.42

    hsv = cnt.nodes.new("CompositorNodeHueSat")
    hsv.inputs["Saturation"].default_value = 1.12
    hsv.inputs["Value"].default_value = 1.03

    cb = cnt.nodes.new("CompositorNodeBrightContrast")
    cb.inputs["Contrast"].default_value = 5.0

    comp = cnt.nodes.new("CompositorNodeComposite")
    cnt.links.new(rl.outputs["Mist"], math_haze.inputs[0])
    cnt.links.new(math_haze.outputs["Value"], mix_haze.inputs["Fac"])
    cnt.links.new(rl.outputs["Image"], mix_haze.inputs[1])
    cnt.links.new(mix_haze.outputs["Image"], glare.inputs["Image"])
    cnt.links.new(glare.outputs["Image"], hsv.inputs["Image"])
    cnt.links.new(hsv.outputs["Image"], cb.inputs["Image"])
    cnt.links.new(cb.outputs["Image"], comp.inputs["Image"])


def build_town_square(story_kit_root=None):
    """Build the full town square scene in a dedicated collection."""
    col = bpy.data.collections.new("TownSquare")
    bpy.context.scene.collection.children.link(col)

    tex_dir = os.path.join(story_kit_root, "assets", "textures") if story_kit_root else ""
    concrete_tex = os.path.join(tex_dir, "concrete_col.jpg")
    grass_tex = os.path.join(tex_dir, "grass_col.jpg")

    mortar_mat = get_mat("cobble_mortar", "#b89574", roughness=0.92)
    grass_mat = get_textured_mat("grass_mat", grass_tex, "#6ac458", scale=0.12, roughness=0.88)

    # Ground plaza mortar bed & green lawn surround
    add_box(col, "ground_grass", (0, 15, -0.35), (220, 220, 0.3), grass_mat)
    add_box(col, "ground_plaza", (0, 14, -0.05), (42, 52, 0.08), mortar_mat)

    # Warm colourful cobblestone pavers (grouped into 6 meshes for fast Blender sync)
    cobble_hex = ["#f0c99e", "#e5a37b", "#f4ddb8", "#df8f7a", "#ebcb7e", "#dfb1a2"]
    cobble_mats = [get_mat(f"cobble_{i}", h, roughness=0.72) for i, h in enumerate(cobble_hex)]
    buckets = {i: ([], []) for i in range(len(cobble_hex))}  # (verts, faces)
    rng = random.Random(42)
    row_w, row_h, gap, z0, z1 = 2.0, 1.45, 0.14, 0.0, 0.06
    for r, y in enumerate(range(-6, 30, 1)):
        yy = -6.0 + r * row_h
        if yy > 34.0:
            break
        offset = (row_w * 0.5) if (r % 2 == 1) else 0.0
        for c_idx in range(-9, 10):
            xx = c_idx * row_w + offset
            if abs(xx) > 19.0:
                continue
            ci = rng.randrange(len(cobble_hex))
            vs, fs = buckets[ci]
            base = len(vs)
            x0, x1 = xx - row_w * 0.5 + gap * 0.5, xx + row_w * 0.5 - gap * 0.5
            y0, y1 = yy - row_h * 0.5 + gap * 0.5, yy + row_h * 0.5 - gap * 0.5
            zt = z1 + rng.uniform(-0.008, 0.012)
            vs.extend([
                (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                (x0, y0, zt), (x1, y0, zt), (x1, y1, zt), (x0, y1, zt),
            ])
            fs.extend([
                (base+4, base+5, base+6, base+7),
                (base+0, base+1, base+5, base+4),
                (base+1, base+2, base+6, base+5),
                (base+2, base+3, base+7, base+6),
                (base+3, base+0, base+4, base+7),
            ])
    for ci, (vs, fs) in buckets.items():
        if not vs:
            continue
        me = bpy.data.meshes.new(f"cobbles_{ci}")
        me.from_pydata(vs, [], fs)
        me.update()
        me.materials.append(cobble_mats[ci])
        ob = bpy.data.objects.new(f"cobbles_{ci}", me)
        col.objects.link(ob)

    # Centerpiece Town Hall
    build_town_hall(col, (0, 34, 0))

    # Flanking colourful shops (facing into the square)
    build_shop(col, "shop_bakery", (-21, 16, 0), 16, 12, 13, "#f4a261", "#fff4e0", "#e76f51", yaw_deg=-90)
    build_shop(col, "shop_cafe", (-21, -2, 0), 14, 12, 12, "#7bdff2", "#ffffff", "#2a9d8f", yaw_deg=-90)
    build_shop(col, "shop_books", (21, 16, 0), 16, 12, 13, "#f6d55c", "#fff9e6", "#d95d39", yaw_deg=90)
    build_shop(col, "shop_flowers", (21, -2, 0), 14, 12, 12, "#d8b4f8", "#ffffff", "#ff6b9d", yaw_deg=90)

    # Central fountain
    build_fountain(col, (0, 14.5, 0))

    # Law notice board (centered & elevated so the whole sign reads cleanly)
    build_law_board(col, (-0.35, 10.6, 0), yaw_deg=4)

    # Benches
    build_bench(col, "bench_l", (-9.5, 16.5, 0), yaw_deg=-55)
    build_bench(col, "bench_r", (9.5, 16.5, 0), yaw_deg=55)
    build_bench(col, "bench_front_r", (7.8, 7.2, 0), yaw_deg=-150)

    # Streetlamps
    for lx, ly in ((-13.0, 4.0), (13.0, 4.0), (-13.0, 23.0), (13.0, 23.0)):
        build_lamp(col, f"lamp_{lx}_{ly}", (lx, ly, 0))

    # Planters
    build_planter(col, "planter_l", (-12.5, 11.5, 0), (3.8, 1.9))
    build_planter(col, "planter_r", (12.5, 11.5, 0), (3.8, 1.9), ("#ff924c", "#ff595e", "#ffca3a"))
    build_planter(col, "planter_hall_l", (-12.0, 25.0, 0), (4.6, 2.0))
    build_planter(col, "planter_hall_r", (12.0, 25.0, 0), (4.6, 2.0))

    # Layered blocky trees framing the skyline
    for i, (tx, ty, sc) in enumerate([
        (-16.5, 29.0, 1.15), (16.5, 29.0, 1.2),
        (-24.0, 28.0, 1.35), (24.0, 28.0, 1.3),
        (-14.5, 39.0, 1.4), (14.5, 39.0, 1.35),
        (-11.0, -5.0, 1.0), (12.0, -4.5, 1.1),
    ]):
        build_tree(col, f"tree_{i}", (tx, ty, 0), scale=sc, tint_idx=i)

    # Festive bunting overhead across the sides of the square (keeps Town Hall sign clear)
    build_bunting(col, (-15.0, 10.5, 13.8), (15.0, 10.5, 13.8), sag=1.2, count=13)
    build_bunting(col, (-15.0, 22.5, 18.2), (15.0, 22.5, 18.2), sag=0.9, count=13)

    # Puffy blocky clouds high in the sky
    cloud_mat = get_mat("cloud_white", "#ffffff", roughness=0.9, emission="#ffffff", emission_strength=0.25)
    for i, (cx, cy, cz, cs) in enumerate([
        (-24, 62, 34, 1.4), (8, 72, 38, 1.8), (28, 60, 32, 1.2), (-6, 56, 42, 1.1),
    ]):
        add_box(col, f"cloud_{i}a", (cx, cy, cz), (10 * cs, 5 * cs, 2.6 * cs), cloud_mat)
        add_box(col, f"cloud_{i}b", (cx + 1.5 * cs, cy, cz + 2.0 * cs), (5.5 * cs, 4 * cs, 2.0 * cs), cloud_mat)

    return col
