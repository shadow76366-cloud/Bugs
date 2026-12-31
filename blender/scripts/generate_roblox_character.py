#!/usr/bin/env python3
"""Procedural Roblox-compatible R15 blocky character generator, rigger, animator, and exporter.

Designed for headless Blender 4.0+ execution on Linux cloud VMs (no GUI, no numpy/PIL required).
Creates:
  - A stylized, beveled R15-proportioned blocky character (15 body parts + optional stylized hair/backpack)
  - Procedurally painted PNG textures (face + torso outfit) created with pure Python + bpy.data.images
  - Explicit per-face UVs so the face sits centered and crisp on the front (-Y) head panel
  - A clean 15-bone Roblox R15 armature hierarchy (HumanoidRootPart root, zero leaf bones on export)
  - Vertex-group skinning (1.0 rigid weight per R15 segment for authentic Roblox articulation)
  - Three NLA-ready procedural animation actions: Idle, Walk, Wave
  - Exports: .blend, .fbx (rigged + textures), .glb (rigged + textures + all animations),
             .obj/.mtl (static mesh), and per-action FBX animation clips in animations/*.fbx

Usage:
  blender --background --factory-startup --python blender/scripts/generate_roblox_character.py -- \
    --config blender/assets/characters/starter_r15/config.json \
    --outdir blender/assets/characters/starter_r15
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector


DEFAULT_CONFIG = {
    "name": "starter_r15",
    "display_name": "Cloud Runner (Starter R15)",
    "description": "Original reusable R15-proportioned blocky character template generated purely via Blender Python.",
    "colors": {
        "skin": "#f0c29e",
        "jacket": "#2c6ecb",
        "jacket_accent": "#f4b942",
        "undershirt": "#f4f6fa",
        "pants": "#252c3d",
        "shoes": "#e9edf2",
        "shoe_sole": "#1b1f29",
        "hair": "#2f2420",
        "hair_highlight": "#4a3830",
        "backpack": "#d95b43",
        "backpack_strap": "#3a3f4b",
        "eye_iris": "#24314a",
        "mouth": "#3a2323",
        "blush": "#e79b8b",
    },
    "hair_style": "swept",
    "include_backpack": True,
    "bevel_width": 0.055,
    "bevel_segments": 2,
    "fps": 30,
    "unit_note": "1 Blender unit = 1 Roblox stud (character height ~5.25 studs, feet at Z=0, facing -Y).",
}


def parse_args() -> Tuple[Optional[Path], Path]:
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    parser = argparse.ArgumentParser(description="Generate rigged & animated R15 character in Blender.")
    parser.add_argument("--config", type=Path, default=None, help="Optional JSON character config file.")
    parser.add_argument("--outdir", type=Path, required=True, help="Output directory for generated assets.")
    args = parser.parse_args(argv)
    return args.config, args.outdir


def hex_to_rgba(h: str, alpha: float = 1.0) -> Tuple[float, float, float, float]:
    """Convert #RRGGBB hex string (sRGB) to linear RGBA float tuple for Blender shaders."""
    s = h.strip().lstrip("#")
    if len(s) != 6:
        raise ValueError(f"Invalid hex color: {h}")
    vals = [int(s[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]

    def srgb_to_linear(c: float) -> float:
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return (srgb_to_linear(vals[0]), srgb_to_linear(vals[1]), srgb_to_linear(vals[2]), alpha)


def hex_to_srgb_bytes(h: str) -> Tuple[float, float, float]:
    """Convert #RRGGBB hex string to 0..1 sRGB float tuple for PNG image pixels."""
    s = h.strip().lstrip("#")
    return tuple(int(s[i : i + 2], 16) / 255.0 for i in (0, 2, 4))  # type: ignore[return-value]


def blend_pixel(
    buf: List[float],
    w: int,
    h: int,
    x: int,
    y: int,
    rgb: Tuple[float, float, float],
    alpha: float = 1.0,
) -> None:
    if not (0 <= x < w and 0 <= y < h) or alpha <= 0.0:
        return
    idx = (y * w + x) * 4
    inv = 1.0 - alpha
    buf[idx] = buf[idx] * inv + rgb[0] * alpha
    buf[idx + 1] = buf[idx + 1] * inv + rgb[1] * alpha
    buf[idx + 2] = buf[idx + 2] * inv + rgb[2] * alpha
    buf[idx + 3] = 1.0


def draw_rect(
    buf: List[float], w: int, h: int, x0: int, y0: int, x1: int, y1: int, rgb: Tuple[float, float, float], alpha: float = 1.0
) -> None:
    for y in range(max(0, y0), min(h, y1)):
        for x in range(max(0, x0), min(w, x1)):
            blend_pixel(buf, w, h, x, y, rgb, alpha)


def draw_ellipse(
    buf: List[float],
    w: int,
    h: int,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    rgb: Tuple[float, float, float],
    alpha: float = 1.0,
    aa: float = 1.2,
) -> None:
    x0 = max(0, int(cx - rx - aa - 1))
    x1 = min(w, int(cx + rx + aa + 2))
    y0 = max(0, int(cy - ry - aa - 1))
    y1 = min(h, int(cy + ry + aa + 2))
    for y in range(y0, y1):
        for x in range(x0, x1):
            dx = (x + 0.5 - cx) / rx
            dy = (y + 0.5 - cy) / ry
            d = math.sqrt(dx * dx + dy * dy)
            if d <= 1.0:
                blend_pixel(buf, w, h, x, y, rgb, alpha)
            elif d <= 1.0 + aa / max(1.0, min(rx, ry)):
                t = 1.0 - (d - 1.0) / (aa / max(1.0, min(rx, ry)))
                blend_pixel(buf, w, h, x, y, rgb, alpha * max(0.0, min(1.0, t)))


def draw_arc_smile(
    buf: List[float],
    w: int,
    h: int,
    cx: float,
    cy: float,
    radius: float,
    thickness: float,
    angle_start_deg: float,
    angle_end_deg: float,
    rgb: Tuple[float, float, float],
) -> None:
    x0 = max(0, int(cx - radius - thickness - 2))
    x1 = min(w, int(cx + radius + thickness + 3))
    y0 = max(0, int(cy - radius - thickness - 2))
    y1 = min(h, int(cy + radius + thickness + 3))
    for y in range(y0, y1):
        for x in range(x0, x1):
            dx = x + 0.5 - cx
            dy = y + 0.5 - cy
            dist = math.sqrt(dx * dx + dy * dy)
            ang = math.degrees(math.atan2(dy, dx)) % 360.0
            if angle_start_deg <= ang <= angle_end_deg:
                err = abs(dist - radius)
                if err <= thickness * 0.5:
                    blend_pixel(buf, w, h, x, y, rgb, 1.0)
                elif err <= thickness * 0.5 + 1.1:
                    blend_pixel(buf, w, h, x, y, rgb, max(0.0, 1.0 - (err - thickness * 0.5) / 1.1))


def draw_thick_line(
    buf: List[float],
    w: int,
    h: int,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    thickness: float,
    rgb: Tuple[float, float, float],
) -> None:
    min_x = max(0, int(min(x0, x1) - thickness - 2))
    max_x = min(w, int(max(x0, x1) + thickness + 3))
    min_y = max(0, int(min(y0, y1) - thickness - 2))
    max_y = min(h, int(max(y0, y1) + thickness + 3))
    vx, vy = x1 - x0, y1 - y0
    seg_len2 = vx * vx + vy * vy + 1e-8
    for y in range(min_y, max_y):
        for x in range(min_x, max_x):
            px, py = x + 0.5, y + 0.5
            t = max(0.0, min(1.0, ((px - x0) * vx + (py - y0) * vy) / seg_len2))
            proj_x = x0 + t * vx
            proj_y = y0 + t * vy
            dist = math.sqrt((px - proj_x) ** 2 + (py - proj_y) ** 2)
            if dist <= thickness * 0.5:
                blend_pixel(buf, w, h, x, y, rgb, 1.0)
            elif dist <= thickness * 0.5 + 1.0:
                blend_pixel(buf, w, h, x, y, rgb, max(0.0, 1.0 - (dist - thickness * 0.5)))


def create_face_texture(colors: Dict[str, str], tex_dir: Path) -> bpy.types.Image:
    """Create a crisp 512x512 stylized Roblox face PNG (origin bottom-left in Blender image buffer)."""
    w = h = 512
    skin = hex_to_srgb_bytes(colors["skin"])
    iris = hex_to_srgb_bytes(colors["eye_iris"])
    mouth = hex_to_srgb_bytes(colors["mouth"])
    brow = hex_to_srgb_bytes(colors["hair"])
    blush = hex_to_srgb_bytes(colors["blush"])
    white = (0.98, 0.98, 0.99)
    pupil = (0.06, 0.07, 0.10)

    buf = [skin[0], skin[1], skin[2], 1.0] * (w * h)

    # Soft cheek blush (Blender pixel y=0 is bottom, y=511 is top)
    draw_ellipse(buf, w, h, 128, 224, 34, 18, blush, alpha=0.35, aa=12.0)
    draw_ellipse(buf, w, h, 384, 224, 34, 18, blush, alpha=0.35, aa=12.0)

    # Expressive oval eyes with sclera rim, iris, pupil, and bright catchlights
    for cx in (176, 336):
        draw_ellipse(buf, w, h, cx, 286, 36, 46, (0.14, 0.15, 0.20), aa=2.0)
        draw_ellipse(buf, w, h, cx, 286, 32, 42, white, aa=1.5)
        draw_ellipse(buf, w, h, cx, 282, 24, 33, iris, aa=1.5)
        draw_ellipse(buf, w, h, cx, 282, 14, 20, pupil, aa=1.2)
        draw_ellipse(buf, w, h, cx - 9, 300, 9, 10, white, aa=1.0)
        draw_ellipse(buf, w, h, cx + 10, 267, 4.5, 4.5, white, alpha=0.85, aa=1.0)

    # Friendly confident eyebrows
    draw_thick_line(buf, w, h, 134, 358, 208, 364, 13, brow)
    draw_thick_line(buf, w, h, 304, 364, 378, 358, 13, brow)

    # Crisp friendly smile (lower arc centered on face; 270 deg is straight down in Blender image coords)
    draw_arc_smile(buf, w, h, 256, 238, 62, 13, 224, 316, mouth)

    # Save PNG cleanly
    out_path = tex_dir / "face.png"
    img = bpy.data.images.new("char_face", width=w, height=h, alpha=True)
    img.pixels.foreach_set(buf)
    img.filepath_raw = str(out_path)
    img.file_format = "PNG"
    img.save()
    img.pack()
    return img


def create_torso_texture(colors: Dict[str, str], tex_dir: Path) -> bpy.types.Image:
    """Create a 512x512 stylized jacket front/back texture with stripe, zipper, collar, and pocket."""
    w = h = 512
    jacket = hex_to_srgb_bytes(colors["jacket"])
    accent = hex_to_srgb_bytes(colors["jacket_accent"])
    shirt = hex_to_srgb_bytes(colors["undershirt"])
    dark = tuple(max(0.0, c * 0.62) for c in jacket)
    zipper = (0.78, 0.81, 0.86)

    buf = [jacket[0], jacket[1], jacket[2], 1.0] * (w * h)

    # Hem ribbing band at bottom
    draw_rect(buf, w, h, 0, 0, w, 46, dark)
    draw_rect(buf, w, h, 0, 46, w, 58, accent)

    # Diagonal-free bold athletic stripe across upper chest
    draw_rect(buf, w, h, 0, 310, w, 366, accent)
    draw_rect(buf, w, h, 0, 294, w, 310, shirt)

    # Inner undershirt V-panel at center top (collar opening)
    for y in range(405, h):
        spread = int((y - 405) * 0.72)
        draw_rect(buf, w, h, 256 - spread, y, 256 + spread, y + 1, shirt)

    # Center jacket seam + metallic zipper + pull tab
    draw_rect(buf, w, h, 248, 0, 264, 412, dark)
    draw_rect(buf, w, h, 253, 0, 259, 412, zipper)
    draw_rect(buf, w, h, 249, 360, 263, 392, (0.92, 0.94, 0.96))

    # Subtle side pocket flaps
    draw_rect(buf, w, h, 64, 128, 178, 140, dark)
    draw_rect(buf, w, h, 334, 128, 448, 140, dark)
    draw_rect(buf, w, h, 64, 96, 178, 128, tuple(max(0.0, c * 0.86) for c in jacket))
    draw_rect(buf, w, h, 334, 96, 448, 128, tuple(max(0.0, c * 0.86) for c in jacket))

    # Small chest emblem badge
    draw_ellipse(buf, w, h, 376, 338, 22, 22, shirt, aa=1.5)
    draw_ellipse(buf, w, h, 376, 338, 12, 12, jacket, aa=1.2)

    # Collar edge shadow
    draw_rect(buf, w, h, 0, h - 18, w, h, dark, alpha=0.45)

    out_path = tex_dir / "torso.png"
    img = bpy.data.images.new("char_torso", width=w, height=h, alpha=True)
    img.pixels.foreach_set(buf)
    img.filepath_raw = str(out_path)
    img.file_format = "PNG"
    img.save()
    img.pack()
    return img


def make_solid_material(name: str, hex_color: str, roughness: float = 0.45, metallic: float = 0.0) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    assert bsdf is not None
    bsdf.inputs["Base Color"].default_value = hex_to_rgba(hex_color)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.42
    return mat


def make_textured_material(name: str, image: bpy.types.Image, roughness: float = 0.45) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    assert bsdf is not None
    bsdf.inputs["Roughness"].default_value = roughness
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.35
    tex = nodes.new(type="ShaderNodeTexImage")
    tex.image = image
    tex.extension = "EXTEND"
    tex.location = (-360, 260)
    links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def make_beveled_box(
    name: str,
    size: Tuple[float, float, float],
    center: Tuple[float, float, float],
    bevel_width: float,
    bevel_segments: int,
    material: bpy.types.Material,
    front_material: Optional[bpy.types.Material] = None,
    front_uv: bool = False,
    back_uv: bool = False,
    collection: Optional[bpy.types.Collection] = None,
) -> bpy.types.Object:
    """Create a beveled box centered at `center` with optional explicit front (-Y) / back (+Y) UV mapping."""
    sx, sy, sz = size
    cx, cy, cz = center
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((sx, sy, sz, 1.0)))

    # Assign material indices and UVs BEFORE beveling if clean planar face mapping is needed,
    # or create UV layer and project front/back quads onto [0,1]x[0,1].
    if bevel_width > 0.0:
        eff_bevel = min(bevel_width, min(sx, sy, sz) * 0.22)
        bmesh.ops.bevel(
            bm,
            geom=list(bm.edges),
            offset=eff_bevel,
            segments=bevel_segments,
            affect="EDGES",
            clamp_overlap=True,
            profile=0.55,
        )

    uv_layer = bm.loops.layers.uv.new("UVMap")
    half_x, half_y, half_z = sx * 0.5, sy * 0.5, sz * 0.5
    inner_x = max(0.05, half_x - bevel_width * 0.9)
    inner_z = max(0.05, half_z - bevel_width * 0.9)

    for face in bm.faces:
        # Smooth bevels visually while keeping flat faces crisp
        face.smooth = True
        n = face.normal
        # Front face faces -Y
        is_front_panel = n.y < -0.95 and abs(face.calc_center_median().y + half_y) < 0.05
        is_back_panel = n.y > 0.95 and abs(face.calc_center_median().y - half_y) < 0.05

        if front_material is not None and is_front_panel:
            face.material_index = 1
        elif front_material is not None and back_uv and is_back_panel:
            face.material_index = 1
        else:
            face.material_index = 0

        for loop in face.loops:
            co = loop.vert.co
            if (front_uv and is_front_panel) or (back_uv and is_back_panel):
                # Map full inner panel cleanly onto [0, 1] x [0, 1]
                # Viewed from front (-Y looking toward +Y), viewer's left is -X, right is +X.
                if is_front_panel:
                    u = (co.x + half_x) / sx
                else:
                    u = (half_x - co.x) / sx
                v = (co.z + half_z) / sz
                loop[uv_layer].uv = (max(0.0, min(1.0, u)), max(0.0, min(1.0, v)))
            else:
                # Simple box projection for side faces / solid parts (avoids zero-area UVs)
                if abs(n.x) >= abs(n.y) and abs(n.x) >= abs(n.z):
                    loop[uv_layer].uv = ((co.y + half_y) / sy, (co.z + half_z) / sz)
                elif abs(n.y) >= abs(n.z):
                    loop[uv_layer].uv = ((co.x + half_x) / sx, (co.z + half_z) / sz)
                else:
                    loop[uv_layer].uv = ((co.x + half_x) / sx, (co.y + half_y) / sy)
                _ = (inner_x, inner_z)

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = (cx, cy, cz)
    obj.data.materials.append(material)
    if front_material is not None:
        obj.data.materials.append(front_material)
    if collection is not None:
        collection.objects.link(obj)
    else:
        bpy.context.scene.collection.objects.link(obj)
    return obj


def build_hair_objects(
    style: str,
    colors: Dict[str, str],
    bevel_segments: int,
    collection: bpy.types.Collection,
) -> List[bpy.types.Object]:
    """Build stylized blocky hair tufts attached to the Head bone."""
    hair_mat = make_solid_material("mat_hair", colors["hair"], roughness=0.62)
    hi_mat = make_solid_material("mat_hair_highlight", colors["hair_highlight"], roughness=0.58)
    parts: List[bpy.types.Object] = []

    if style == "bald":
        return parts

    # Base cap sitting over top/back of Head (Head is 1.24x1.24x1.24 centered at Z=4.64 -> top Z=5.26)
    parts.append(
        make_beveled_box(
            "HairCap",
            (1.36, 1.36, 0.34),
            (0.0, 0.04, 5.18),
            0.08,
            bevel_segments,
            hair_mat,
            collection=collection,
        )
    )
    parts.append(
        make_beveled_box(
            "HairBack",
            (1.34, 0.36, 0.96),
            (0.0, 0.56, 4.74),
            0.07,
            bevel_segments,
            hair_mat,
            collection=collection,
        )
    )
    # Left / right sideburns framing the head
    parts.append(
        make_beveled_box(
            "HairSide_R",
            (0.24, 0.92, 0.62),
            (-0.62, 0.16, 4.86),
            0.05,
            bevel_segments,
            hair_mat,
            collection=collection,
        )
    )
    parts.append(
        make_beveled_box(
            "HairSide_L",
            (0.24, 0.92, 0.62),
            (0.62, 0.16, 4.86),
            0.05,
            bevel_segments,
            hair_mat,
            collection=collection,
        )
    )
    # Swept front bangs + highlight tuft
    bang = make_beveled_box(
        "HairBangs",
        (1.06, 0.36, 0.28),
        (0.08, -0.52, 5.12),
        0.07,
        bevel_segments,
        hair_mat,
        collection=collection,
    )
    bang.rotation_euler = Euler((0.18, -0.14, 0.08), "XYZ")
    parts.append(bang)

    tuft = make_beveled_box(
        "HairHighlightTuft",
        (0.56, 0.52, 0.22),
        (-0.22, -0.34, 5.34),
        0.06,
        bevel_segments,
        hi_mat,
        collection=collection,
    )
    tuft.rotation_euler = Euler((0.12, 0.22, -0.12), "XYZ")
    parts.append(tuft)
    return parts


def build_backpack_objects(
    colors: Dict[str, str],
    bevel_segments: int,
    collection: bpy.types.Collection,
) -> List[bpy.types.Object]:
    bag_mat = make_solid_material("mat_backpack", colors["backpack"], roughness=0.55)
    strap_mat = make_solid_material("mat_strap", colors["backpack_strap"], roughness=0.65)
    accent_mat = make_solid_material("mat_bag_accent", colors["jacket_accent"], roughness=0.45)

    parts = [
        make_beveled_box("BackpackMain", (1.42, 0.66, 1.38), (0.0, 0.84, 3.22), 0.11, bevel_segments, bag_mat, collection=collection),
        make_beveled_box("BackpackPocket", (1.08, 0.28, 0.68), (0.0, 1.22, 2.94), 0.08, bevel_segments, accent_mat, collection=collection),
        make_beveled_box("BackpackStrap_R", (0.24, 1.08, 0.12), (-0.64, 0.02, 4.02), 0.03, bevel_segments, strap_mat, collection=collection),
        make_beveled_box("BackpackStrap_L", (0.24, 1.08, 0.12), (0.64, 0.02, 4.02), 0.03, bevel_segments, strap_mat, collection=collection),
    ]
    return parts


def build_r15_armature(name: str, collection: bpy.types.Collection) -> bpy.types.Object:
    """Create a 15-bone Roblox R15-compatible armature (NO leaf bones).

    Facing -Y in Blender, Z up, feet resting on Z=0.
    """
    arm_data = bpy.data.armatures.new(f"{name}_Armature")
    arm_obj = bpy.data.objects.new(name, arm_data)
    collection.objects.link(arm_obj)

    bpy.context.view_layer.objects.active = arm_obj
    arm_obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")

    eb = arm_data.edit_bones

    def add_bone(
        bname: str,
        head: Tuple[float, float, float],
        tail: Tuple[float, float, float],
        parent_name: Optional[str] = None,
        use_connect: bool = False,
        roll: float = 0.0,
    ) -> bpy.types.EditBone:
        b = eb.new(bname)
        b.head = Vector(head)
        b.tail = Vector(tail)
        b.roll = roll
        if parent_name:
            b.parent = eb[parent_name]
            b.use_connect = use_connect
        return b

    # Core spine chain
    add_bone("HumanoidRootPart", (0.0, 0.0, 2.02), (0.0, 0.0, 2.42))
    add_bone("LowerTorso", (0.0, 0.0, 2.02), (0.0, 0.0, 2.44), "HumanoidRootPart", False)
    add_bone("UpperTorso", (0.0, 0.0, 2.44), (0.0, 0.0, 4.00), "LowerTorso", True)
    add_bone("Head", (0.0, 0.0, 4.00), (0.0, 0.0, 5.26), "UpperTorso", True)

    # Arms (viewer's left is character's right at -X)
    for side, sx in (("Right", -1.52), ("Left", 1.52)):
        add_bone(f"{side}UpperArm", (sx, 0.0, 3.82), (sx, 0.0, 3.12), "UpperTorso", False)
        add_bone(f"{side}LowerArm", (sx, 0.0, 3.12), (sx, 0.0, 2.30), f"{side}UpperArm", True)
        add_bone(f"{side}Hand", (sx, 0.0, 2.30), (sx, 0.0, 1.98), f"{side}LowerArm", True)

    # Legs (hip pivots at Z=2.02, feet resting on Z=0.0)
    for side, sx in (("Right", -0.52), ("Left", 0.52)):
        add_bone(f"{side}UpperLeg", (sx, 0.0, 2.02), (sx, 0.0, 1.15), "LowerTorso", False)
        add_bone(f"{side}LowerLeg", (sx, 0.0, 1.15), (sx, 0.0, 0.30), f"{side}UpperLeg", True)
        add_bone(f"{side}Foot", (sx, 0.0, 0.30), (sx, -0.30, 0.04), f"{side}LowerLeg", True)

    bpy.ops.object.mode_set(mode="OBJECT")
    arm_data.display_type = "OCTAHEDRAL"
    arm_obj.show_in_front = False
    return arm_obj


def attach_rigid_to_bone(mesh_obj: bpy.types.Object, arm_obj: bpy.types.Object, bone_name: str) -> None:
    """Bind mesh to Armature modifier with 100% weight on `bone_name` (Roblox skinned-mesh compatible)."""
    vg = mesh_obj.vertex_groups.get(bone_name) or mesh_obj.vertex_groups.new(name=bone_name)
    all_verts = [v.index for v in mesh_obj.data.vertices]
    vg.add(all_verts, 1.0, "REPLACE")

    # Apply world placement into mesh relative to armature origin cleanly
    mesh_obj.parent = arm_obj
    mod = mesh_obj.modifiers.new(name="Armature", type="ARMATURE")
    mod.object = arm_obj
    mod.use_vertex_groups = True


def key_rot(pb: bpy.types.PoseBone, frame: int, xyz_deg: Tuple[float, float, float]) -> None:
    pb.rotation_mode = "XYZ"
    pb.rotation_euler = Euler(tuple(math.radians(a) for a in xyz_deg), "XYZ")
    pb.keyframe_insert(data_path="rotation_euler", frame=frame)


def key_loc(pb: bpy.types.PoseBone, frame: int, loc: Tuple[float, float, float]) -> None:
    pb.location = Vector(loc)
    pb.keyframe_insert(data_path="location", frame=frame)


def set_interpolation(action: bpy.types.Action, interp: str = "BEZIER") -> None:
    for fc in action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = interp


def reset_pose(arm_obj: bpy.types.Object) -> None:
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = (0.0, 0.0, 0.0)
        pb.location = (0.0, 0.0, 0.0)
        pb.scale = (1.0, 1.0, 1.0)


def create_animations(arm_obj: bpy.types.Object, fps: int = 30) -> Dict[str, bpy.types.Action]:
    """Generate three looping procedural R15 animation actions: Idle, Walk, Wave."""
    if not arm_obj.animation_data:
        arm_obj.animation_data_create()

    actions: Dict[str, bpy.types.Action] = {}
    pbs = arm_obj.pose.bones

    # 1. IDLE (60 frames = 2.0s subtle breathing & head glance)
    idle = bpy.data.actions.new("Idle")
    idle.use_fake_user = True
    arm_obj.animation_data.action = idle
    reset_pose(arm_obj)
    for f, dz, spine_x, head_x, head_z, arm_z in (
        (1, 0.00, 0.0, 0.0, 0.0, 3.0),
        (16, 0.03, 1.8, -1.8, 3.0, 6.0),
        (31, 0.06, 2.8, -2.5, 0.0, 7.5),
        (46, 0.03, 1.5, -1.0, -3.5, 5.5),
        (60, 0.00, 0.0, 0.0, 0.0, 3.0),
    ):
        key_loc(pbs["LowerTorso"], f, (0.0, 0.0, dz))
        key_rot(pbs["UpperTorso"], f, (spine_x, 0.0, 0.0))
        key_rot(pbs["Head"], f, (head_x, 0.0, head_z))
        key_rot(pbs["RightUpperArm"], f, (0.0, -arm_z, 0.0))
        key_rot(pbs["LeftUpperArm"], f, (0.0, arm_z, 0.0))
        key_rot(pbs["RightLowerArm"], f, (6.0, 0.0, 0.0))
        key_rot(pbs["LeftLowerArm"], f, (6.0, 0.0, 0.0))
        for side in ("Right", "Left"):
            key_rot(pbs[f"{side}UpperLeg"], f, (0.0, 0.0, 0.0))
            key_rot(pbs[f"{side}LowerLeg"], f, (0.0, 0.0, 0.0))
            key_rot(pbs[f"{side}Foot"], f, (0.0, 0.0, 0.0))
    set_interpolation(idle)
    idle.frame_range = (1, 60)
    actions["Idle"] = idle

    # 2. WALK (30 frames = 1.0s crisp R15 stride cycle)
    walk = bpy.data.actions.new("Walk")
    walk.use_fake_user = True
    arm_obj.animation_data.action = walk
    reset_pose(arm_obj)
    walk_keys = [
        # f, hip_z, torso_twist_z, r_ul, l_ul, r_ll, l_ll, r_ua, l_ua, r_la, l_la
        (1, 0.00, -7, 36, -34, -10, -28, -32, 34, 24, 10),
        (8, 0.14, -2, 8, -6, -8, -46, -6, 6, 18, 16),
        (16, 0.00, 7, -34, 36, -28, -10, 34, -32, 10, 24),
        (23, 0.14, 2, -6, 8, -46, -8, 6, -6, 16, 18),
        (30, 0.00, -7, 36, -34, -10, -28, -32, 34, 24, 10),
    ]
    for f, hz, tz, rul, lul, rll, lll, rua, lua, rla, lla in walk_keys:
        key_loc(pbs["LowerTorso"], f, (0.0, 0.0, hz))
        key_rot(pbs["LowerTorso"], f, (4.0, 0.0, tz * 0.5))
        key_rot(pbs["UpperTorso"], f, (6.0, 0.0, tz))
        key_rot(pbs["Head"], f, (-4.0, 0.0, -tz * 0.8))
        key_rot(pbs["RightUpperLeg"], f, (rul, 0.0, 0.0))
        key_rot(pbs["LeftUpperLeg"], f, (lul, 0.0, 0.0))
        key_rot(pbs["RightLowerLeg"], f, (rll, 0.0, 0.0))
        key_rot(pbs["LeftLowerLeg"], f, (lll, 0.0, 0.0))
        key_rot(pbs["RightFoot"], f, (-rll * 0.35, 0.0, 0.0))
        key_rot(pbs["LeftFoot"], f, (-lll * 0.35, 0.0, 0.0))
        key_rot(pbs["RightUpperArm"], f, (rua, -5.0, 0.0))
        key_rot(pbs["LeftUpperArm"], f, (lua, 5.0, 0.0))
        key_rot(pbs["RightLowerArm"], f, (rla, 0.0, 0.0))
        key_rot(pbs["LeftLowerArm"], f, (lla, 0.0, 0.0))
    set_interpolation(walk)
    walk.frame_range = (1, 30)
    actions["Walk"] = walk

    # 3. WAVE (60 frames = 2.0s friendly greeting wave with head tilt & weight shift)
    wave = bpy.data.actions.new("Wave")
    wave.use_fake_user = True
    arm_obj.animation_data.action = wave
    reset_pose(arm_obj)
    wave_keys = [
        # f, hip_z, spine_y, head_y, head_z, l_ua_x, l_ua_y, l_la_x, l_la_y, r_ua_y
        (1, 0.00, 0, 0, 0, 0, 4, 8, 0, -4),
        (12, 0.05, -5, 6, 8, 128, 32, 18, 22, -10),
        (21, 0.06, -6, 8, 10, 134, 42, 22, -18, -11),
        (30, 0.05, -5, 8, 9, 132, 34, 18, 26, -10),
        (39, 0.06, -6, 8, 10, 134, 42, 22, -18, -11),
        (48, 0.05, -5, 6, 8, 128, 32, 18, 20, -10),
        (60, 0.00, 0, 0, 0, 0, 4, 8, 0, -4),
    ]
    for f, hz, sy, hy, hz_ang, luax, luay, llax, llay, ruay in wave_keys:
        key_loc(pbs["LowerTorso"], f, (0.0, 0.0, hz))
        key_rot(pbs["UpperTorso"], f, (0.0, sy, 4.0 if f in (12, 21, 30, 39, 48) else 0.0))
        key_rot(pbs["Head"], f, (-4.0, hy, hz_ang))
        key_rot(pbs["LeftUpperArm"], f, (luax, luay, 0.0))
        key_rot(pbs["LeftLowerArm"], f, (llax, llay, 0.0))
        key_rot(pbs["LeftHand"], f, (0.0, llay * 0.45, 0.0))
        key_rot(pbs["RightUpperArm"], f, (6.0, ruay, 0.0))
        key_rot(pbs["RightLowerArm"], f, (12.0, 0.0, 0.0))
        for side in ("Right", "Left"):
            key_rot(pbs[f"{side}UpperLeg"], f, (0.0, 0.0, 0.0))
            key_rot(pbs[f"{side}LowerLeg"], f, (0.0, 0.0, 0.0))
            key_rot(pbs[f"{side}Foot"], f, (0.0, 0.0, 0.0))
    set_interpolation(wave)
    wave.frame_range = (1, 60)
    actions["Wave"] = wave

    # Push each action onto its own muted NLA track so glTF exports all 3 animation clips cleanly
    for track_name in ("Idle", "Walk", "Wave"):
        act = actions[track_name]
        tr = arm_obj.animation_data.nla_tracks.new()
        tr.name = track_name
        strip = tr.strips.new(track_name, int(act.frame_range[0]), act)
        strip.action_frame_start = act.frame_range[0]
        strip.action_frame_end = act.frame_range[1]
        tr.mute = True

    reset_pose(arm_obj)
    arm_obj.animation_data.action = idle
    bpy.context.scene.frame_set(1)
    _ = fps
    return actions


def setup_studio_scene(scene: bpy.types.Scene, fps: int = 30) -> bpy.types.Collection:
    scene.render.fps = fps
    scene.frame_start = 1
    scene.frame_end = 120
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    # Clean studio world gradient-ish sky
    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.14, 0.18, 0.27, 1.0)
        bg.inputs["Strength"].default_value = 0.75

    # Studio backdrop floor (excluded from character exports!)
    studio_col = bpy.data.collections.new("Studio")
    scene.collection.children.link(studio_col)

    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=14.0, depth=0.2, location=(0.0, 0.0, -0.1))
    floor = bpy.context.active_object
    floor.name = "StudioFloor"
    floor_mat = make_solid_material("mat_studio_floor", "#2c3445", roughness=0.78)
    floor.data.materials.append(floor_mat)
    for col in list(floor.users_collection):
        col.objects.unlink(floor)
    studio_col.objects.link(floor)

    # 3-point lighting: warm key (front-left camera side), cool fill, crisp rim
    def add_area_light(lname: str, loc, target, energy: float, size: float, color):
        ldata = bpy.data.lights.new(lname, type="AREA")
        ldata.energy = energy
        ldata.size = size
        ldata.color = color
        lobj = bpy.data.objects.new(lname, ldata)
        lobj.location = Vector(loc)
        direction = Vector(target) - lobj.location
        lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        studio_col.objects.link(lobj)

    add_area_light("KeyLight", (-6.0, -8.0, 8.0), (0.0, 0.0, 2.8), 1100.0, 5.0, (1.0, 0.94, 0.85))
    add_area_light("FillLight", (7.5, -5.5, 4.5), (0.0, 0.0, 2.6), 420.0, 6.0, (0.72, 0.86, 1.0))
    add_area_light("RimLight", (2.0, 7.0, 7.5), (0.0, 0.0, 3.2), 750.0, 4.0, (0.90, 0.95, 1.0))

    # Camera framed on character front (-Y)
    cam_data = bpy.data.cameras.new("MainCamera")
    cam_data.lens = 45.0
    cam_obj = bpy.data.objects.new("MainCamera", cam_data)
    cam_obj.location = Vector((0.0, -10.8, 3.0))
    direction = Vector((0.0, 0.0, 2.65)) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    studio_col.objects.link(cam_obj)
    scene.camera = cam_obj

    # Configure Cycles CPU defaults (works cleanly headless without Xvfb/GPU)
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.use_denoising = False
    scene.cycles.samples = 24
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.03
    scene.render.resolution_x = 360
    scene.render.resolution_y = 640
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in scene.view_settings.bl_rna.properties["view_transform"].enum_items] else "Filmic"
    scene.view_settings.look = "None"
    return studio_col


