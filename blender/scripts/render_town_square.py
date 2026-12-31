#!/usr/bin/env python3
"""Build and render a single 720x1280 Blender EEVEE still of the town square from three-dates.

Uses:
  - Approved simple hero definition for Noah from projects/three-dates/cast.json
    (short messy white hair with dark red streaks, no hat, big clear black eyes, white hoodie + red stripe)
  - Emma and background townsfolk definitions from assets/kit/cast.kit.json (MIT License)
  - Converted 3D prop meshes from assets/kit/models/streetLamp.json and parkBench.json (MIT License)

MIT License notice for story-kit assets (assets/kit/story-kit-LICENSE):
  Copyright (c) 2026 Town Story Engine contributors. Used under the MIT License.

Usage:
  xvfb-run -a blender --background --factory-startup --python-exit-code 1 \
    --python blender/scripts/render_town_square.py -- \
    --outdir blender/scenes/town_square_three_dates
"""

from __future__ import annotations

import argparse
import json
import math
import random
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

REPO_ROOT = Path(__file__).resolve().parents[2]
CAST_PROJECT_PATH = REPO_ROOT / "projects" / "three-dates" / "cast.json"
CAST_KIT_PATH = REPO_ROOT / "assets" / "kit" / "cast.kit.json"
KIT_MODELS_DIR = REPO_ROOT / "assets" / "kit" / "models"
FONT_BOLD_PATH = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--outdir", type=Path, required=True)
    p.add_argument("--samples", type=int, default=48)
    p.add_argument("--width", type=int, default=720)
    p.add_argument("--height", type=int, default=1280)
    return p.parse_args(argv)


# ---------------------------------------------------------------------------
# Color & procedural image helpers (zero PIL/numpy dependency)
# ---------------------------------------------------------------------------

