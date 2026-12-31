#!/usr/bin/env python3
"""Headless rendering & animation benchmark script for generated Blender R15 characters.

Opens the saved .blend file and renders:
  - 4 turnaround stills (front, 3/4, side, back) -> assembled into previews/character_sheet.png
  - 4 animation pose stills (Idle, Walk A, Walk B, Wave) -> previews/animation_frames.png
  - A 90-frame (3.0 s @ 30 FPS) 9:16 vertical (360x640) MP4 demo -> previews/demo_animation.mp4
  - Prints measured render timings for Cycles CPU (and optional EEVEE check if requested).

Usage:
  blender --background blender/assets/characters/starter_r15/starter_r15.blend \
    --python blender/scripts/render_demo.py -- \
    --outdir blender/assets/characters/starter_r15/previews \
    --rig starter_r15_Rig
"""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import time
from pathlib import Path
from typing import List, Tuple

import bpy
from mathutils import Vector


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--outdir", type=Path, required=True)
    p.add_argument("--rig", type=str, required=True)
    p.add_argument("--samples", type=int, default=16)
    p.add_argument("--sheet-samples", type=int, default=32)
    p.add_argument("--video-frames", type=int, default=90)
    p.add_argument("--skip-video", action="store_true")
    p.add_argument("--engine", type=str, default="CYCLES", choices=["CYCLES", "BLENDER_EEVEE"])
    return p.parse_args(argv)


def aim_camera(cam: bpy.types.Object, loc: Tuple[float, float, float], target: Tuple[float, float, float], lens: float = 46.0) -> None:
    cam.data.lens = lens
    cam.location = Vector(loc)
    direction = Vector(target) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def configure_render(scene: bpy.types.Scene, engine: str, w: int, h: int, samples: int) -> None:
    scene.render.engine = engine
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    if engine == "CYCLES":
        scene.cycles.device = "CPU"
        scene.cycles.samples = samples
        scene.cycles.use_denoising = False
        scene.cycles.use_adaptive_sampling = True
        scene.cycles.adaptive_threshold = 0.04
        scene.cycles.max_bounces = 4
        scene.cycles.diffuse_bounces = 2
        scene.cycles.glossy_bounces = 2
    else:
        scene.eevee.taa_render_samples = max(16, samples)


def stitch_2x2(paths: List[Path], out_path: Path) -> None:
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-i", str(paths[0]),
        "-i", str(paths[1]),
        "-i", str(paths[2]),
        "-i", str(paths[3]),
        "-filter_complex",
        "[0:v][1:v]hstack=inputs=2[top];[2:v][3:v]hstack=inputs=2[bot];[top][bot]vstack=inputs=2",
        str(out_path),
    ]
    subprocess.run(cmd, check=True)


