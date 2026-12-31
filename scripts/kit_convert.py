#!/usr/bin/env python3
"""Converts only the story-kit assets this video needs into this studio's three.js formats.

usage: python scripts/kit_convert.py <path to third_party/story-kit checkout>

Reads   <kit>/assets/models/<id>/{model.json, model.npz}  -> assets/kit/models/<Name>.json  (positions, colours, indices)
        <kit>/assets/avatars_classic/<name>/body.png      -> assets/kit/cast.kit.json      (cast entries for data/cast format)
        <kit>/assets/sfx/*.wav (selected few)             -> sfx/kit_*.wav                 (with licence note)
Licences: code MIT; sfx Kenney CC0 + BigSoundBank (free for commercial use, do not resell raw sounds);
ground textures ambientCG CC0; fonts SIL OFL; music not MIT (see music/README.md). Avatars and models belong to Roblox
and their creators and are used under Roblox's terms. The music is fetched from the story-kit branch at prepare time.
"""
import json, os, shutil, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
KIT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "kit" / "third_party" / "story-kit"
OUT = ROOT / "assets" / "kit"
(OUT / "models").mkdir(parents=True, exist_ok=True)

# ---- models: npz -> JSON geometry (positions in studs, vertex colours, triangle indices) ----
MODELS = {
    "14874085291": "parkBench",     # Park Bench
    "15077974482": "streetLamp",    # StreetLamp_A
    "116789605263815": "wallClock", # Wall Clock
    "15077805709": "bookshelf",     # Bookshelf
}
for mid, name in MODELS.items():
    d = KIT / "assets" / "models" / mid
    meta = json.loads((d / "model.json").read_text(encoding="utf-8"))
    z = np.load(d / "model.npz")
    v = np.asarray(z["solid_v"], dtype=np.float32).reshape(-1, 3)
    v = np.stack([v[:, 0], v[:, 2], -v[:, 1]], axis=1).astype(np.float32)  # story-kit models are Z-up; three.js is Y-up
    f = np.asarray(z["solid_f"], dtype=np.int32).reshape(-1, 3)
    c = np.asarray(z["solid_c"], dtype=np.float32)
    c = c.reshape(-1, 3) if c.ndim <= 2 else c[:, :3]
    if len(c) != len(v):  # some models store one colour per face
        cv = np.zeros_like(v)
        cv[f.reshape(-1)] = np.repeat(c, 3, axis=0)
        c = cv
    if c.max() > 1.5:
        c = c / 255.0
    # centre on x/z, feet at y = 0, then scale from Roblox studs (0.28 m) to this studio's stud units (keep ~size)
    v = v - np.array([(v[:, 0].min() + v[:, 0].max()) / 2, v[:, 1].min(), (v[:, 2].min() + v[:, 2].max()) / 2], dtype=np.float32)
    data = {
        "name": meta["name"],
        "size": [round(float(x), 3) for x in (v.max(axis=0) - v.min(axis=0))],
        "v": [round(float(x), 4) for x in v.reshape(-1)],
        "c": [round(float(x), 3) for x in c.reshape(-1)],
        "f": [int(x) for x in f.reshape(-1)],
    }
    (OUT / "models" / f"{name}.json").write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    print(f"model {name}: {len(v)} verts, {len(f)} tris, size {data['size']}")