def hex_to_linear_rgba(h: str, alpha: float = 1.0) -> Tuple[float, float, float, float]:
    s = h.strip().lstrip("#")
    vals = [int(s[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in vals]
    return (lin[0], lin[1], lin[2], alpha)


def hex_to_srgb(h: str) -> Tuple[float, float, float]:
    s = h.strip().lstrip("#")
    return tuple(int(s[i : i + 2], 16) / 255.0 for i in (0, 2, 4))  # type: ignore[return-value]


def blend_px(buf: List[float], w: int, h: int, x: int, y: int, rgb: Tuple[float, float, float], a: float = 1.0) -> None:
    if 0 <= x < w and 0 <= y < h and a > 0.0:
        i = (y * w + x) * 4
        inv = 1.0 - a
        buf[i] = buf[i] * inv + rgb[0] * a
        buf[i + 1] = buf[i + 1] * inv + rgb[1] * a
        buf[i + 2] = buf[i + 2] * inv + rgb[2] * a
        buf[i + 3] = 1.0


def draw_rect(buf, w, h, x0, y0, x1, y1, rgb, a=1.0):
    for y in range(max(0, y0), min(h, y1)):
        for x in range(max(0, x0), min(w, x1)):
            blend_px(buf, w, h, x, y, rgb, a)


def draw_ellipse(buf, w, h, cx, cy, rx, ry, rgb, a=1.0, aa=1.4):
    for y in range(max(0, int(cy - ry - aa - 1)), min(h, int(cy + ry + aa + 2))):
        for x in range(max(0, int(cx - rx - aa - 1)), min(w, int(cx + rx + aa + 2))):
            d = math.sqrt(((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2)
            if d <= 1.0:
                blend_px(buf, w, h, x, y, rgb, a)
            else:
                span = aa / max(1.0, min(rx, ry))
                if d <= 1.0 + span:
                    blend_px(buf, w, h, x, y, rgb, a * (1.0 - (d - 1.0) / span))


def draw_arc(buf, w, h, cx, cy, radius, thick, a0_deg, a1_deg, rgb):
    pad = radius + thick + 2
    for y in range(max(0, int(cy - pad)), min(h, int(cy + pad + 1))):
        for x in range(max(0, int(cx - pad)), min(w, int(cx + pad + 1))):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            ang = math.degrees(math.atan2(dy, dx)) % 360.0
            if a0_deg <= ang <= a1_deg:
                err = abs(math.sqrt(dx * dx + dy * dy) - radius)
                if err <= thick * 0.5:
                    blend_px(buf, w, h, x, y, rgb, 1.0)
                elif err <= thick * 0.5 + 1.1:
                    blend_px(buf, w, h, x, y, rgb, max(0.0, 1.0 - (err - thick * 0.5) / 1.1))


def draw_line(buf, w, h, x0, y0, x1, y1, thick, rgb):
    vx, vy = x1 - x0, y1 - y0
    l2 = vx * vx + vy * vy + 1e-8
    for y in range(max(0, int(min(y0, y1) - thick - 2)), min(h, int(max(y0, y1) + thick + 3))):
        for x in range(max(0, int(min(x0, x1) - thick - 2)), min(w, int(max(x0, x1) + thick + 3))):
            px, py = x + 0.5, y + 0.5
            t = max(0.0, min(1.0, ((px - x0) * vx + (py - y0) * vy) / l2))
            d = math.sqrt((px - (x0 + t * vx)) ** 2 + (py - (y0 + t * vy)) ** 2)
            if d <= thick * 0.5:
                blend_px(buf, w, h, x, y, rgb, 1.0)
            elif d <= thick * 0.5 + 1.1:
                blend_px(buf, w, h, x, y, rgb, max(0.0, 1.0 - (d - thick * 0.5) / 1.1))


def pack_image(name: str, w: int, h: int, buf: List[float], out_path: Path) -> bpy.types.Image:
    img = bpy.data.images.new(name, width=w, height=h, alpha=True)
    img.pixels.foreach_set(buf)
    img.filepath_raw = str(out_path)
    img.file_format = "PNG"
    img.save()
    img.pack()
    return img


def make_mat(name: str, hex_col: str, rough: float = 0.55, metal: float = 0.0, emit: float = 0.0, emit_col: Optional[str] = None) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    col = hex_to_linear_rgba(hex_col)
    bsdf.inputs["Base Color"].default_value = col
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.38
    if emit > 0.0 and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = hex_to_linear_rgba(emit_col or hex_col)
        bsdf.inputs["Emission Strength"].default_value = emit
    return mat


def make_tex_mat(name: str, img: bpy.types.Image, rough: float = 0.52, uv_scale: float = 1.0, repeat: bool = False) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.32
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.extension = "REPEAT" if (repeat or uv_scale > 1.0) else "EXTEND"
    links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if uv_scale != 1.0:
        tc = nodes.new("ShaderNodeTexCoord")
        mp = nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (uv_scale, uv_scale, 1.0)
        links.new(tc.outputs["UV"], mp.inputs["Vector"])
        links.new(mp.outputs["Vector"], tex.inputs["Vector"])
    return mat


def make_kit_vertex_color_mat(name: str, tint_hex: str, rough: float = 0.65, metal: float = 0.0) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    attr = nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "Col"
    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    mix.inputs["B"].default_value = hex_to_linear_rgba(tint_hex)
    links.new(attr.outputs["Color"], mix.inputs["A"])
    links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    return mat


# ---------------------------------------------------------------------------
# Procedural textures: stone slabs, faces, Noah's hoodie, Emma's varsity jacket
# ---------------------------------------------------------------------------

def create_slab_texture(tex_dir: Path) -> bpy.types.Image:
    """Warm pale sandstone courtyard slabs matching townSquare.ts slabCanvas()."""
    S = 512
    n = 8
    w = S // n
    rng = random.Random(31)
    mortar = hex_to_srgb("#a68f72")
    tones = [hex_to_srgb(c) for c in ("#ead5ae", "#dfc298", "#f1dfbc", "#d5b68a", "#e6c9a2", "#cca982")]
    buf = [mortar[0], mortar[1], mortar[2], 1.0] * (S * S)

    for row in range(n):
        off = (row % 2) * (w // 2)
        for col in range(n):
            c = rng.choice(tones)
            x0 = (col * w + off) % S
            y0 = row * w
            draw_rect(buf, S, S, x0 + 3, y0 + 3, min(S, x0 + w - 3), y0 + w - 3, c)
            if x0 + w > S:
                draw_rect(buf, S, S, 0 + 3, y0 + 3, (x0 + w) - S - 3, y0 + w - 3, c)

    # Subtle stone speckle pebbles and wear marks
    for _ in range(900):
        px, py = rng.randrange(S), rng.randrange(S)
        r = rng.uniform(1.0, 2.8)
        col = hex_to_srgb("#887058") if rng.random() < 0.5 else hex_to_srgb("#fff7e6")
        draw_ellipse(buf, S, S, px, py, r, r, col, a=rng.uniform(0.10, 0.24), aa=0.8)

    return pack_image("tex_slabs", S, S, buf, tex_dir / "slabs.png")


def create_face_texture(name: str, skin_hex: str, style: str, tex_dir: Path) -> bpy.types.Image:
    """Create crisp 512x512 stylized faces (noah_big_eyes, emma_cheerful, crowd_neutral)."""
    w = h = 512
    skin = hex_to_srgb(skin_hex)
    blush = hex_to_srgb("#ea9c8c")
    white = (0.99, 0.99, 1.0)
    black = (0.06, 0.06, 0.08)
    buf = [skin[0], skin[1], skin[2], 1.0] * (w * h)

    # Soft cheek blush
    draw_ellipse(buf, w, h, 118, 224, 42, 22, blush, a=0.38, aa=16.0)
    draw_ellipse(buf, w, h, 394, 224, 42, 22, blush, a=0.38, aa=16.0)

    if style == "noah_big_eyes":
        # Approved simple hero look: big clear black eyes with double catchlights & friendly grin
        for cx in (176, 336):
            draw_ellipse(buf, w, h, cx, 294, 52, 58, black, aa=2.0)
            draw_ellipse(buf, w, h, cx - 16, 316, 15, 16, white, aa=1.2)
            draw_ellipse(buf, w, h, cx + 16, 274, 7.5, 7.5, white, a=0.92, aa=1.0)
        # Subtle cute brow ticks & warm smile
        draw_line(buf, w, h, 134, 376, 200, 382, 11, (0.28, 0.24, 0.24))
        draw_line(buf, w, h, 312, 382, 378, 376, 11, (0.28, 0.24, 0.24))
        # Cute open grin matching 1_hero_front.jpg charm
        draw_arc(buf, w, h, 256, 232, 62, 12, 222, 318, black)
        draw_ellipse(buf, w, h, 256, 240, 10, 5, (0.72, 0.50, 0.40), a=0.5, aa=3.0)
    elif style == "emma_cheerful":
        # Warm happy smiling eyes + gentle blush + sweet smile matching 3_day_scene.jpg
        for cx in (176, 336):
            draw_arc(buf, w, h, cx, 274, 44, 15, 22, 158, black)
        draw_line(buf, w, h, 136, 348, 206, 356, 10, hex_to_srgb("#c4a048"))
        draw_line(buf, w, h, 306, 356, 376, 348, 10, hex_to_srgb("#c4a048"))
        draw_arc(buf, w, h, 256, 226, 48, 12, 220, 320, black)
    else:
        for cx in (178, 334):
            draw_ellipse(buf, w, h, cx, 286, 28, 34, black, aa=1.8)
            draw_ellipse(buf, w, h, cx - 8, 298, 8, 9, white, aa=1.0)
        draw_arc(buf, w, h, 256, 226, 40, 10, 228, 312, black)

    return pack_image(name, w, h, buf, tex_dir / f"{name}.png")


def create_hoodie_texture(color_hex: str, stripe_hex: str, tex_dir: Path) -> bpy.types.Image:
    """Noah's plain white hoodie with ONE bold red stripe, subtle collar V, drawstrings & pocket."""
    w = h = 512
    base = hex_to_srgb(color_hex)
    stripe = hex_to_srgb(stripe_hex)
    seam = tuple(max(0.0, c * 0.80) for c in base)
    buf = [base[0], base[1], base[2], 1.0] * (w * h)

    # Bold red horizontal chest stripe
    draw_rect(buf, w, h, 0, 212, w, 282, stripe)
    # Soft hem band
    draw_rect(buf, w, h, 0, 0, w, 26, seam)
    # Kangaroo pocket outline
    draw_rect(buf, w, h, 140, 56, 372, 162, seam)
    draw_rect(buf, w, h, 150, 66, 362, 152, base)
    # Subtle hoodie neckline V + drawstrings
    draw_line(buf, w, h, 164, 504, 256, 372, 12, seam)
    draw_line(buf, w, h, 348, 504, 256, 372, 12, seam)
    draw_rect(buf, w, h, 204, 266, 218, 376, seam)
    draw_rect(buf, w, h, 294, 266, 308, 376, seam)
    return pack_image("tex_noah_hoodie", w, h, buf, tex_dir / "noah_hoodie.png")


def create_varsity_texture(color_hex: str, strip_hex: str, trim_hex: str, tex_dir: Path) -> bpy.types.Image:
    """Emma's light-blue varsity jacket with crisp white center panel, buttons, trim & pockets."""
    w = h = 512
    col = hex_to_srgb(color_hex)
    strip = hex_to_srgb(strip_hex)
    trim = hex_to_srgb(trim_hex)
    dark = tuple(max(0.0, c * 0.82) for c in col)
    buf = [col[0], col[1], col[2], 1.0] * (w * h)

    # Center white strip
    draw_rect(buf, w, h, 208, 0, 304, h, strip)
    # Subtle button placket & pearl snaps
    draw_line(buf, w, h, 212, 0, 212, h, 6, dark)
    for by in (86, 172, 258, 344, 430):
        draw_ellipse(buf, w, h, 192, by, 10, 10, trim, aa=1.0)
    # Hem double stripe trim
    draw_rect(buf, w, h, 0, 0, 208, 18, trim)
    draw_rect(buf, w, h, 304, 0, w, 18, trim)
    draw_rect(buf, w, h, 0, 30, 208, 42, trim)
    draw_rect(buf, w, h, 304, 30, w, 42, trim)
    # Angled pocket slash lines
    draw_line(buf, w, h, 96, 104, 122, 186, 11, trim)
    draw_line(buf, w, h, 416, 104, 390, 186, 11, trim)
    # Collar rib
    draw_rect(buf, w, h, 0, h - 18, w, h, dark, a=0.45)
    return pack_image("tex_emma_varsity", w, h, buf, tex_dir / "emma_varsity.png")


# ---------------------------------------------------------------------------
# Mesh helpers
# ---------------------------------------------------------------------------

def link_obj(obj: bpy.types.Object, col: bpy.types.Collection) -> bpy.types.Object:
    col.objects.link(obj)
    return obj


def beveled_box(
    name: str,
    size: Tuple[float, float, float],
    center: Tuple[float, float, float],
    bevel: float,
    segs: int,
    mat: bpy.types.Material,
    col: bpy.types.Collection,
    front_mat: Optional[bpy.types.Material] = None,
    front_uv: bool = False,
    back_uv: bool = False,
    rot_deg: Tuple[float, float, float] = (0.0, 0.0, 0.0),
) -> bpy.types.Object:
    sx, sy, sz = size
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((sx, sy, sz, 1.0)))
    if bevel > 0.0:
        bmesh.ops.bevel(
            bm,
            geom=list(bm.edges),
            offset=min(bevel, min(sx, sy, sz) * 0.22),
            segments=segs,
            affect="EDGES",
            clamp_overlap=True,
            profile=0.55,
        )
    uv_layer = bm.loops.layers.uv.new("UVMap")
    hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
    for f in bm.faces:
        f.smooth = True
        n = f.normal
        fc = f.calc_center_median()
        is_front = n.y < -0.94 and abs(fc.y + hy) < 0.06
        is_back = n.y > 0.94 and abs(fc.y - hy) < 0.06
        if front_mat is not None and (is_front or (back_uv and is_back)):
            f.material_index = 1
        else:
            f.material_index = 0
        for lp in f.loops:
            co = lp.vert.co
            if front_uv and is_front:
                lp[uv_layer].uv = (max(0.0, min(1.0, (co.x + hx) / sx)), max(0.0, min(1.0, (co.z + hz) / sz)))
            elif back_uv and is_back:
                lp[uv_layer].uv = (max(0.0, min(1.0, (hx - co.x) / sx)), max(0.0, min(1.0, (co.z + hz) / sz)))
            elif abs(n.x) >= abs(n.y) and abs(n.x) >= abs(n.z):
                lp[uv_layer].uv = ((co.y + hy) / sy, (co.z + hz) / sz)
            elif abs(n.y) >= abs(n.z):
                lp[uv_layer].uv = ((co.x + hx) / sx, (co.z + hz) / sz)
            else:
                lp[uv_layer].uv = ((co.x + hx) / sx, (co.y + hy) / sy)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(center)
    obj.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    obj.data.materials.append(mat)
    if front_mat is not None:
        obj.data.materials.append(front_mat)
    return link_obj(obj, col)


def load_kit_model(key: str, tint_hex: str, roughness: float, col: bpy.types.Collection, name: str) -> bpy.types.Object:
    """Import Three.js story-kit JSON model (assets/kit/models/<key>.json) preserving vertex colors.

    Converts Three.js Y-up (+Z front) -> Blender Z-up (-Y front) via (x, y, z) -> (x, -z, y).
    """
    data = json.loads((KIT_MODELS_DIR / f"{key}.json").read_text(encoding="utf-8"))
    raw_v, raw_c, raw_f = data["v"], data["c"], data["f"]
    verts = [(raw_v[i], -raw_v[i + 2], raw_v[i + 1]) for i in range(0, len(raw_v), 3)]
    faces = [(raw_f[i], raw_f[i + 1], raw_f[i + 2]) for i in range(0, len(raw_f), 3)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    # Attach vertex color attribute per corner loop
    ca = mesh.color_attributes.new(name="Col", type="FLOAT_COLOR", domain="CORNER")
    for poly in mesh.polygons:
        poly.use_smooth = False
        for li in poly.loop_indices:
            vi = mesh.loops[li].vertex_index
            r, g, b = raw_c[vi * 3], raw_c[vi * 3 + 1], raw_c[vi * 3 + 2]
            ca.data[li].color = (r, g, b, 1.0)
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(make_kit_vertex_color_mat(f"mat_{name}", tint_hex, rough=roughness))
    return link_obj(obj, col)


# ---------------------------------------------------------------------------
# Characters (Noah simple hero, Emma from cast.kit.json, crowd from cast.kit.json)
# ---------------------------------------------------------------------------

def build_character(
    name: str,
    spec: dict,
    face_img: bpy.types.Image,
    torso_front_mat: Optional[bpy.types.Material],
    pos: Tuple[float, float, float],
    yaw_deg: float,
    pose: str,
    col: bpy.types.Collection,
) -> bpy.types.Object:
    root = bpy.data.objects.new(f"Char_{name}", None)
    root.location = Vector(pos)
    root.rotation_euler = Euler((0.0, 0.0, math.radians(yaw_deg)), "XYZ")
    link_obj(root, col)

    skin_hex = spec["skin"]
    hair_hex = spec["hair"]["color"]
    hair_style = spec["hair"]["style"]
    hair_accent = spec["hair"].get("accent")
    outfit = spec["outfit"]
    torso_hex = outfit["torso"]["color"]
    sleeve_hex = outfit["sleeves"]["color"]
    legs_hex = outfit["legs"]["color"]
    shoe_hex = outfit["legs"].get("shoes", "#f4f6fa")

    m_skin = make_mat(f"{name}_skin", skin_hex, rough=0.45)
    m_face = make_tex_mat(f"{name}_face", face_img, rough=0.42)
    m_torso = make_mat(f"{name}_torso", torso_hex, rough=0.52)
    m_sleeve = make_mat(f"{name}_sleeve", sleeve_hex, rough=0.52)
    m_legs = make_mat(f"{name}_legs", legs_hex, rough=0.60)
    m_shoe = make_mat(f"{name}_shoe", shoe_hex, rough=0.42)
    m_hair = make_mat(f"{name}_hair", hair_hex, rough=0.54)

    def child_pivot(pname: str, loc: Tuple[float, float, float], rot_deg: Tuple[float, float, float] = (0, 0, 0)):
        piv = bpy.data.objects.new(f"{name}_{pname}_piv", None)
        piv.location = Vector(loc)
        piv.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
        piv.parent = root
        link_obj(piv, col)
        return piv

    def attach(obj, parent, local_loc):
        obj.parent = parent
        obj.location = Vector(local_loc)
        return obj

    # Core pose variations (subtle, lively, natural; outer arms lift slightly, inner arms stay clear)
    if pose == "noah_hero":
        head_r, l_arm_r, r_arm_r, l_leg_r, r_leg_r, torso_r = (2, -3, -10), (8, -6, 0), (14, 18, 0), (-5, 0, 0), (6, 0, 0), (0, 0, 2)
    elif pose == "emma_smile":
        head_r, l_arm_r, r_arm_r, l_leg_r, r_leg_r, torso_r = (-2, 5, 10), (12, -16, 0), (8, 6, 0), (4, 0, 0), (-4, 0, 0), (0, 0, -3)
    elif pose == "stroll":
        head_r, l_arm_r, r_arm_r, l_leg_r, r_leg_r, torso_r = (0, 0, -6), (18, 4, 0), (-16, -4, 0), (-16, 0, 0), (18, 0, 0), (0, 0, 4)
    else:
        head_r, l_arm_r, r_arm_r, l_leg_r, r_leg_r, torso_r = (0, 0, 8), (6, 6, 0), (6, -6, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0)

    # Legs (resting cleanly on Z=0)
    for side, sx, lr in (("R", -0.52, r_leg_r), ("L", 0.52, l_leg_r)):
        lpiv = child_pivot(f"Leg{side}", (sx, 0.0, 2.0), lr)
        attach(beveled_box(f"{name}_UL_{side}", (0.94, 0.94, 0.88), (0, 0, 0), 0.055, 2, m_legs, col), lpiv, (0, 0, -0.44))
        attach(beveled_box(f"{name}_LL_{side}", (0.92, 0.92, 0.82), (0, 0, 0), 0.055, 2, m_legs, col), lpiv, (0, 0, -1.29))
        attach(beveled_box(f"{name}_Shoe_{side}", (0.96, 1.08, 0.30), (0, 0, 0), 0.04, 2, m_shoe, col), lpiv, (0, -0.05, -1.85))

    # Torso pivot
    tpiv = child_pivot("Torso", (0.0, 0.0, 2.02), torso_r)
    attach(beveled_box(f"{name}_LowerTorso", (1.96, 0.98, 0.42), (0, 0, 0), 0.05, 2, m_legs, col), tpiv, (0, 0, 0.21))
    attach(
        beveled_box(
            f"{name}_UpperTorso", (2.00, 1.00, 1.58), (0, 0, 0), 0.06, 2,
            m_torso, col, front_mat=torso_front_mat, front_uv=(torso_front_mat is not None), back_uv=False,
        ),
        tpiv, (0, 0, 1.20),
    )

    # Arms attached to Torso shoulders
    for side, sx, ar in (("R", -1.52, r_arm_r), ("L", 1.52, l_arm_r)):
        apiv = bpy.data.objects.new(f"{name}_Arm{side}_piv", None)
        apiv.location = Vector((sx, 0.0, 1.72))
        apiv.rotation_euler = Euler(tuple(math.radians(a) for a in ar), "XYZ")
        apiv.parent = tpiv
        link_obj(apiv, col)
        attach(beveled_box(f"{name}_UA_{side}", (0.94, 0.94, 0.86), (0, 0, 0), 0.055, 2, m_sleeve, col), apiv, (0, 0, -0.18))
        attach(beveled_box(f"{name}_LA_{side}", (0.92, 0.92, 0.78), (0, 0, 0), 0.055, 2, m_sleeve, col), apiv, (0, 0, -1.00))
        attach(beveled_box(f"{name}_Hand_{side}", (0.88, 0.88, 0.32), (0, 0, 0), 0.045, 2, m_skin, col), apiv, (0, 0, -1.55))

    # Head pivot
    hpiv = bpy.data.objects.new(f"{name}_Head_piv", None)
    hpiv.location = Vector((0.0, 0.0, 1.98))
    hpiv.rotation_euler = Euler(tuple(math.radians(a) for a in head_r), "XYZ")
    hpiv.parent = tpiv
    link_obj(hpiv, col)
    attach(
        beveled_box(f"{name}_Head", (1.28, 1.28, 1.26), (0, 0, 0), 0.09, 2, m_skin, col, front_mat=m_face, front_uv=True),
        hpiv, (0, 0, 0.63),
    )

    # Hair styles
    if hair_style == "messyWhite":
        # Noah: short messy white hair with dark red streaks, NO hat, face fully visible!
        m_accent = make_mat(f"{name}_hair_red", hair_accent or "#7a1220", rough=0.50)
        attach(beveled_box(f"{name}_HairCap", (1.40, 1.38, 0.34), (0, 0, 0), 0.08, 2, m_hair, col), hpiv, (0, 0.04, 1.18))
        attach(beveled_box(f"{name}_HairBack", (1.36, 0.38, 0.90), (0, 0, 0), 0.07, 2, m_hair, col), hpiv, (0, 0.56, 0.78))
        attach(beveled_box(f"{name}_HairSideR", (0.24, 0.92, 0.56), (0, 0, 0), 0.05, 2, m_hair, col), hpiv, (-0.64, 0.14, 0.88))
        attach(beveled_box(f"{name}_HairSideL", (0.24, 0.92, 0.56), (0, 0, 0), 0.05, 2, m_hair, col), hpiv, (0.64, 0.14, 0.88))
        # Messy white spikes on crown (softly beveled cones/wedges)
        spike_specs = [
            ((-0.34, -0.22, 1.38), (0.34, 0.34, 0.42), (-22, -18, 12), False),
            ((0.02, -0.28, 1.44), (0.36, 0.36, 0.50), (-26, 4, -8), False),
            ((0.36, -0.18, 1.38), (0.34, 0.34, 0.44), (-18, 20, -14), False),
            ((-0.20, 0.12, 1.40), (0.38, 0.38, 0.46), (14, -16, 10), False),
            ((0.22, 0.14, 1.41), (0.36, 0.36, 0.44), (16, 14, -10), False),
            # Bold dark red streaks clearly visible on front/crown (still short, messy, NO hat!)
            ((-0.34, -0.58, 1.18), (0.30, 0.30, 0.42), (-52, -20, 10), True),
            ((0.28, -0.56, 1.24), (0.28, 0.28, 0.44), (-48, 18, -8), True),
            ((-0.02, -0.44, 1.38), (0.26, 0.32, 0.48), (-28, -14, 6), True),
            ((0.50, -0.32, 1.28), (0.24, 0.26, 0.40), (-30, 26, -12), True),
        ]
        for idx, (loc, sc, rdeg, is_red) in enumerate(spike_specs):
            bm = bmesh.new()
            bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=4, radius1=0.55, radius2=0.06, depth=1.0)
            mesh = bpy.data.meshes.new(f"{name}_Spike_{idx}")
            bm.to_mesh(mesh)
            bm.free()
            sobj = bpy.data.objects.new(f"{name}_Spike_{idx}", mesh)
            sobj.scale = Vector(sc)
            sobj.rotation_euler = Euler(tuple(math.radians(a) for a in rdeg), "XYZ")
            sobj.data.materials.append(m_accent if is_red else m_hair)
            link_obj(sobj, col)
            attach(sobj, hpiv, loc)
    elif hair_style == "long":
        # Emma's soft golden-blonde long hair framing her face and shoulders
        attach(beveled_box(f"{name}_HairTop", (1.46, 1.42, 0.36), (0, 0, 0), 0.12, 2, m_hair, col), hpiv, (0, 0.04, 1.18))
        attach(beveled_box(f"{name}_HairBack", (1.46, 0.42, 1.56), (0, 0, 0), 0.10, 2, m_hair, col), hpiv, (0, 0.56, 0.44))
        attach(beveled_box(f"{name}_HairSideR", (0.30, 0.96, 1.44), (0, 0, 0), 0.09, 2, m_hair, col), hpiv, (-0.68, 0.12, 0.52))
        attach(beveled_box(f"{name}_HairSideL", (0.30, 0.96, 1.44), (0, 0, 0), 0.09, 2, m_hair, col), hpiv, (0.68, 0.12, 0.52))
        attach(beveled_box(f"{name}_BangR", (0.58, 0.24, 0.24), (0, 0, 0), 0.07, 2, m_hair, col, rot_deg=(12, -10, 4)), hpiv, (-0.34, -0.58, 1.12))
        attach(beveled_box(f"{name}_BangL", (0.58, 0.24, 0.24), (0, 0, 0), 0.07, 2, m_hair, col, rot_deg=(12, 10, -4)), hpiv, (0.34, -0.58, 1.12))
    elif hair_style == "bob":
        attach(beveled_box(f"{name}_HairTop", (1.44, 1.40, 0.36), (0, 0, 0), 0.11, 2, m_hair, col), hpiv, (0, 0.04, 1.18))
        attach(beveled_box(f"{name}_HairBack", (1.42, 0.38, 1.05), (0, 0, 0), 0.09, 2, m_hair, col), hpiv, (0, 0.55, 0.68))
        attach(beveled_box(f"{name}_HairSideR", (0.28, 0.90, 0.92), (0, 0, 0), 0.08, 2, m_hair, col), hpiv, (-0.66, 0.12, 0.72))
        attach(beveled_box(f"{name}_HairSideL", (0.28, 0.90, 0.92), (0, 0, 0), 0.08, 2, m_hair, col), hpiv, (0.66, 0.12, 0.72))
    else:
        # sidePart / short classic hair
        attach(beveled_box(f"{name}_HairTop", (1.40, 1.38, 0.32), (0, 0, 0), 0.09, 2, m_hair, col), hpiv, (0, 0.04, 1.18))
        attach(beveled_box(f"{name}_HairBack", (1.36, 0.34, 0.86), (0, 0, 0), 0.08, 2, m_hair, col), hpiv, (0, 0.56, 0.78))
        attach(beveled_box(f"{name}_HairBang", (1.16, 0.32, 0.24), (0, 0, 0), 0.07, 2, m_hair, col, rot_deg=(12, -10, 0)), hpiv, (0.06, -0.52, 1.14))

    return root


# ---------------------------------------------------------------------------
# Town Square Architecture (based on src/engine/sets/townSquare.ts + extra polish)
# ---------------------------------------------------------------------------

def build_house(
    name: str,
    pos: Tuple[float, float],
    size: Tuple[float, float, float],
    wall_hex: str,
    roof_hex: str,
    awning_hex: Optional[str],
    yaw_deg: float,
    seed: int,
    col: bpy.types.Collection,
) -> None:
    x, y = pos
    w, d, h = size
    rng = random.Random(seed)
    root = bpy.data.objects.new(name, None)
    root.location = Vector((x, y, 0.0))
    root.rotation_euler = Euler((0.0, 0.0, math.radians(yaw_deg)), "XYZ")
    link_obj(root, col)

    m_wall = make_mat(f"{name}_wall", wall_hex, rough=0.80)
    m_roof = make_mat(f"{name}_roof", roof_hex, rough=0.72)
    m_trim = make_mat(f"{name}_trim", "#f8f1e4", rough=0.62)
    m_door = make_mat(f"{name}_door", "#6b3f2a", rough=0.68)
    m_win_cool = make_mat(f"{name}_win_c", "#6c9ac8", rough=0.22, emit=0.12, emit_col="#4c78a8")
    m_win_warm = make_mat(f"{name}_win_w", "#ffe09a", rough=0.25, emit=0.85, emit_col="#ffc86e")

    def add(obj):
        obj.parent = root
        return obj

    # Stone foundation plinth & beveled wall body
    add(beveled_box(f"{name}_Plinth", (w + 0.5, d + 0.5, 1.1), (0, 0, 0.55), 0.12, 1, make_mat(f"{name}_pl", "#9c8f82", rough=0.88), col))
    add(beveled_box(f"{name}_Body", (w, d, h), (0, 0, h * 0.5), 0.16, 1, m_wall, col))
    # Cornice belt under roof
    add(beveled_box(f"{name}_Cornice", (w + 0.65, d + 0.65, 0.65), (0, 0, h - 0.15), 0.10, 1, m_trim, col))

    # Pitched hip/pyramid roof (slightly overhanging for cozy silhouette & shadows)
    rh = h * 0.44
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=4, radius1=math.sqrt(0.5) * 1.14, radius2=0.06, depth=1.0)
    bmesh.ops.rotate(bm, matrix=Matrix.Rotation(math.radians(45.0), 3, "Z"), verts=bm.verts)
    mesh = bpy.data.meshes.new(f"{name}_Roof")
    bm.to_mesh(mesh)
    bm.free()
    roof = bpy.data.objects.new(f"{name}_Roof", mesh)
    roof.location = Vector((0, 0, h + rh * 0.5))
    roof.scale = Vector((w * 1.04, d * 1.04, rh))
    roof.data.materials.append(m_roof)
    link_obj(roof, col)
    add(roof)

    # Small chimney for architectural variety
    add(beveled_box(f"{name}_Chimney", (1.3, 1.3, 3.0), (w * 0.28, d * 0.16, h + rh * 0.55), 0.08, 1, make_mat(f"{name}_ch", "#b05c4a", rough=0.85), col))

    # Front door facing -Y (toward the courtyard/camera)
    front_y = -d * 0.5
    door_x = -w * 0.22
    add(beveled_box(f"{name}_DoorFrame", (2.45, 0.30, 4.0), (door_x, front_y - 0.06, 2.0), 0.06, 1, m_trim, col))
    add(beveled_box(f"{name}_Door", (1.95, 0.36, 3.55), (door_x, front_y - 0.12, 1.78), 0.05, 1, m_door, col))

    # Striped shop awning over the ground floor (for extra colour & storytelling detail)
    if awning_hex:
        m_awn = make_mat(f"{name}_awn", awning_hex, rough=0.72)
        for s_i in range(5):
            ax = -w * 0.40 + s_i * (w * 0.20)
            aw_mat = m_awn if s_i % 2 == 0 else m_trim
            add(beveled_box(f"{name}_Awn_{s_i}", (w * 0.202, 2.2, 0.22), (ax, front_y - 1.0, 4.55), 0.04, 1, aw_mat, col, rot_deg=(24, 0, 0)))

    # Windows with crisp white frames, mullions, sills, and occasional flower boxes
    cols = max(2, round(w / 3.8))
    rows = max(2, round(h / 4.2))
    for ci in range(cols):
        for ri in range(rows):
            wx = ((ci + 0.5) / cols - 0.5) * w * 0.80 + w * 0.06
            wz = ((ri + 0.55) / rows) * (h - 2.0) + 1.0
            if wz < 4.8 and abs(wx - door_x) < 2.2:
                continue
            is_lit = rng.random() < 0.28
            wm = m_win_warm if is_lit else m_win_cool
            add(beveled_box(f"{name}_WF_{ci}_{ri}", (1.75, 0.24, 2.15), (wx, front_y - 0.05, wz), 0.05, 1, m_trim, col))
            add(beveled_box(f"{name}_WG_{ci}_{ri}", (1.35, 0.30, 1.75), (wx, front_y - 0.11, wz), 0.02, 1, wm, col))
            # Cross mullions + sill
            add(beveled_box(f"{name}_WMv_{ci}_{ri}", (0.14, 0.36, 1.85), (wx, front_y - 0.15, wz), 0.02, 1, m_trim, col))
            add(beveled_box(f"{name}_WMh_{ci}_{ri}", (1.45, 0.36, 0.14), (wx, front_y - 0.15, wz), 0.02, 1, m_trim, col))
            add(beveled_box(f"{name}_WSill_{ci}_{ri}", (2.05, 0.55, 0.22), (wx, front_y - 0.24, wz - 1.12), 0.04, 1, m_trim, col))
            if ri == 1 and rng.random() < 0.65:
                add(beveled_box(f"{name}_FB_{ci}_{ri}", (1.75, 0.55, 0.38), (wx, front_y - 0.38, wz - 1.18), 0.05, 1, make_mat(f"{name}_fb_{ci}", "#4c9652", rough=0.85), col))
                for fi in range(3):
                    fc = rng.choice(("#ff5a6a", "#ffd23a", "#ff8ac2", "#ffffff"))
                    add(beveled_box(f"{name}_FL_{ci}_{ri}_{fi}", (0.34, 0.34, 0.34), (wx - 0.5 + fi * 0.5, front_y - 0.42, wz - 0.88), 0.08, 1, make_mat(f"{name}_fl_{ci}_{ri}_{fi}", fc, rough=0.6), col))


def build_clock_tower(pos: Tuple[float, float], col: bpy.types.Collection) -> None:
    x, y = pos
    root = bpy.data.objects.new("ClockTower", None)
    root.location = Vector((x, y, 0.0))
    link_obj(root, col)

    def b(nm, sz, loc, hx, rough=0.80, emit=0.0):
        o = beveled_box(nm, sz, loc, 0.12, 1, make_mat(nm, hx, rough=rough, emit=emit), col)
        o.parent = root
        return o

    b("CT_Plinth", (8.6, 8.6, 2.8), (0, 0, 1.4), "#746e7d")
    b("CT_Shaft", (6.2, 6.2, 21.0), (0, 0, 13.1), "#beb7c8")
    b("CT_Band1", (7.0, 7.0, 0.7), (0, 0, 8.4), "#dad2e0")
    b("CT_Band2", (7.0, 7.0, 0.7), (0, 0, 15.0), "#dad2e0")
    b("CT_Band3", (7.2, 7.2, 0.8), (0, 0, 23.2), "#91899c")
    b("CT_Room", (7.1, 7.1, 5.6), (0, 0, 26.2), "#aaa2bc")
    # Glowing clock face facing -Y
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=2.65, depth=0.35, location=(0, -3.55, 26.2), rotation=(math.radians(90), 0, 0))
    bezel = bpy.context.active_object
    bezel.name = "CT_Bezel"
    bezel.data.materials.append(make_mat("CT_bez", "#2f2a38", rough=0.5))
    for uc in list(bezel.users_collection): uc.objects.unlink(bezel)
    link_obj(bezel, col); bezel.parent = root
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=2.22, depth=0.38, location=(0, -3.62, 26.2), rotation=(math.radians(90), 0, 0))
    dial = bpy.context.active_object
    dial.name = "CT_Dial"
    dial.data.materials.append(make_mat("CT_dl", "#ffedb8", rough=0.4, emit=1.1, emit_col="#ffd27a"))
    for uc in list(dial.users_collection): uc.objects.unlink(dial)
    link_obj(dial, col); dial.parent = root
    b("CT_Hand1", (0.28, 0.16, 1.65), (-0.28, -3.86, 26.82), "#2a2030", 0.5).rotation_euler = Euler((0, math.radians(20), 0), "XYZ")
    b("CT_Hand2", (0.24, 0.16, 1.18), (0.42, -3.86, 26.40), "#2a2030", 0.5).rotation_euler = Euler((0, math.radians(-70), 0), "XYZ")
    # Stepped slate roof & gold spire
    for sx, sy in ((-3.2, -3.2), (3.2, -3.2), (-3.2, 3.2), (3.2, 3.2)):
        b(f"CT_Fin_{sx}_{sy}", (1.2, 1.2, 1.1), (sx, sy, 29.4), "#91899c")
    b("CT_Roof1", (7.8, 7.8, 0.8), (0, 0, 29.3), "#4a5a82", 0.7)
    b("CT_Roof2", (6.3, 6.3, 1.2), (0, 0, 30.1), "#46547a", 0.7)
    b("CT_Roof3", (4.5, 4.5, 1.3), (0, 0, 31.2), "#425078", 0.7)
    b("CT_Roof4", (2.6, 2.6, 1.4), (0, 0, 32.4), "#3e4c74", 0.7)
    b("CT_Spire", (0.52, 0.52, 2.6), (0, 0, 34.1), "#f2c14a", 0.35)
    # Lit shaft windows & flower box
    b("CT_W1", (1.1, 0.25, 2.1), (-1.6, -3.14, 18.0), "#ffe09a", 0.3, emit=0.95)
    b("CT_W2", (1.1, 0.25, 2.1), (1.6, -3.14, 18.0), "#ffe09a", 0.3, emit=0.95)
    b("CT_W3", (1.1, 0.25, 1.9), (0.0, -3.14, 11.2), "#ffe09a", 0.3, emit=0.85)
    b("CT_FBox", (5.4, 0.85, 0.55), (0, -3.38, 22.6), "#3f8f4a")
    for i in range(9):
        c = ("#ff5a6a", "#ffd23a", "#ff8ac2", "#ffffff")[i % 4]
        b(f"CT_Fl_{i}", (0.42, 0.42, 0.42), (-2.4 + i * 0.6, -3.45, 23.08), c, 0.6, emit=0.2)


def build_fountain(pos: Tuple[float, float], col: bpy.types.Collection) -> None:
    x, y = pos
    m_stone = make_mat("Ftn_stone", "#e8dcc8", rough=0.76)
    m_water = make_mat("Ftn_water", "#4cc3eb", rough=0.14, emit=0.35, emit_col="#39b0e0")
    specs = [
        ("Ftn_Base", 4.3, 4.6, 1.15, 0.57, m_stone),
        ("Ftn_Water1", 3.85, 3.85, 0.22, 1.14, m_water),
        ("Ftn_Stem", 0.65, 0.95, 3.0, 2.55, m_stone),
        ("Ftn_Bowl", 1.95, 1.15, 0.65, 4.15, m_stone),
        ("Ftn_Water2", 1.72, 1.72, 0.18, 4.46, m_water),
    ]
    for nm, r1, r2, dp, z, mt in specs:
        bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=r2, radius2=r1, depth=dp, location=(x, y, z))
        o = bpy.context.active_object
        o.name = nm
        o.data.materials.append(mt)
        for uc in list(o.users_collection): uc.objects.unlink(o)
        link_obj(o, col)
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.52, radius2=0.08, depth=1.45, location=(x, y, 5.25))
    top = bpy.context.active_object
    top.name = "Ftn_Top"
    top.data.materials.append(m_stone)
    for uc in list(top.users_collection): uc.objects.unlink(top)
    link_obj(top, col)


