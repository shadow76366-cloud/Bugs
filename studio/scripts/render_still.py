"""Render a single 9:16 preview still frame of Noah & Emma in the Town Square.

Usage:
    blender -b --python studio/scripts/render_still.py -- \
        --story-kit /path/to/third_party/story-kit \
        --out studio/previews/preview_raw.png \
        --res 720x1280 --samples 24
"""
import argparse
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
    ap.add_argument("--out", required=True)
    ap.add_argument("--res", default="720x1280")
    ap.add_argument("--samples", type=int, default=24)
    return ap.parse_args(argv)


def setup_camera(scene, loc, target, lens=34.0, dof_dist=None, fstop=3.8):
    cam_data = bpy.data.cameras.new("MainCam")
    cam_data.lens = lens
    cam_data.clip_start = 0.1
    cam_data.clip_end = 300.0
    if dof_dist is not None:
        cam_data.dof.use_dof = True
        cam_data.dof.focus_distance = dof_dist
        cam_data.dof.aperture_fstop = fstop
    cam_obj = bpy.data.objects.new("MainCam", cam_data)
    scene.collection.objects.link(cam_obj)
    cam_obj.location = Vector(loc)
    direction = Vector(target) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj
    return cam_obj


def main():
    args = parse_args()
    w, h = [int(x) for x in args.res.split("x")]

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.render.resolution_percentage = 100
    scene.render.fps = 30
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

    # Build town square and warm daylight
    town_square.build_town_square(args.story_kit)
    town_square.setup_day_lighting_and_world(scene)

    # Import Noah (jax) and Emma (zoe) large in the foreground, angled toward each other & camera
    noah = avatar_loader.import_avatar(args.story_kit, "jax", name="noah", face_override="grin")
    avatar_loader.place_avatar(noah, (-1.85, 1.2, 0.0), yaw_deg=162)
    avatar_loader.set_pose(noah, {
        "Head": (2, 0, -10),
        "Right Arm": (36, 0, -16),
        "Left Arm": (-20, 0, 12),
        "Right Leg": (8, 0, 0),
        "Left Leg": (-8, 0, 0),
    })

    emma = avatar_loader.import_avatar(args.story_kit, "zoe", name="emma", face_override="joy")
    avatar_loader.place_avatar(emma, (1.85, 1.4, 0.0), yaw_deg=-160)
    avatar_loader.set_pose(emma, {
        "Head": (2, 0, 6),
        "Right Arm": (-16, 0, -12),
        "Left Arm": (112, 8, 34),   # friendly wave clear of face!
        "Right Leg": (-8, 0, 0),
        "Left Leg": (8, 0, 0),
    })

    # Background townsfolk extras cleanly visible without crowding hero faces
    mayor = avatar_loader.import_avatar(args.story_kit, "mayor", name="mayor_bg", face_override="smug")
    avatar_loader.place_avatar(mayor, (0.0, 9.6, 0.0), yaw_deg=180)
    avatar_loader.set_pose(mayor, {"Right Arm": (24, 0, -10), "Left Arm": (-14, 0, 10)})

    liam = avatar_loader.import_avatar(args.story_kit, "kai", name="liam_bg", face_override="shock")
    avatar_loader.place_avatar(liam, (5.2, 10.6, 0.0), yaw_deg=-155)
    avatar_loader.set_pose(liam, {"Right Arm": (86, 0, -20), "Left Arm": (82, 0, 20)})

    # Closer framing: less empty floor, characters large, full law sign + full clock face inside frame
    cam_loc = (0.0, -8.8, 4.1)
    cam_target = (0.0, 4.0, 5.15)
    dist = (Vector(cam_target) - Vector(cam_loc)).length
    setup_camera(scene, cam_loc, cam_target, lens=24.5, dof_dist=dist, fstop=5.6)

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    scene.render.filepath = os.path.abspath(args.out)
    bpy.ops.render.render(write_still=True)
    print(f"Rendered still to {args.out}")


if __name__ == "__main__":
    main()
