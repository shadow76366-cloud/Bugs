# Cloud Blender 3D Pipeline (Roblox-Style Characters & Animation)

This folder adds a **100% cloud-based, headless Blender 4.0 Python workflow** alongside the existing Three.js + Remotion studio in this repository. None of the existing studio files (`src/`, `tools/`, `assets/characters/hero/`, `projects/`, or `.github/workflows/render.yml`) were modified.

You only need an **Android tablet** — AI handles modelling, texturing, rigging, animation, export validation, and rendering inside the cloud VM.

## Verified Environment Capabilities (Tested 2026-12-31)

| Feature | Status | Details (Actually Tested) |
|---|---|---|
| Blender installation | Working | `blender 4.0.2+dfsg-1ubuntu8` on Ubuntu 24.04.5 LTS (`x86_64`, 4 vCPU @ 2.0 GHz, 15 GiB RAM, 85 GiB free disk, CPU-only / no GPU) |
| Headless Python (`bpy`) | Working | `blender --background --factory-startup --python-exit-code 1 --python ...` (system Python 3.12.3) |
| FBX / glTF add-ons | Working | Built-in `io_scene_fbx` & `io_scene_gltf2` require `python3-numpy` (missing when apt uses `--no-install-recommends`; install it!) |
| Procedural character generation | Working | Pure Python (`bmesh` + `bpy.data.images`), beveled R15-style meshes, crisp procedural PNG textures, explicit front/back UVs |
| Rigging & skinning | Working | 16-bone Roblox R15 armature (`HumanoidRootPart` + 15 body bones, **0 leaf bones**, 100% rigid vertex-group weighting) |
| Keyframe animation | Working | Three looping actions baked & exported: `Idle` (60f), `Walk` (30f), `Wave` (60f) at 30 FPS |
| Export: `.fbx` | Working | Main character + embedded textures + per-clip FBX exports in `animations/` (`idle.fbx`, `walk.fbx`, `wave.fbx`) |
| Export: `.glb` (glTF 2.0) | Working | Single binary with embedded textures and all 3 NLA animation tracks |
| Export: `.obj` + `.mtl` | Working | Static mesh backup with portable `textures/face.png` and `textures/torso.png` relative paths |
| Cycles CPU rendering | Working | Pure headless (no Xvfb needed). **Measured:** 3.584 s/frame at 360×640, 16 samples (~161 min for 90 s on 1× 4-core VM) |
| OpenImageDenoise (OIDN) | Not supported | Ubuntu 4.0.2 apt package is built **without** OIDN (`OPENIMAGEDENOISE: False`). Official blender.org tarball is needed for OIDN |
| EEVEE rendering | Working | Requires `xvfb-run` + Mesa software OpenGL (`llvmpipe`). **Measured:** 2.783 s/frame at 360×640, 16 TAA samples (~125 min for 90 s on 1× 4-core VM; cleaner/smoother than un-denoised Cycles on CPU!) |
| `PIL` / `Pillow` in Blender | Not installed | Not required by these scripts (textures are drawn directly into `bpy.data.images`) |
| Direct Roblox Studio upload | Not possible here | Roblox Studio runs on Windows/macOS; import the saved `.fbx`/`.glb` files via Roblox Studio's 3D Importer & Animation Editor |

> **Important setup note:** Always pass `--python-exit-code 1` to headless Blender commands; without it, Blender returns exit code `0` even when a Python script raises an exception.

## Cloud Setup Commands (Ubuntu 24.04)

```bash
sudo DEBIAN_FRONTEND=noninteractive apt-get update -qq
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
  blender python3-numpy ffmpeg xvfb libegl1 libgles2 libgl1-mesa-dri mesa-utils
```

## Directory Layout