# ---- characters: story-kit avatar recipes + body textures -> studio cast entries ----
# Colours were sampled from each character's body.png (dominant shirt / trousers colours) and read off the kit lineup.
CAST = {
    "emma": {"skin": "#f5cdb0", "hair": {"style": "long", "color": "#f2d98a"},
             "outfit": {"torso": {"kind": "varsity", "color": "#84b4cc", "strip": "#f7fbff", "trim": "#ffffff"},
                        "sleeves": {"color": "#f2f5f8", "length": 1}, "legs": {"color": "#f2e8ea", "shoes": "#ffffff"}}},
    "liam": {"skin": "#e0ac86", "hair": {"style": "curly", "color": "#5a3a24"},
             "outfit": {"torso": {"kind": "plain", "color": "#fc9c0c"},
                        "sleeves": {"color": "#fc9c0c"}, "legs": {"color": "#6c6c78", "shoes": "#2a2a30"}}},
    "mayor": {"skin": "#f5cdb0", "hair": {"style": "topHat", "color": "#1c1a20"},
              "outfit": {"torso": {"kind": "coat", "color": "#54249c", "trim": "#e8c15a"},
                         "sleeves": {"color": "#3c246c", "cuff": "#e8c15a"}, "legs": {"color": "#3c246c", "shoes": "#141826"}}},
    # 10 crowd characters: other story-kit avatars (jax, dex, mia, kai, zoe, tess, theo, holly, milo, rosa)
    "crowd_jax": {"skin": "#f5cdb0", "hair": {"style": "sidePart", "color": "#f0d070"},
                  "outfit": {"torso": {"kind": "plain", "color": "#0c84fc"}, "sleeves": {"color": "#0c84fc"}, "legs": {"color": "#242424", "shoes": "#101014"}}},
    "crowd_dex": {"skin": "#e0ac86", "hair": {"style": "long", "color": "#22b6e6"},
                  "outfit": {"torso": {"kind": "plaid", "color": "#6c0c0c", "color2": "#161616"}, "sleeves": {"color": "#7a1212"}, "legs": {"color": "#3a3a42", "shoes": "#f2f2f2"}}},
    "crowd_mia": {"skin": "#c68a5e", "hair": {"style": "bob", "color": "#2a1c18"},
                  "outfit": {"torso": {"kind": "stripes", "color": "#fccc0c", "color2": "#f2a41c", "bands": 6}, "sleeves": {"color": "#fccc0c"}, "legs": {"color": "#6c9ccc", "shoes": "#f4f4f4"}}},
    "crowd_kai": {"skin": "#8d5a3b", "hair": {"style": "curly", "color": "#17120f"},
                  "outfit": {"torso": {"kind": "plain", "color": "#cc9c0c"}, "sleeves": {"color": "#cc9c0c"}, "legs": {"color": "#243c54", "shoes": "#2a2a30"}}},
    "crowd_zoe": {"skin": "#f5cdb0", "hair": {"style": "ponytail", "color": "#f090b4"},
                  "outfit": {"torso": {"kind": "plain", "color": "#e4849c"}, "sleeves": {"color": "#e4849c"}, "legs": {"color": "#ccb4e4", "shoes": "#f4f0f4"}}},
    "crowd_tess": {"skin": "#f5cdb0", "hair": {"style": "bob", "color": "#a02a34"},
                   "outfit": {"torso": {"kind": "stripes", "color": "#2a2a30", "color2": "#546c3c", "bands": 6}, "sleeves": {"color": "#546c3c"}, "legs": {"color": "#e0c4a8", "shoes": "#3a3a3a"}}},
    "crowd_theo": {"skin": "#8d5a3b", "hair": {"style": "sidePart", "color": "#17120f"},
                   "outfit": {"torso": {"kind": "plain", "color": "#3cb44c"}, "sleeves": {"color": "#3cb44c"}, "legs": {"color": "#3c5c84", "shoes": "#e8e8e8"}}},
    "crowd_holly": {"skin": "#edbe98", "hair": {"style": "beanie", "color": "#1f8a44"},
                    "outfit": {"torso": {"kind": "stripes", "color": "#1f8a44", "color2": "#c4201c", "bands": 6}, "sleeves": {"color": "#1f8a44"}, "legs": {"color": "#243c24", "shoes": "#3a2a1a"}}},
    "crowd_milo": {"skin": "#8d5a3b", "hair": {"style": "curly", "color": "#1c1612"},
                   "outfit": {"torso": {"kind": "plain", "color": "#8424cc"}, "sleeves": {"color": "#8424cc"}, "legs": {"color": "#8a6a4a", "shoes": "#2a2a30"}}},
    "crowd_rosa": {"skin": "#c68a5e", "hair": {"style": "long", "color": "#1a1412"},
                   "outfit": {"torso": {"kind": "plain", "color": "#cccccc"}, "sleeves": {"color": "#cccccc"}, "legs": {"color": "#1a1a20", "shoes": "#f2f2f2"}}},
}
(OUT / "cast.kit.json").write_text(json.dumps(CAST, indent=1) + "\n", encoding="utf-8")
print(f"cast: {len(CAST)} characters -> assets/kit/cast.kit.json")

# ---- sound effects: only the small sounds this video uses ----
SFX = (["step_concrete_%d" % i for i in range(5)] + ["step_grass_%d" % i for i in range(5)] + ["step_wood_%d" % i for i in range(5)]
       + ["door_open_0", "door_open_1", "door_close_0", "door_close_1", "ui_glitch_0", "ui_glitch_1", "ui_glitch_2", "ui_glitch_3",
          "ui_error_0", "ui_error_1", "ui_pop_0", "ui_pop_1", "ui_pop_2", "ui_confirm_0", "ui_maximize_0", "ui_drop_0", "ui_toggle_0",
          "whoosh_0", "whoosh_1", "whoosh_2", "bird_0", "bird_1", "bird_2", "bird_3", "hit_soft_0", "hit_soft_1", "hit_soft_2",
          "wood_knock_0", "wood_knock_1", "metal_0", "metal_1", "plate_0", "cloth_0", "punch_light_0", "bodyfall_0", "bus_pass", "fire_alarm"])
n = 0
for s in SFX:
    src = KIT / "assets" / "sfx" / (s + ".wav")
    if not src.exists():
        print("missing sfx", s); continue
    if src.stat().st_size > 400_000:
        print("skip large sfx", s, src.stat().st_size); continue
    shutil.copyfile(src, ROOT / "sfx" / ("kit_" + src.name)); n += 1
for f in ["LICENSE", "assets/sfx/LICENSES.md", "assets/textures/LICENSES.md"]:
    src = KIT / f
    if src.exists():
        shutil.copyfile(src, OUT / ("story-kit-" + Path(f).name.replace("LICENSES.md", "LICENSE.txt")))
print(f"sfx: {n} clips copied to sfx/kit_*.wav")