def export_assets(
    arm_obj: bpy.types.Object,
    mesh_objs: List[bpy.types.Object],
    actions: Dict[str, bpy.types.Action],
    outdir: Path,
    char_name: str,
) -> Dict[str, str]:
    exported: Dict[str, str] = {}
    anim_dir = outdir / "animations"
    anim_dir.mkdir(parents=True, exist_ok=True)

    def select_character() -> None:
        bpy.ops.object.select_all(action="DESELECT")
        arm_obj.select_set(True)
        for o in mesh_objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = arm_obj

    # 1. Save master .blend file (with packed textures & Studio lights/camera)
    blend_path = outdir / f"{char_name}.blend"
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    exported["blend"] = str(blend_path)

    # 2. Export rigged character FBX (Roblox Studio 3D Importer compatible, NO leaf bones, embedded textures)
    # Mute NLA strips and assign Walk or Idle as active action for clean single-action main FBX
    for tr in arm_obj.animation_data.nla_tracks:
        tr.mute = True
    arm_obj.animation_data.action = actions["Idle"]
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = int(actions["Idle"].frame_range[1])

    select_character()
    fbx_path = outdir / f"{char_name}.fbx"
    bpy.ops.export_scene.fbx(
        filepath=str(fbx_path),
        use_selection=True,
        object_types={"ARMATURE", "MESH"},
        use_mesh_modifiers=True,
        mesh_smooth_type="FACE",
        add_leaf_bones=False,
        primary_bone_axis="Y",
        secondary_bone_axis="X",
        axis_forward="-Z",
        axis_up="Y",
        bake_anim=True,
        bake_anim_use_all_bones=True,
        bake_anim_use_nla_strips=False,
        bake_anim_use_all_actions=False,
        bake_anim_force_startend_keying=True,
        path_mode="COPY",
        embed_textures=True,
        apply_scale_options="FBX_SCALE_UNITS",
    )
    exported["fbx"] = str(fbx_path)

    # 3. Export individual Roblox Animation Editor FBX clips (Idle, Walk, Wave)
    for act_name, act in actions.items():
        reset_pose(arm_obj)
        arm_obj.animation_data.action = act
        bpy.context.scene.frame_start = int(act.frame_range[0])
        bpy.context.scene.frame_end = int(act.frame_range[1])
        bpy.context.scene.frame_set(int(act.frame_range[0]))
        select_character()
        clip_path = anim_dir / f"{act_name.lower()}.fbx"
        bpy.ops.export_scene.fbx(
            filepath=str(clip_path),
            use_selection=True,
            object_types={"ARMATURE", "MESH"},
            use_mesh_modifiers=True,
            mesh_smooth_type="FACE",
            add_leaf_bones=False,
            primary_bone_axis="Y",
            secondary_bone_axis="X",
            axis_forward="-Z",
            axis_up="Y",
            bake_anim=True,
            bake_anim_use_all_bones=True,
            bake_anim_use_nla_strips=False,
            bake_anim_use_all_actions=False,
            bake_anim_force_startend_keying=True,
            path_mode="COPY",
            embed_textures=True,
            apply_scale_options="FBX_SCALE_UNITS",
        )
        exported[f"fbx_anim_{act_name.lower()}"] = str(clip_path)

    # 4. Export GLB (glTF 2.0 binary with embedded textures + ALL NLA animation tracks!)
    reset_pose(arm_obj)
    arm_obj.animation_data.action = None
    for tr in arm_obj.animation_data.nla_tracks:
        tr.mute = False
    select_character()
    glb_path = outdir / f"{char_name}.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(glb_path),
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_yup=True,
        export_texcoords=True,
        export_normals=True,
        export_materials="EXPORT",
        export_skins=True,
        export_animations=True,
        export_animation_mode="NLA_TRACKS",
        export_nla_strips=True,
    )
    exported["glb"] = str(glb_path)

    # Restore neutral Idle pose for OBJ static export
    for tr in arm_obj.animation_data.nla_tracks:
        tr.mute = True
    reset_pose(arm_obj)
    arm_obj.animation_data.action = actions["Idle"]
    bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()

    # 5. Export static OBJ + MTL backup (Blender 4.0 wm.obj_export API)
    bpy.ops.object.select_all(action="DESELECT")
    for o in mesh_objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = mesh_objs[0]
    obj_path = outdir / f"{char_name}.obj"
    mtl_path = outdir / f"{char_name}.mtl"
    bpy.ops.wm.obj_export(
        filepath=str(obj_path),
        export_selected_objects=True,
        export_materials=True,
        export_uv=True,
        export_normals=True,
        forward_axis="NEGATIVE_Z",
        up_axis="Y",
        path_mode="RELATIVE",
    )
    # Normalize Blender's packed-image relative paths (../../../face.png) to portable textures/*.png
    if mtl_path.exists():
        mtl_lines = mtl_path.read_text(encoding="utf-8").splitlines()
        fixed_lines = []
        for line in mtl_lines:
            if line.startswith("map_Kd ") and line.endswith("face.png"):
                fixed_lines.append("map_Kd textures/face.png")
            elif line.startswith("map_Kd ") and line.endswith("torso.png"):
                fixed_lines.append("map_Kd textures/torso.png")
            else:
                fixed_lines.append(line)
        mtl_path.write_text("\n".join(fixed_lines) + "\n", encoding="utf-8")
    exported["obj"] = str(obj_path)
    exported["mtl"] = str(mtl_path)
    return exported


