"""Render the 20-second vertical 9:16 animation in Blender EEVEE.

Reads shot plan from studio/scripts/script_20s.json:
- Reuses our approved colourful Town Square & cast (Noah=jax, Emma=zoe, Liam=kai, Mayor=mayor)
- 30 fps, 720x1280, 600 frames
- Dynamic camera cut every ~2 seconds with smooth push-in
- Real character movement (arm gestures, waving, head nods/turns, subtle idle bounce)
- Dynamic 2D face expression swaps on every shot
"""
import argparse
import json
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import avatar_loader  # noqa: E402
import town_square  # noqa: E402


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--story-kit", required=True)
    ap.add_argument("--plan", default=os.path.join(HERE, "script_20s.json"))
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--res", default="720x1280")
    ap.add_argument("--samples", type=int, default=8)
    ap.add_argument("--frames", default=None, help="Optional slice like 1-150")
    return ap.parse_args(argv)


def set_face(story_kit_root, rig, face_name):
    node = rig.get("face_tex_node")
    if not node:
        return
    cand = os.path.join(story_kit_root, "assets", "generated", "faces", f"{face_name}.png")
    if not os.path.exists(cand):
        cand = os.path.join(story_kit_root, "assets", "generated", "faces_classic", f"{face_name}.png")
    if os.path.exists(cand):
        node.image = bpy.data.images.load(cand, check_existing=True)


