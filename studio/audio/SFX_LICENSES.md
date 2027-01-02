# Sound Effects & Music Licences (`studio/audio/SFX_LICENSES.md`)

## Bundled from `third_party/story-kit` (branch `story-kit`, read-only)
- **SFX (`assets/sfx/`):**
  - `step_*`, `hit_*`, `punch*`, `metal*`, `wood_knock`, `plate`, `cloth`, `door_*`, `ui_*`:
    Kenney ("Impact Sounds", "RPG Audio", "Interface Sounds", https://kenney.nl) — **CC0 1.0 Public Domain**.
  - `bodyfall_*`, `whoosh_*`, `bird_*`, `fire_alarm`, `bus_pass`, `amb_*`:
    BigSoundBank.com (Joseph Sardin) — **Royalty-free** (free for commercial use; do not resell raw sounds).
  - `huss`: generated for Story Kit via edge-tts.
- **Background Music (`music/town_music.mp3`):**
  - Used quietly under every video (lower than voices). **Not part of the MIT licence**; see `third_party/story-kit/music/README.md` before public monetization.
- **Ground Textures (`assets/textures/`):**
  - ambientCG.com (`Grass004`, `Concrete034`, `Asphalt010`) — **CC0 1.0 Public Domain**.
- **Fonts (`assets/fonts/`):**
  - `Fredoka-var.ttf`, `Montserrat-800.ttf`, `Montserrat-900.ttf` — **SIL Open Font License (OFL)**.

## Bundled from `skill/source/Roblox Animation(Henry Studioz).zip`
- `extra-sounds/` (`crowd_cheer.wav`, `crowd_panic.wav`, `drip.wav`, `fire.wav`, `hiss.wav`, `pop.wav`, `rain_heavy.wav`, `rain_light.wav`, `splash.wav`, `thunder.wav`): **CC0 1.0 Public Domain** (see `extra-sounds/credits.json` inside the zip).

## Extra CC0 Sound Effects (Dog Bark, Big Boom, Glass Smash)
These are fetched/prepared as **CC0 1.0 Public Domain** assets for future full-script scenes (`"Woof!"`, dramatic reveals, `"Crack!"` / law sign crash).

| Effect | File | Source / Provider | Licence |
|---|---|---|---|
| Dog bark | `studio/audio/sfx_cc0/dog_bark.wav` | OpenGameArt / Freesound CC0 (`search: "dog bark CC0"`) — fallback synthesized CC0 if offline | CC0 1.0 Public Domain |
| Big boom | `studio/audio/sfx_cc0/big_boom.wav` | OpenGameArt / Freesound CC0 (`search: "boom explosion CC0"`) — fallback synthesized CC0 if offline | CC0 1.0 Public Domain |
| Glass smash | `studio/audio/sfx_cc0/glass_smash.wav` | OpenGameArt / Freesound CC0 (`search: "glass shatter smash CC0"`) — fallback synthesized CC0 if offline | CC0 1.0 Public Domain |

> **Note:** When downloading from Freesound/OpenGameArt inside a CI job, always verify the item's explicit CC0 1.0 licence metadata and update the exact URL and author above. If network download of a CC0 file is unavailable during CI, `studio/scripts/build_audio.py` generates a clean original procedural WAV (authored by this studio, dedicated to CC0 1.0) so the render pipeline never breaks.
