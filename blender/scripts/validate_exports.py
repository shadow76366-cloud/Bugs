#!/usr/bin/env python3
"""Headless verification script for exported Roblox-compatible 3D character assets.

Re-imports .fbx, per-clip animations/*.fbx, .glb, and .obj in fresh factory-empty scenes
to confirm nothing broke during export (no assumptions!). Writes validation_report.json.

Usage:
  blender --background --factory-startup --python blender/scripts/validate_exports.py -- \
    --dir blender/assets/characters/starter_r15 \
    --name starter_r15
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

import bpy
from mathutils import Vector

EXPECTED_R15_BONES = {
    "HumanoidRootPart",
    "LowerTorso",
    "UpperTorso",
    "Head",
    "RightUpperArm",
    "RightLowerArm",
    "RightHand",
    "LeftUpperArm",
    "LeftLowerArm",
    "LeftHand",
    "RightUpperLeg",
    "RightLowerLeg",
    "RightFoot",
    "LeftUpperLeg",
    "LeftLowerLeg",
    "LeftFoot",
}


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--dir", type=Path, required=True)
    p.add_argument("--name", type=str, required=True)
    return p.parse_args(argv)


def scene_bounds(meshes: List[bpy.types.Object]) -> Dict[str, List[float]]:
    deps = bpy.context.evaluated_depsgraph_get()
    xs, ys, zs = [], [], []
    for obj in meshes:
        eval_obj = obj.evaluated_get(deps)
        for corner in eval_obj.bound_box:
            wc = eval_obj.matrix_world @ Vector(corner)
            xs.append(wc.x)
            ys.append(wc.y)
            zs.append(wc.z)
    if not xs:
        return {"min": [0, 0, 0], "max": [0, 0, 0], "size": [0, 0, 0]}
    return {
        "min": [round(min(xs), 3), round(min(ys), 3), round(min(zs), 3)],
        "max": [round(max(xs), 3), round(max(ys), 3), round(max(zs), 3)],
        "size": [round(max(xs) - min(xs), 3), round(max(ys) - min(ys), 3), round(max(zs) - min(zs), 3)],
    }


def check_pose_motion(arm: bpy.types.Object, action: bpy.types.Action) -> Dict[str, Any]:
    """Measure max bone world-matrix head/tail delta across the action's frame range."""
    arm.animation_data.action = action
    f0, f1 = int(action.frame_range[0]), int(action.frame_range[1])
    sample_frames = sorted({f0, f0 + (f1 - f0) // 4, (f0 + f1) // 2, f0 + 3 * (f1 - f0) // 4, f1})
    base_heads = {}
    max_delta = 0.0
    moving_bones = set()
    for i, f in enumerate(sample_frames):
        bpy.context.scene.frame_set(f)
        bpy.context.view_layer.update()
        for pb in arm.pose.bones:
            pos = arm.matrix_world @ pb.tail
            if i == 0:
                base_heads[pb.name] = pos
            else:
                d = (pos - base_heads[pb.name]).length
                if d > 0.02:
                    moving_bones.add(pb.name)
                if d > max_delta:
                    max_delta = d
    return {
        "frames": [f0, f1],
        "max_tail_delta": round(max_delta, 4),
        "moving_bones": sorted(moving_bones),
        "animates": max_delta > 0.05,
    }


def inspect_scene(label: str, expect_rig: bool = True, expect_anims: bool = True) -> Dict[str, Any]:
    meshes = [
        o for o in bpy.data.objects
        if o.type == "MESH" and not (o.name == "Icosphere" and len(o.data.vertices) == 42)
    ]
    arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    images = [img.name for img in bpy.data.images if img.size[0] > 0]
    actions = list(bpy.data.actions)

    total_verts = sum(len(o.data.vertices) for o in meshes)
    total_tris = sum(max(0, len(p.vertices) - 2) for o in meshes for p in o.data.polygons)
    bounds = scene_bounds(meshes)

    unweighted_verts = 0
    if expect_rig:
        for m in meshes:
            for v in m.data.vertices:
                if not v.groups or sum(g.weight for g in v.groups) < 0.99:
                    unweighted_verts += 1

    res: Dict[str, Any] = {
        "label": label,
        "mesh_count": len(meshes),
        "armature_count": len(arms),
        "vertices": total_verts,
        "triangles": total_tris,
        "bounds": bounds,
        "images_loaded": sorted(images),
        "image_count": len(images),
        "action_count": len(actions),
        "actions": {},
        "issues": [],
    }

    if total_verts == 0:
        res["issues"].append("No vertices imported")
    if bounds["size"][2] < 3.0 or bounds["size"][2] > 8.0:
        res["issues"].append(f"Unexpected height Z={bounds['size'][2]} (expected ~5.0-5.6 studs)")
    if abs(bounds["min"][2]) > 0.25:
        res["issues"].append(f"Feet not resting near Z=0 (min Z={bounds['min'][2]})")

    if expect_rig:
        if len(arms) != 1:
            res["issues"].append(f"Expected 1 armature, found {len(arms)}")
        else:
            arm = arms[0]
            bone_names = [b.name for b in arm.data.bones]
            leaf_bones = [n for n in bone_names if n.endswith("_end")]
            missing_r15 = sorted(EXPECTED_R15_BONES - set(bone_names))
            extra_bones = sorted(set(bone_names) - EXPECTED_R15_BONES)
            res["bones"] = bone_names
            res["bone_count"] = len(bone_names)
            res["leaf_bones"] = leaf_bones
            res["missing_r15_bones"] = missing_r15
            res["extra_bones"] = extra_bones
            res["unweighted_verts"] = unweighted_verts
            if leaf_bones:
                res["issues"].append(f"Unexpected leaf bones: {leaf_bones}")
            if missing_r15:
                res["issues"].append(f"Missing R15 bones: {missing_r15}")
            if unweighted_verts > 0:
                res["issues"].append(f"{unweighted_verts} vertices missing full skin weight")
            if expect_anims:
                if not arm.animation_data:
                    arm.animation_data_create()
                for act in actions:
                    res["actions"][act.name] = check_pose_motion(arm, act)
                if not any(v["animates"] for v in res["actions"].values()):
                    res["issues"].append("No animation clip produced visible bone motion")

    res["passed"] = len(res["issues"]) == 0
    return res


def main() -> None:
    args = parse_args()
    out_dir: Path = args.dir
    name: str = args.name
    report: Dict[str, Any] = {"character": name, "checks": {}}

    # 1. Check .fbx main character
    fbx_path = out_dir / f"{name}.fbx"
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = 30
    bpy.ops.import_scene.fbx(filepath=str(fbx_path), automatic_bone_orientation=False)
    report["checks"]["fbx_main"] = {
        "file": str(fbx_path),
        "bytes": fbx_path.stat().st_size,
        **inspect_scene("fbx_main", expect_rig=True, expect_anims=True),
    }

    # 2. Check individual animation clip FBX files
    for clip in sorted((out_dir / "animations").glob("*.fbx")):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.render.fps = 30
        bpy.ops.import_scene.fbx(filepath=str(clip), automatic_bone_orientation=False)
        key = f"fbx_anim_{clip.stem}"
        report["checks"][key] = {
            "file": str(clip),
            "bytes": clip.stat().st_size,
            **inspect_scene(key, expect_rig=True, expect_anims=True),
        }

    # 3. Check .glb (glTF 2.0 binary)
    glb_path = out_dir / f"{name}.glb"
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = 30
    bpy.ops.import_scene.gltf(filepath=str(glb_path))
    report["checks"]["glb"] = {
        "file": str(glb_path),
        "bytes": glb_path.stat().st_size,
        **inspect_scene("glb", expect_rig=True, expect_anims=True),
    }

    # 4. Check static .obj backup
    obj_path = out_dir / f"{name}.obj"
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.obj_import(filepath=str(obj_path))
    report["checks"]["obj"] = {
        "file": str(obj_path),
        "bytes": obj_path.stat().st_size,
        **inspect_scene("obj", expect_rig=False, expect_anims=False),
    }

    report["all_passed"] = all(c["passed"] for c in report["checks"].values())
    report_path = out_dir / "validation_report.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("VALIDATION_REPORT:", json.dumps(report, indent=2))
    if not report["all_passed"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