def main() -> None:
    args = parse_args()
    outdir: Path = args.outdir
    tmp_dir = outdir / "_tmp_frames"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    outdir.mkdir(parents=True, exist_ok=True)

    scene = bpy.context.scene
    cam = scene.camera
    arm = bpy.data.objects[args.rig]
    metrics = {"engine": args.engine, "samples": args.samples, "sheet_samples": args.sheet_samples}

    # Mute NLA tracks so direct action assignment controls the pose cleanly
    for tr in arm.animation_data.nla_tracks:
        tr.mute = True

    # 1. 4-view turnaround contact sheet (Front, 3/4, Side, Back)
    configure_render(scene, args.engine, 360, 480, args.sheet_samples)
    arm.animation_data.action = bpy.data.actions["Idle"]
    scene.frame_set(1)
    turn_views = [
        ("turn_front.png", (0.0, -9.6, 3.0), (0.0, 0.0, 2.75), 44.0),
        ("turn_threequarter.png", (-6.8, -7.2, 3.4), (0.0, 0.0, 2.75), 46.0),
        ("turn_side.png", (-9.8, 0.0, 3.0), (0.0, 0.0, 2.75), 44.0),
        ("turn_back.png", (0.0, 9.8, 3.2), (0.0, 0.0, 2.75), 44.0),
    ]
    turn_paths = []
    t0 = time.perf_counter()
    for fname, loc, tgt, lens in turn_views:
        aim_camera(cam, loc, tgt, lens)
        p = tmp_dir / fname
        scene.render.filepath = str(p)
        bpy.ops.render.render(write_still=True)
        turn_paths.append(p)
    turn_sec = time.perf_counter() - t0
    sheet_path = outdir / "character_sheet.png"
    stitch_2x2(turn_paths, sheet_path)
    metrics["turnaround_4x_360x480_sec"] = round(turn_sec, 2)

    # 2. 4-pose animation sheet (Idle f1, Walk f1, Walk f16, Wave f21)
    pose_specs = [
        ("pose_idle.png", "Idle", 1, (-3.6, -9.2, 3.1), (0.0, 0.0, 2.75)),
        ("pose_walk_a.png", "Walk", 1, (-6.8, -7.4, 3.0), (0.0, 0.0, 2.65)),
        ("pose_walk_b.png", "Walk", 16, (-6.8, -7.4, 3.0), (0.0, 0.0, 2.65)),
        ("pose_wave.png", "Wave", 21, (-2.8, -9.0, 3.2), (0.0, 0.0, 2.85)),
    ]
    pose_paths = []
    t1 = time.perf_counter()
    for fname, aname, fr, loc, tgt in pose_specs:
        arm.animation_data.action = bpy.data.actions[aname]
        scene.frame_set(fr)
        aim_camera(cam, loc, tgt, 44.0)
        p = tmp_dir / fname
        scene.render.filepath = str(p)
        bpy.ops.render.render(write_still=True)
        pose_paths.append(p)
    pose_sec = time.perf_counter() - t1
    anim_sheet_path = outdir / "animation_frames.png"
    stitch_2x2(pose_paths, anim_sheet_path)
    metrics["poses_4x_360x480_sec"] = round(pose_sec, 2)

    # 3. 9:16 vertical 360x640 @ 30 FPS demo animation (Wave for 45 frames, Walk for 45 frames with subtle orbit)
    if not args.skip_video:
        vid_dir = tmp_dir / "seq"
        vid_dir.mkdir(parents=True, exist_ok=True)
        configure_render(scene, args.engine, 360, 640, args.samples)
        n_frames = args.video_frames
        half = n_frames // 2
        t2 = time.perf_counter()
        for i in range(n_frames):
            angle = math.radians(-18.0 + 36.0 * (i / max(1, n_frames - 1)))
            if i < half:
                arm.animation_data.action = bpy.data.actions["Wave"]
                fr = 1 + int((i / max(1, half - 1)) * 59)
                scene.frame_set(fr)
                dist = 12.2 - 0.6 * (i / max(1, half - 1))
                tgt = (0.35, 0.0, 2.85)
            else:
                arm.animation_data.action = bpy.data.actions["Walk"]
                fr = 1 + ((i - half) * 2) % 30
                scene.frame_set(fr)
                dist = 11.2
                angle = math.radians(-38.0 + 18.0 * ((i - half) / max(1, n_frames - half - 1)))
                tgt = (0.0, 0.0, 2.65)
            cx = math.sin(angle) * dist
            cy = -math.cos(angle) * dist
            aim_camera(cam, (cx, cy, 3.15), tgt, 42.0)
            scene.render.filepath = str(vid_dir / f"frame_{i:04d}.png")
            bpy.ops.render.render(write_still=True)
        vid_render_sec = time.perf_counter() - t2
        mp4_path = outdir / "demo_animation.mp4"
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-framerate", "30",
                "-i", str(vid_dir / "frame_%04d.png"),
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart",
                str(mp4_path),
            ],
            check=True,
        )
        metrics["video_frames"] = n_frames
        metrics["video_res"] = "360x640"
        metrics["video_render_sec"] = round(vid_render_sec, 2)
        metrics["sec_per_frame"] = round(vid_render_sec / max(1, n_frames), 3)
        metrics["est_90s_2700f_minutes_single_vm"] = round((vid_render_sec / max(1, n_frames)) * 2700 / 60.0, 1)
        metrics["mp4_bytes"] = mp4_path.stat().st_size

    (outdir / "render_metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    print("RENDER_METRICS:", json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