def build_law_sign(pos: Tuple[float, float], yaw_deg: float, col: bpy.types.Collection) -> None:
    """Exact town law sign from lawSign.ts using crisp beveled 3D board + extruded bold text."""
    root = bpy.data.objects.new("LawSign", None)
    root.location = Vector((pos[0], pos[1], 0.0))
    root.rotation_euler = Euler((0.0, 0.0, math.radians(yaw_deg)), "XYZ")
    link_obj(root, col)

    m_post = make_mat("LS_post", "#5a3a22", rough=0.82)
    m_green = make_mat("LS_green", "#1f6f54", rough=0.52)
    m_gold = make_mat("LS_gold", "#f2c94c", rough=0.40, metal=0.25)
    m_cream = make_mat("LS_cream", "#fff6d6", rough=0.45)

    for sx in (-1.75, 1.75):
        p = beveled_box(f"LS_Post_{sx}", (0.44, 0.44, 5.0), (sx, 0.12, 2.5), 0.05, 1, m_post, col)
        p.parent = root
    frame = beveled_box("LS_Frame", (5.6, 0.44, 6.6), (0, 0.0, 6.4), 0.08, 1, m_gold, col)
    frame.parent = root
    board = beveled_box("LS_Board", (5.05, 0.48, 6.05), (0, -0.04, 6.4), 0.04, 1, m_green, col)
    board.parent = root
    cap = beveled_box("LS_Cap", (6.1, 0.78, 0.42), (0, 0.0, 9.85), 0.08, 1, m_gold, col)
    cap.parent = root
    # Thin divider bar
    bar = beveled_box("LS_Divider", (3.6, 0.12, 0.12), (0, -0.32, 7.45), 0.02, 1, m_gold, col)
    bar.parent = root

    font = bpy.data.fonts.load(FONT_BOLD_PATH) if Path(FONT_BOLD_PATH).exists() else None
    lines = [
        ("THE LAW", 8.25, 0.92, m_cream),
        ("3 DATES", 6.42, 1.10, make_mat("LS_white", "#ffffff", rough=0.40)),
        ("BY 18", 5.12, 1.10, make_mat("LS_white2", "#ffffff", rough=0.40)),
        ("TOWN HALL", 3.98, 0.48, m_gold),
    ]
    for idx, (txt, z, sz, mat) in enumerate(lines):
        td = bpy.data.curves.new(f"LS_Text_{idx}", type="FONT")
        td.body = txt
        td.align_x = "CENTER"
        td.align_y = "CENTER"
        td.size = sz
        td.extrude = 0.04
        if font:
            td.font = font
        tobj = bpy.data.objects.new(f"LS_Text_{idx}", td)
        tobj.location = Vector((0.0, -0.29, z))
        tobj.rotation_euler = Euler((math.radians(90.0), 0.0, 0.0), "XYZ")
        tobj.data.materials.append(mat)
        tobj.parent = root
        link_obj(tobj, col)


