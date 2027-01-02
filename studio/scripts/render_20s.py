"""Render the audio-synced vertical 9:16 animation in Blender EEVEE.

Reads timeline.json (generated from the real 1.3x Piper voice audio):
- Exact total_frames matching last_word_end + 0.5s
- Camera cuts, actions, and 2D face swaps locked to each spoken sentence
- Supports --chunk-idx (1..10) and --chunks (10) for even parallel rendering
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
    ap.add_argument("--plan", required=True, help="Audio-synced timeline.json")
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--res", default="720x1280")
    ap.add_argument("--samples", type=int, default=8)
    ap.add_argument("--chunk-idx", type=int, default=None)
    ap.add_argument("--chunks", type=int, default=10)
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


def apply_action(action, t, u, noah, emma, mayor, liam):
    # Subtle alive base poses
    noah_z = abs(math.sin(t * 5.0)) * 0.06
    emma_z = abs(math.sin(t * 4.7 + 0.8)) * 0.06
    mayor_z = abs(math.sin(t * 2.8)) * 0.04
    liam_z = abs(math.sin(t * 5.8)) * 0.07

    n_pose = {"Head": (2, 0, -10), "Right Arm": (30, 0, -14), "Left Arm": (-18, 0, 12), "Right Leg": (6, 0, 0), "Left Leg": (-6, 0, 0)}
    e_pose = {"Head": (2, 0, 6), "Right Arm": (-14, 0, -12), "Left Arm": (108 + math.sin(t * 7.5) * 18, 8, 34), "Right Leg": (-5, 0, 0), "Left Leg": (5, 0, 0)}
    m_pose = {"Head": (0, 0, math.sin(t * 1.4) * 10), "Right Arm": (24, 0, -10), "Left Arm": (-14, 0, 10)}
    l_pose = {"Head": (0, 0, math.sin(t * 2.5) * 10), "Right Arm": (60, 0, -18), "Left Arm": (56, 0, 18)}

    if action == "intro_wave":
        n_pose["Right Arm"] = (42 + math.sin(t * 6.0) * 18, 0, -16)
    elif action == "liam_panic":
        liam_z = abs(math.sin(t * 9.0)) * 0.16
        l_pose["Right Arm"] = (128 + math.sin(t * 11.0) * 20, 0, -24)
        l_pose["Left Arm"] = (124 - math.sin(t * 11.0) * 20, 0, 24)
        l_pose["Head"] = (math.sin(t * 8.0) * 8, 0, math.sin(t * 6.0) * 16)
    elif action == "mayor_smug":
        m_pose["Right Arm"] = (72 + math.sin(t * 3.0) * 12, 0, -14)
        m_pose["Head"] = (-4, 0, math.sin(t * 2.2) * 12)
    elif action == "sign_reveal":
        n_pose["Left Arm"] = (95, 0, 22)
    elif action == "everyone_shock":
        n_pose["Right Arm"] = (118, 0, -22)
        n_pose["Left Arm"] = (118, 0, 22)
        e_pose["Right Arm"] = (110, 0, -20)
        e_pose["Left Arm"] = (112, 0, 20)
        l_pose["Right Arm"] = (132, 0, -22)
        l_pose["Left Arm"] = (132, 0, 22)
    elif action == "noah_wave":
        n_pose["Right Arm"] = (116 + math.sin(t * 8.5) * 20, 0, -26)
        n_pose["Head"] = (2 + math.sin(t * 4.0) * 4, 0, -4)
    elif action == "noah_cheer":
        noah_z = abs(math.sin(t * 7.5)) * 0.18
        n_pose["Right Arm"] = (136 + math.sin(t * 7.0) * 14, 0, -18)
        n_pose["Left Arm"] = (136 - math.sin(t * 7.0) * 14, 0, 18)
    elif action == "noah_shrug":
        n_pose["Right Arm"] = (58, 0, -34)
        n_pose["Left Arm"] = (58, 0, 34)
        n_pose["Head"] = (6, 0, -8 + math.sin(t * 3.0) * 8)
    elif action == "emma_wave_crush":
        e_pose["Left Arm"] = (118 + math.sin(t * 8.5) * 22, 8, 34)
        n_pose["Head"] = (3, 0, -18)
        e_pose["Head"] = (3, 0, 16)

    avatar_loader.place_avatar(noah, (-1.85, 1.2, noah_z), yaw_deg=162 + math.sin(t * 1.4) * 4.0)
    avatar_loader.place_avatar(emma, (1.85, 1.4, emma_z), yaw_deg=-160 - math.sin(t * 1.3) * 4.0)
    avatar_loader.place_avatar(mayor, (0.0, 9.6, mayor_z), yaw_deg=180 + math.sin(t * 0.9) * 6.0)
    avatar_loader.place_avatar(liam, (5.2, 10.6, liam_z), yaw_deg=-155 + math.sin(t * 2.0) * 8.0)

    avatar_loader.set_pose(noah, n_pose)
    avatar_loader.set_pose(emma, e_pose)
    avatar_loader.set_pose(mayor, m_pose)
    avatar_loader.set_pose(liam, l_pose)


def main():
    args = parse_args()
    with open(args.plan, "r", encoding="utf8") as f:
        plan = json.load(f)

    w, h = [int(x) for x in args.res.split("x")]
    fps = int(plan.get("fps", 30))
    total_frames = int(plan["total_frames"])

    f_start, f_end = 1, total_frames
    if args.chunk_idx is not None:
        chunk_size = math.ceil(total_frames / float(args.chunks))
        f_start = (args.chunk_idx - 1) * chunk_size + 1
        f_end = min(total_frames, args.chunk_idx * chunk_size)
        if f_start > total_frames:
            print(f"Chunk {args.chunk_idx}/{args.chunks} has no frames (total={total_frames}); exiting cleanly.")
            return

    print(f"Rendering frames {f_start}-{f_end} of {total_frames} ({plan['duration_s']:.3f}s @ {fps}fps)")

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

    cam_data = bpy.data.cameras.new("MainCam")
    cam_data.clip_start = 0.1
    cam_data.clip_end = 300.0
    cam_obj = bpy.data.objects.new("MainCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    os.makedirs(args.outdir, exist_ok=True)
    shots = plan["shots"]
    current_shot_id = None

    for fno in range(f_start, f_end + 1):
        t = (fno - 1) / float(fps)
        shot = next((s for s in shots if s["start"] <= t < s["end"]), shots[-1])
        u = max(0.0, min(1.0, (t - shot["start"]) / max(0.001, shot["end"] - shot["start"])))

        if shot["id"] != current_shot_id:
            current_shot_id = shot["id"]
            set_face(args.story_kit, noah, shot.get("noah_face", "grin"))
            set_face(args.story_kit, emma, shot.get("emma_face", "joy"))
            set_face(args.story_kit, mayor, shot.get("mayor_face", "smug"))
            set_face(args.story_kit, liam, shot.get("liam_face", "shock"))

        c0, c1 = Vector(shot["cam_from"]), Vector(shot["cam_to"])
        t0, t1 = Vector(shot["tgt_from"]), Vector(shot["tgt_to"])
        cam_pos = c0.lerp(c1, u)
        tgt_pos = t0.lerp(t1, u)
        cam_obj.location = cam_pos
        cam_obj.rotation_euler = (tgt_pos - cam_pos).to_track_quat("-Z", "Y").to_euler()
        cam_data.lens = float(shot.get("lens", 28.0))

        apply_action(shot.get("action", "intro_wave"), t, u, noah, emma, mayor, liam)

        scene.frame_set(fno)
        scene.render.filepath = os.path.join(args.outdir, f"frame_{fno:04d}.png")
        bpy.ops.render.render(write_still=True)

    print(f"Rendered frames {f_start}-{f_end} to {args.outdir}")


if __name__ == "__main__":
    main()