def main() -> None:
    cfg_path, outdir = parse_args()
    cfg = json.loads(json.dumps(DEFAULT_CONFIG))
    if cfg_path is not None:
        user_cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        for k, v in user_cfg.items():
            if k == "colors" and isinstance(v, dict):
                cfg["colors"].update(v)
            else:
                cfg[k] = v

    outdir.mkdir(parents=True, exist_ok=True)
    tex_dir = outdir / "textures"
    tex_dir.mkdir(parents=True, exist_ok=True)

    # Save resolved config if none was provided
    resolved_cfg_path = outdir / "config.json"
    if cfg_path is None or cfg_path.resolve() != resolved_cfg_path.resolve():
        resolved_cfg_path.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")

    # Reset scene cleanly
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    fps = int(cfg.get("fps", 30))
    setup_studio_scene(scene, fps=fps)

    char_name = cfg["name"]
    colors = cfg["colors"]
    bv = float(cfg.get("bevel_width", 0.055))
    bs = int(cfg.get("bevel_segments", 2))

    char_col = bpy.data.collections.new(f"Character_{char_name}")
    scene.collection.children.link(char_col)

    # Generate crisp PNG textures procedurally (no PIL/numpy dependency)
    face_img = create_face_texture(colors, tex_dir)
    torso_img = create_torso_texture(colors, tex_dir)

    mat_skin = make_solid_material("mat_skin", colors["skin"], roughness=0.46)
    mat_face = make_textured_material("mat_face", face_img, roughness=0.42)
    mat_jacket = make_solid_material("mat_jacket", colors["jacket"], roughness=0.52)
    mat_torso = make_textured_material("mat_torso", torso_img, roughness=0.50)
    mat_pants = make_solid_material("mat_pants", colors["pants"], roughness=0.62)
    mat_shoes = make_solid_material("mat_shoes", colors["shoes"], roughness=0.40)
    mat_sole = make_solid_material("mat_shoe_sole", colors["shoe_sole"], roughness=0.72)

    # Build 15 standard Roblox R15 body parts (feet at Z=0, facing -Y)
    part_specs = [
        # (mesh_name, bone_name, size, center, base_mat, front_mat, front_uv, back_uv)
        ("Head", "Head", (1.24, 1.24, 1.24), (0.0, 0.0, 4.64), mat_skin, mat_face, True, False),
        ("UpperTorso", "UpperTorso", (2.00, 1.00, 1.56), (0.0, 0.0, 3.22), mat_jacket, mat_torso, True, True),
        ("LowerTorso", "LowerTorso", (1.96, 0.96, 0.42), (0.0, 0.0, 2.23), mat_pants, None, False, False),
        # Right arm (-X)
        ("RightUpperArm", "RightUpperArm", (0.94, 0.94, 0.88), (-1.52, 0.0, 3.56), mat_jacket, None, False, False),
        ("RightLowerArm", "RightLowerArm", (0.92, 0.92, 0.82), (-1.52, 0.0, 2.71), mat_jacket, None, False, False),
        ("RightHand", "RightHand", (0.88, 0.88, 0.32), (-1.52, 0.0, 2.14), mat_skin, None, False, False),
        # Left arm (+X)
        ("LeftUpperArm", "LeftUpperArm", (0.94, 0.94, 0.88), (1.52, 0.0, 3.56), mat_jacket, None, False, False),
        ("LeftLowerArm", "LeftLowerArm", (0.92, 0.92, 0.82), (1.52, 0.0, 2.71), mat_jacket, None, False, False),
        ("LeftHand", "LeftHand", (0.88, 0.88, 0.32), (1.52, 0.0, 2.14), mat_skin, None, False, False),
        # Right leg (-X)
        ("RightUpperLeg", "RightUpperLeg", (0.94, 0.94, 0.88), (-0.52, 0.0, 1.58), mat_pants, None, False, False),
        ("RightLowerLeg", "RightLowerLeg", (0.92, 0.92, 0.85), (-0.52, 0.0, 0.725), mat_pants, None, False, False),
        ("RightFoot", "RightFoot", (0.96, 1.12, 0.24), (-0.52, -0.08, 0.18), mat_shoes, None, False, False),
        # Left leg (+X)
        ("LeftUpperLeg", "LeftUpperLeg", (0.94, 0.94, 0.88), (0.52, 0.0, 1.58), mat_pants, None, False, False),
        ("LeftLowerLeg", "LeftLowerLeg", (0.92, 0.92, 0.85), (0.52, 0.0, 0.725), mat_pants, None, False, False),
        ("LeftFoot", "LeftFoot", (0.96, 1.12, 0.24), (0.52, -0.08, 0.18), mat_shoes, None, False, False),
    ]

    arm_obj = build_r15_armature(f"{char_name}_Rig", char_col)
    mesh_objs: List[bpy.types.Object] = []

    for mname, bname, sz, ctr, bmat, fmat, fuv, buv in part_specs:
        obj = make_beveled_box(mname, sz, ctr, bv, bs, bmat, fmat, fuv, buv, collection=char_col)
        attach_rigid_to_bone(obj, arm_obj, bname)
        mesh_objs.append(obj)

    # Dark rubber shoe soles (attached to Foot bones)
    for side, sx in (("Right", -0.52), ("Left", 0.52)):
        sole = make_beveled_box(
            f"{side}ShoeSole",
            (0.98, 1.14, 0.08),
            (sx, -0.08, 0.04),
            0.015,
            1,
            mat_sole,
            collection=char_col,
        )
        attach_rigid_to_bone(sole, arm_obj, f"{side}Foot")
        mesh_objs.append(sole)

    # Stylized blocky hair (attached to Head bone)
    for hobj in build_hair_objects(cfg.get("hair_style", "swept"), colors, bs, char_col):
        attach_rigid_to_bone(hobj, arm_obj, "Head")
        mesh_objs.append(hobj)

    # Optional backpack (attached to UpperTorso bone)
    if cfg.get("include_backpack", True):
        for bobj in build_backpack_objects(colors, bs, char_col):
            attach_rigid_to_bone(bobj, arm_obj, "UpperTorso")
            mesh_objs.append(bobj)

    # Generate procedural R15 animations (Idle, Walk, Wave)
    actions = create_animations(arm_obj, fps=fps)

    # Export all formats
    exported = export_assets(arm_obj, mesh_objs, actions, outdir, char_name)

    total_verts = sum(len(o.data.vertices) for o in mesh_objs)
    total_polys = sum(len(o.data.polygons) for o in mesh_objs)
    total_tris = sum(max(0, len(p.vertices) - 2) for o in mesh_objs for p in o.data.polygons)
    summary = {
        "name": char_name,
        "bones": len(arm_obj.data.bones),
        "bone_names": [b.name for b in arm_obj.data.bones],
        "meshes": len(mesh_objs),
        "vertices": total_verts,
        "polygons": total_polys,
        "triangles": total_tris,
        "animations": {k: [int(v.frame_range[0]), int(v.frame_range[1])] for k, v in actions.items()},
        "exports": exported,
    }
    print("GENERATE_SUMMARY:", json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