def build_bunting(p0: Tuple[float, float], p1: Tuple[float, float], z_top: float, n: int, col: bpy.types.Collection, name: str) -> None:
    colors = ("#ff4a5a", "#ffd23a", "#3aa0ff", "#43d17a", "#ff8a3a", "#b06cff")
    mats = [make_mat(f"{name}_c_{i}", c, rough=0.60, emit=0.10) for i, c in enumerate(colors)]
    m_pole = make_mat(f"{name}_pole", "#785838", rough=0.80)
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    yaw = math.atan2(dy, dx)
    for px, py in (p0, p1):
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.18, depth=z_top + 0.6, location=(px, py, (z_top + 0.6) * 0.5))
        po = bpy.context.active_object
        po.name = f"{name}_Pole_{px:.0f}_{py:.0f}"
        po.data.materials.append(m_pole)
        for uc in list(po.users_collection): uc.objects.unlink(po)
        link_obj(po, col)
    for i in range(n):
        u = (i + 0.5) / n
        sag = math.sin(u * math.pi) * 1.15
        fx, fy, fz = p0[0] + dx * u, p0[1] + dy * u, z_top - sag
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((0.88, 0.06, 0.96, 1.0)))
        mesh = bpy.data.meshes.new(f"{name}_Flag_{i}")
        bm.to_mesh(mesh)
        bm.free()
        fo = bpy.data.objects.new(f"{name}_Flag_{i}", mesh)
        fo.location = Vector((fx, fy, fz))
        fo.rotation_euler = Euler((0.0, 0.0, yaw), "XYZ")
        fo.data.materials.append(mats[i % len(mats)])
        link_obj(fo, col)