def main():
    args = parse_args()
    with open(args.plan, "r", encoding="utf8") as f:
        plan = json.load(f)

    w, h = [int(x) for x in args.res.split("x")]
    fps = int(plan.get("fps", 30))
    total_frames = int(round(plan["duration_s"] * fps))

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.05

    ee = scene.eevee
    ee.taa_render_samples = args.samples
    for attr, val in (
        ("use_gtao", True),
        ("gtao_distance", 1.5),
        ("use_bloom", True),
        ("bloom_threshold", 0.92),
        ("bloom_intensity", 0.06),
        ("shadow_cascade_size", "2048"),
        ("shadow_cube_size", "1024"),
        ("use_soft_shadows", True),
    ):
        try:
            setattr(ee, attr, val)
        except Exception:
            pass

    town_square.build_town_square(args.story_kit)
    town_square.setup_day_lighting_and_world(scene)

    noah = avatar_loader.import_avatar(args.story_kit, "jax", name="noah", face_override="grin")
    emma = avatar_loader.import_avatar(args.story_kit, "zoe", name="emma", face_override="joy")
    mayor = avatar_loader.import_avatar(args.story_kit, "mayor", name="mayor_bg", face_override="smug")
    liam = avatar_loader.import_avatar(args.story_kit, "kai", name="liam_bg", face_override="shock")

    avatar_loader.place_avatar(noah, (-1.85, 1.2, 0.0), yaw_deg=162)
    avatar_loader.place_avatar(emma, (1.85, 1.4, 0.0), yaw_deg=-160)
    avatar_loader.place_avatar(mayor, (0.0, 9.6, 0.0), yaw_deg=180)
    avatar_loader.place_avatar(liam, (5.2, 10.6, 0.0), yaw_deg=-155)

    cam_data = bpy.data.cameras.new("MainCam")
    cam_data.clip_start = 0.1
    cam_data.clip_end = 300.0
    cam_obj = bpy.data.objects.new("MainCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    os.makedirs(args.outdir, exist_ok=True)
    f_start, f_end = 1, total_frames
    if args.frames:
        a, b = args.frames.split("-")
        f_start, f_end = int(a), int(b)

    shots = plan["shots"]
    current_shot_id = None

    for fno in range(f_start, f_end + 1):
        t = (fno - 1) / float(fps)
        shot = next((s for s in shots if s["start"] <= t < s["end"]), shots[-1])
        u = max(0.0, min(1.0, (t - shot["start"]) / max(0.001, shot["end"] - shot["start"])))

        # Swap expressions on shot change
        if shot["id"] != current_shot_id:
            current_shot_id = shot["id"]
            set_face(args.story_kit, noah, shot.get("noah_face", "grin"))
            set_face(args.story_kit, emma, shot.get("emma_face", "joy"))
            set_face(args.story_kit, mayor, shot.get("mayor_face", "smug"))
            set_face(args.story_kit, liam, shot.get("liam_face", "shock"))

        # Smooth camera push-in
        c0, c1 = Vector(shot["cam_from"]), Vector(shot["cam_to"])
        t0, t1 = Vector(shot["tgt_from"]), Vector(shot["tgt_to"])
        cam_pos = c0.lerp(c1, u)
        tgt_pos = t0.lerp(t1, u)
        cam_obj.location = cam_pos
        cam_obj.rotation_euler = (tgt_pos - cam_pos).to_track_quat("-Z", "Y").to_euler()
        cam_data.lens = float(shot.get("lens", 28.0))

        # Lively continuous acting & subtle bounce
        bounce = abs(math.sin(t * 5.2)) * 0.08
        avatar_loader.place_avatar(noah, (-1.85, 1.2, bounce), yaw_deg=162 + math.sin(t * 1.4) * 5.0)
        avatar_loader.place_avatar(emma, (1.85, 1.4, abs(math.sin(t * 4.8 + 0.9)) * 0.07), yaw_deg=-160 - math.sin(t * 1.3) * 5.0)
        avatar_loader.place_avatar(mayor, (0.0, 9.6, abs(math.sin(t * 2.8)) * 0.04), yaw_deg=180 + math.sin(t * 0.9) * 8.0)
        avatar_loader.place_avatar(liam, (5.2, 10.6, abs(math.sin(t * 6.5)) * 0.12), yaw_deg=-155 + math.sin(t * 2.2) * 10.0)

        avatar_loader.set_pose(noah, {
            "Head": (2 + math.sin(t * 3.8) * 5, 0, -10 + math.sin(t * 2.1) * 7),
            "Right Arm": (36 + math.sin(t * 4.2) * 20, 0, -16),
            "Left Arm": (-20 - math.sin(t * 4.2) * 14, 0, 12),
            "Right Leg": (8 * math.sin(t * 2.4), 0, 0),
            "Left Leg": (-8 * math.sin(t * 2.4), 0, 0),
        })
        wave = 112 + math.sin(t * 8.0) * 18.0
        avatar_loader.set_pose(emma, {
            "Head": (2 + math.sin(t * 3.5 + 0.7) * 5, 0, 6 + math.sin(t * 1.9) * 6),
            "Right Arm": (-16 + math.sin(t * 3.2) * 10, 0, -12),
            "Left Arm": (wave, 8, 34),
            "Right Leg": (-6 * math.sin(t * 2.1), 0, 0),
            "Left Leg": (6 * math.sin(t * 2.1), 0, 0),
        })
        avatar_loader.set_pose(mayor, {
            "Head": (math.sin(t * 2.0) * 4, 0, math.sin(t * 1.2) * 12),
            "Right Arm": (24 + math.sin(t * 2.6) * 12, 0, -10),
            "Left Arm": (-14 - math.sin(t * 2.6) * 12, 0, 10),
        })
        avatar_loader.set_pose(liam, {
            "Head": (math.sin(t * 5.0) * 6, 0, math.sin(t * 3.2) * 14),
            "Right Arm": (86 + math.sin(t * 7.0) * 22, 0, -20),
            "Left Arm": (82 - math.sin(t * 7.0) * 22, 0, 20),
        })

        scene.frame_set(fno)
        scene.render.filepath = os.path.join(args.outdir, f"frame_{fno:04d}.png")
        bpy.ops.render.render(write_still=True)

    print(f"Rendered frames {f_start}-{f_end} to {args.outdir}")


if __name__ == "__main__":
    main()