```text
blender/
├── README.md
├── configs/
│   └── emerald_builder.json            # Example alternate parametric character preset
├── scripts/
│   ├── generate_roblox_character.py    # Builds character, textures, R15 rig, animations, exports
│   ├── validate_exports.py             # Round-trip re-import test for FBX, anim FBXs, GLB, OBJ
│   └── render_demo.py                  # Turnaround sheet, pose sheet, and 360x640 vertical MP4
└── assets/
    └── characters/
        └── starter_r15/
            ├── config.json
            ├── starter_r15.blend       # Master Blender project (packed textures + lighting)
            ├── starter_r15.fbx         # Rigged character FBX (embedded textures, 0 leaf bones)
            ├── starter_r15.glb         # Rigged GLB with all 3 animation tracks
            ├── starter_r15.obj         # Static mesh backup
            ├── starter_r15.mtl         # Portable material refs -> textures/*.png
            ├── validation_report.json  # Automated re-import test results
            ├── animations/
            │   ├── idle.fbx            # Single-clip FBX for Roblox Animation Editor
            │   ├── walk.fbx
            │   └── wave.fbx
            ├── textures/
            │   ├── face.png            # 512x512 procedural face texture
            │   └── torso.png           # 512x512 procedural jacket texture
            └── previews/
                ├── character_sheet.png # Front / 3/4 / Side / Back turnaround
                ├── animation_frames.png# Idle / Walk A / Walk B / Wave poses
                ├── demo_animation.mp4  # 360x640 @ 30 FPS vertical preview (H.264)
                └── render_metrics.json # Measured render timing
```

## Commands to Generate, Validate, and Render Any Character

1. **Generate a character** (swap `--config` for any JSON preset):

   ```bash
   blender --background --factory-startup --python-exit-code 1 \
     --python blender/scripts/generate_roblox_character.py -- \
     --config blender/configs/emerald_builder.json \
     --outdir blender/assets/characters/emerald_builder
   ```

2. **Validate all exported formats** (re-imports into fresh empty scenes):

   ```bash
   blender --background --factory-startup --python-exit-code 1 \
     --python blender/scripts/validate_exports.py -- \
     --dir blender/assets/characters/starter_r15 \
     --name starter_r15
   ```

3. **Render turnaround sheet, animation poses, and vertical MP4** (EEVEE software GL for noise-free shading):

   ```bash
   xvfb-run -a blender --background blender/assets/characters/starter_r15/starter_r15.blend \
     --python-exit-code 1 --python blender/scripts/render_demo.py -- \
     --outdir blender/assets/characters/starter_r15/previews \
     --rig starter_r15_Rig --engine BLENDER_EEVEE --samples 16 --sheet-samples 32 --video-frames 60
   ```

## Importing into Roblox Studio

1. **Character rig & mesh:**
   - Open Roblox Studio -> **Avatar** (or **File**) -> **Import 3D** -> choose `starter_r15.fbx` (or `starter_r15.glb`).
   - Keep **Import as Model** enabled and check **Scale Unit** (1 Blender unit = 1 Roblox stud; character height is ~5.5 studs with feet at ground level `Z = 0` in Blender / `Y = 0` in Roblox).
   - Rig uses exact R15 bone names (`HumanoidRootPart`, `LowerTorso`, `UpperTorso`, `Head`, `Left/RightUpperArm`, `Left/RightLowerArm`, `Left/RightHand`, `Left/RightUpperLeg`, `Left/RightLowerLeg`, `Left/RightFoot`), with zero `*_end` leaf bones and 100% rigid vertex weights per segment.
2. **Animations:**
   - Select the imported rig -> open **Animation Editor** -> `...` -> **Import** -> **From FBX Animation**.
   - Choose `animations/idle.fbx`, `animations/walk.fbx`, or `animations/wave.fbx`.
   - Note: `starter_r15.glb` already bundles all three animation tracks (`Idle`, `Walk`, `Wave`) inside one file.
3. **Important honesty note:** These exports were verified via automated round-trip re-import inside Blender 4.0.2 (checking bones, leaf bones, weights, bounds, textures, and bone motion deltas), **not** inside a live Roblox Studio desktop session (Roblox Studio is not available on headless Linux). Expect at most minor adjustments to Scale Unit or Orientation on first import.