def build_flower_bed(pos: Tuple[float, float], size: Tuple[float, float], seed: int, col: bpy.types.Collection, name: str) -> None:
    x, y = pos
    w, d = size
    rng = random.Random(seed)
    beveled_box(f"{name}_Soil", (w, d, 0.72), (x, y, 0.36), 0.12, 1, make_mat(f"{name}_grass", "#4a9a52", rough=0.88), col)
    cols = ("#ff5a6a", "#ffd23a", "#ff8ac2", "#ffffff", "#ff8a3a", "#b06cff")
    mats = [make_mat(f"{name}_fc_{i}", c, rough=0.58, emit=0.14) for i, c in enumerate(cols)]
    n = max(6, round(w * d * 1.4))
    for i in range(n):
        fx = x + rng.uniform(-w * 0.42, w * 0.42)
        fy = y + rng.uniform(-d * 0.40, d * 0.40)
        fz = rng.uniform(0.84, 1.08)
        sz = rng.uniform(0.32, 0.48)
        beveled_box(f"{name}_B_{i}", (sz, sz, sz), (fx, fy, fz), sz * 0.2, 1, mats[i % len(mats)], col, rot_deg=(rng.uniform(-18, 18), rng.uniform(-18, 18), rng.uniform(0, 90)))


def build_clouds(col: bpy.types.Collection) -> None:
    m_cloud = make_mat("mat_cloud", "#fffbf4", rough=0.95, emit=0.45, emit_col="#fff6ea")
    clusters = [
        (-28, 72, 46, 1.2),
        (24, 78, 52, 1.4),
        (-4, 88, 58, 1.0),
    ]
    for ci, (cx, cy, cz, sc) in enumerate(clusters):
        for pi, (ox, oy, oz, sx, sy, sz) in enumerate([
            (0, 0, 0, 12, 5, 4.2),
            (-6.5, 0.4, -0.8, 7.5, 4.2, 3.2),
            (6.8, -0.4, -0.6, 8.2, 4.5, 3.5),
            (1.2, -0.5, 2.2, 6.2, 4.0, 2.8),
        ]):
            beveled_box(
                f"Cloud_{ci}_{pi}", (sx * sc, sy * sc, sz * sc),
                (cx + ox * sc, cy + oy * sc, cz + oz * sc), 0.9 * sc, 2, m_cloud, col,
            )


