# Town Square Still (`three-dates`) — Blender 4.0 EEVEE

Single `720×1280` vertical establishing still rendered headlessly in **Blender 4.0.2 EEVEE** (`xvfb-run` + Mesa `llvmpipe`, 48 TAA samples). No video was generated.

## Render Info

- **File:** `town_square.png` (`720×1280`, 1.12 MB)
- **Scene:** `town_square.blend` (13.66 MB, packed textures)
- **Engine:** `BLENDER_EEVEE` (`48` TAA samples, soft shadows enabled, `AgX - Medium High Contrast`, exposure `-0.22`)
- **Measured render time:** **`39.71 s`** (after two earlier layout/lighting refinement passes of `56.83 s` and `45.95 s`)
- **Script:** `blender/scripts/render_town_square.py`

## Story-Kit Assets & License Attribution

- `assets/kit/cast.kit.json` (`emma`, `crowd_mia`, `crowd_theo`, `crowd_jax`) — **MIT License**
- `assets/kit/models/streetLamp.json` (converted double-lantern street lamps) — **MIT License**
- `assets/kit/models/parkBench.json` (converted wooden benches) — **MIT License**
- Noah (`hero`) definition from `projects/three-dates/cast.json` (approved simple hero: short messy white hair with dark red streaks, no hat, big clear black eyes, white hoodie with one red stripe, black pants, white shoes).
- Ground slab texture generated procedurally in Python (inspired by `src/engine/sets/townSquare.ts`).

### Story-Kit MIT License (`assets/kit/story-kit-LICENSE`)

> MIT License
> Copyright (c) 2026 Town Story Engine contributors
>
> Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:
>
> The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.