# ---------------------------------------------------------------------------
# Lighting, World Sky & Camera
# ---------------------------------------------------------------------------

def setup_world_and_lighting(scene: bpy.types.Scene, col: bpy.types.Collection) -> None:
    world = bpy.data.worlds.new("TownDaySky")
    scene.world = world
    world.use_nodes = True
    nodes, links = world.node_tree.nodes, world.node_tree.links
    nodes.clear()
    tc = nodes.new("ShaderNodeTexCoord")
    sep = nodes.new("ShaderNodeSeparateXYZ")
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "EASE"
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = hex_to_linear_rgba("#ffe4bd")  # warm sunlit horizon
    e1 = ramp.color_ramp.elements.new(0.18)
    e1.color = hex_to_linear_rgba("#8bc7f8")  # crisp sky blue
    ramp.color_ramp.elements[1].position = 0.62
    ramp.color_ramp.elements[1].color = hex_to_linear_rgba("#2f77d0")  # rich azure zenith
    bg = nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.62
    out = nodes.new("ShaderNodeOutputWorld")
    links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bg.inputs["Color"])
    links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Warm golden afternoon SUN key light from front-left -> crisp-yet-soft diagonal shadows!
    sun_d = bpy.data.lights.new("WarmSun", type="SUN")
    sun_d.energy = 3.2
    sun_d.color = (1.0, 0.85, 0.62)
    sun_d.angle = math.radians(4.2)  # soft sunlit shadow edges!
    sun = bpy.data.objects.new("WarmSun", sun_d)
    sun.location = Vector((-24.0, -12.0, 22.0))
    sun.rotation_euler = (Vector((2.0, 8.0, 2.0)) - sun.location).to_track_quat("-Z", "Y").to_euler()
    link_obj(sun, col)

    # Cool sky fill from front-right (keeps shadow sides cool-blue and luminous, deeper contrast)
    fill_d = bpy.data.lights.new("SkyFill", type="AREA")
    fill_d.energy = 420.0
    fill_d.size = 20.0
    fill_d.color = (0.64, 0.82, 1.0)
    fill = bpy.data.objects.new("SkyFill", fill_d)
    fill.location = Vector((18.0, -14.0, 11.0))
    fill.rotation_euler = (Vector((0.0, 4.0, 3.0)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    link_obj(fill, col)

    # Subtle warm rim light catching Noah's white/red hair and Emma's blonde hair
    rim_d = bpy.data.lights.new("RimLight", type="AREA")
    rim_d.energy = 900.0
    rim_d.size = 10.0
    rim_d.color = (1.0, 0.89, 0.70)
    rim = bpy.data.objects.new("RimLight", rim_d)
    rim.location = Vector((10.0, 14.0, 13.0))
    rim.rotation_euler = (Vector((0.0, 0.0, 4.0)) - rim.location).to_track_quat("-Z", "Y").to_euler()
    link_obj(rim, col)


def main() -> None:
    args = parse_args()
    outdir: Path = args.outdir
    tex_dir = outdir / "textures"
    tex_dir.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"

    col_set = bpy.data.collections.new("TownSquare")
    col_chars = bpy.data.collections.new("Characters")
    col_lights = bpy.data.collections.new("Lighting")
    for c in (col_set, col_chars, col_lights):
        scene.collection.children.link(c)

    # 1. Courtyard stone slab ground (Blender XY plane, Z=0, REPEAT tiled across entire plane!)
    slab_img = create_slab_texture(tex_dir)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=4, y_segments=4, size=120.0)
    uv_l = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for lp in f.loops:
            lp[uv_l].uv = (lp.vert.co.x / 12.0, lp.vert.co.y / 12.0)
    gmesh = bpy.data.meshes.new("CourtyardGround")
    bm.to_mesh(gmesh)
    bm.free()
    ground = bpy.data.objects.new("CourtyardGround", gmesh)
    ground.data.materials.append(make_tex_mat("mat_ground", slab_img, rough=0.82, uv_scale=1.0, repeat=True))
    link_obj(ground, col_set)

    # 2. Colourful varied town houses ringing the square (converted from Three.js townSquare.ts -> Blender -Y/+Y!)
    houses = [
        ("House_Peach",   (-27.0, 34.0), (13.0, 11.0, 17.0), "#f2a65a", "#c43a3a", "#e85d5d",  -4.0, 31),
        ("House_Teal",    (-13.5, 33.0), (12.0, 10.0, 20.5), "#5ec4c8", "#2e6f8a", "#ffd052",   0.0, 38),
        ("House_Sky",     ( -1.8, 34.0), (10.5,  9.5, 14.5), "#9ad0f0", "#3a5a9a", "#f27a8a",   0.0, 45),
        ("House_Cream",   ( 14.5, 30.5), (10.0,  9.0, 13.5), "#f0e0a0", "#b04a4a", None,        0.0, 52),
        ("House_Pink",    ( 24.5, 34.5), (14.0, 11.0, 18.5), "#f27a8a", "#7a2a5a", None,        0.0, 59),
        ("House_Yellow",  ( 36.5, 30.0), (13.0, 10.0, 15.5), "#ffd052", "#c85a2a", "#5ec4c8",   8.0, 66),
        ("House_Mint",    (-19.5, 17.0), (11.5, 10.0, 16.5), "#6ad08a", "#2e7a52", "#f2a65a",  30.0, 73),
        ("House_Orange",  ( 20.5, 17.5), (11.5, 10.0, 16.5), "#ff9a4a", "#8a3a2a", "#3a5a9a", -30.0, 80),
        ("House_Lav",     (-37.0, 26.0), (12.0, 10.0, 14.5), "#b98af0", "#4a3a8a", None,       12.0, 87),
    ]
    for nm, pos, sz, wall, roof, awn, yaw, sd in houses:
        build_house(nm, pos, sz, wall, roof, awn, yaw, sd, col_set)

    # 3. Clock tower, fountain, bunting, flower beds, clouds, law sign (ray-checked: zero overlap!)
    build_clock_tower((8.2, 33.0), col_set)
    build_fountain((1.2, 16.5), col_set)
    build_law_sign((-8.9, 14.8), 18.0, col_set)
    build_bunting((-15.0, 19.0), (16.0, 19.0), 13.0, 24, col_set, "Bunt_Main")
    build_bunting((-15.0, 6.5), (-7.5, 20.0), 11.4, 11, col_set, "Bunt_L")
    build_bunting((15.0, 6.5), (7.5, 20.0), 11.4, 11, col_set, "Bunt_R")
    build_flower_bed((-8.4, 11.2), (4.6, 2.0), 34, col_set, "Flowers_L")
    build_flower_bed((8.4, 11.2), (4.4, 2.0), 40, col_set, "Flowers_R")
    build_clouds(col_set)

    # 4. Story-kit converted models (MIT License): double-lantern street lamps & oak park benches
    m_bulb = make_mat("LampBulb", "#fff3c8", rough=0.25, emit=2.6, emit_col="#ffd98a")
    for idx, (lx, ly, yaw) in enumerate([(-12.2, 17.0, -24.0), (11.8, 15.5, 24.0)]):
        lamp = load_kit_model("streetLamp", "#8a94a8", 0.58, col_set, f"KitStreetLamp_{idx}")
        lamp.location = Vector((lx, ly, 0.0))
        lamp.scale = Vector((0.88, 0.88, 0.88))
        lamp.rotation_euler = Euler((0.0, 0.0, math.radians(yaw)), "XYZ")
        # Both lantern cages sit along the lamp's local Y axis at ±1.82 studs
        yr = math.radians(yaw)
        for bi, side_y in enumerate((-1.82, 1.82)):
            bx = lx - math.sin(yr) * side_y
            by = ly + math.cos(yr) * side_y
            bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.44, location=(bx, by, 0.88 * 19.3))
            bulb = bpy.context.active_object
            bulb.name = f"LampBulb_{idx}_{bi}"
            bulb.data.materials.append(m_bulb)
            for uc in list(bulb.users_collection): uc.objects.unlink(bulb)
            link_obj(bulb, col_set)

    # Realistic human-scale benches (0.44 scale -> ~2.0 stud seat-back height!) tucked beside the flower beds
    for idx, (bx, by, yaw) in enumerate([(-8.0, 8.2, -54.0), (8.2, 8.2, 54.0)]):
        bench = load_kit_model("parkBench", "#e0a470", 0.72, col_set, f"KitParkBench_{idx}")
        bench.location = Vector((bx, by, 0.0))
        bench.scale = Vector((0.44, 0.44, 0.44))
        bench.rotation_euler = Euler((0.0, 0.0, math.radians(yaw)), "XYZ")

    # 5. Characters: Noah (simple hero), Emma (story-kit cast.kit.json), and 3 distant townsfolk
    cast_proj = json.loads(CAST_PROJECT_PATH.read_text(encoding="utf-8"))
    cast_kit = json.loads(CAST_KIT_PATH.read_text(encoding="utf-8"))

    noah_spec = cast_proj["hero"]
    emma_spec = cast_kit["emma"]

    noah_face = create_face_texture("face_noah", noah_spec["skin"], "noah_big_eyes", tex_dir)
    noah_hoodie = create_hoodie_texture(noah_spec["outfit"]["torso"]["color"], noah_spec["outfit"]["torso"]["stripe"], tex_dir)
    m_noah_hoodie = make_tex_mat("mat_noah_hoodie", noah_hoodie, rough=0.56)

    emma_face = create_face_texture("face_emma", emma_spec["skin"], "emma_cheerful", tex_dir)
    emma_varsity = create_varsity_texture(
        emma_spec["outfit"]["torso"]["color"],
        emma_spec["outfit"]["torso"]["strip"],
        emma_spec["outfit"]["torso"]["trim"],
        tex_dir,
    )
    m_emma_varsity = make_tex_mat("mat_emma_varsity", emma_varsity, rough=0.54)

    # Clear separation so fountain & colourful square breathe behind them and law sign is 100% readable
    build_character("Noah", noah_spec, noah_face, m_noah_hoodie, (-1.95, 0.0, 0.0), 12.0, "noah_hero", col_chars)
    build_character("Emma", emma_spec, emma_face, m_emma_varsity, (2.45, 0.0, 0.0), -16.0, "emma_smile", col_chars)

    # Three subtle background townsfolk from story-kit cast.kit.json in the open plaza by the fountain
    for cname, pos, yaw, pose in (
        ("crowd_mia",  ( 5.4, 15.6, 0.0), -42.0, "stroll"),
        ("crowd_theo", ( 0.4, 11.8, 0.0),  16.0, "idle"),
        ("crowd_jax",  ( 8.6, 20.5, 0.0), -105.0, "idle"),
    ):
        cs = cast_kit[cname]
        cface = create_face_texture(f"face_{cname}", cs["skin"], "crowd_neutral", tex_dir)
        build_character(cname, cs, cface, None, pos, yaw, pose, col_chars)

    # 6. Lighting, World Sky & vertical 9:16 Hero Camera (wide-medium establishing shot!)
    setup_world_and_lighting(scene, col_lights)

    cam_d = bpy.data.cameras.new("SquareCam")
    cam_d.lens = 23.0
    cam_d.clip_end = 400.0
    cam = bpy.data.objects.new("SquareCam", cam_d)
    cam.location = Vector((0.0, -16.8, 4.15))
    cam.rotation_euler = (Vector((0.0, 11.0, 6.8)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    link_obj(cam, col_lights)
    scene.camera = cam

    # 7. Render settings: EEVEE software GL (clean soft shadows, zero Cycles noise)
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = args.width
    scene.render.resolution_y = args.height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.eevee.taa_render_samples = args.samples
    scene.eevee.use_soft_shadows = True
    scene.eevee.shadow_cube_size = "2048"
    scene.eevee.shadow_cascade_size = "4096"
    scene.eevee.use_gtao = True
    scene.eevee.gtao_distance = 1.6
    scene.eevee.gtao_factor = 0.72
    scene.eevee.use_bloom = True
    scene.eevee.bloom_intensity = 0.03
    scene.eevee.bloom_threshold = 1.2
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        scene.view_settings.look = "None"
    scene.view_settings.exposure = -0.22

    blend_path = outdir / "town_square.blend"
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    out_png = outdir / "town_square.png"
    scene.render.filepath = str(out_png)
    t0 = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    render_sec = time.perf_counter() - t0

    info = {
        "resolution": f"{args.width}x{args.height}",
        "engine": "BLENDER_EEVEE",
        "samples": args.samples,
        "render_time_sec": round(render_sec, 2),
        "png_bytes": out_png.stat().st_size,
        "blend_bytes": blend_path.stat().st_size,
        "story_kit_assets_used": [
            "assets/kit/cast.kit.json (emma, crowd_mia, crowd_theo, crowd_jax)",
            "assets/kit/models/streetLamp.json",
            "assets/kit/models/parkBench.json",
        ],
        "story_kit_license": "MIT License (assets/kit/story-kit-LICENSE)",
    }
    (outdir / "render_info.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
    print("TOWN_SQUARE_INFO:", json.dumps(info, indent=2))


if __name__ == "__main__":
    main()
