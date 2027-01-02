# Studio Rules (`studio/AGENTS.md`)

Read this file before doing any work in `studio/`.

## Repository & Branch Rules
- Build and maintain the reusable Blender studio in `studio/` on `main`.
- **Never modify the `story-kit` branch.** Read characters, models, textures, fonts, sounds, and music from `third_party/story-kit` on `story-kit` (for example via `git archive origin/story-kit third_party/story-kit`).
- Follow every third-party licence in `third_party/story-kit` (MIT code, Roblox avatar terms, CC0 ambientCG textures, CC0 Kenney SFX, royalty-free BigSoundBank SFX, OFL fonts) and document licences for all newly added CC0 sound effects.
- Extra sound effects live inside the Henry zip at `skill/source/`.
- Save/commit/push progress to GitHub (`main`) after each completed step.
- User works on a tablet: always produce tablet-friendly previews (PNG/JPG stills, GitHub Actions artifact links, clear concise summaries).

## Technical & Rendering Rules
- **Engine:** Use **Blender** (`BLENDER_EEVEE` for fast, warm, stylized lighting and soft shadows).
- **Format:** 30 frames per second, vertical 9:16 portrait.
  - Test renders: `720×1280`
  - Final renders: `1080×1920` (optional scale-up after approval)
- **Visual Style:** Follow `studio/STYLE.md`:
  - Colourful, detailed town square (never blank empty planes).
  - Warm sun key light with soft shadows, cool blue-violet ambient fill, light atmospheric haze, subtle bloom.
  - Characters large in frame; keep faces in the upper ~45% so captions sit cleanly below them.
  - Camera angle change roughly every **2 seconds** (1.6–2.0 s target), with gentle push-ins/pans.
  - Real movement and expressive 2D face swaps (no frozen statues).
  - Bold **1 to 3 word captions**, white with thick black outline and subtle shadow, centered at ~62–68% height.
- **Style Inspiration Only:** Never copy characters, stories, scenes, voices, or music from the removed reference videos.

## Script & Story Rules
- Keep user-provided scripts **word for word**—do not rewrite, drop, or duplicate words.
- **Exact opening script:**
  `"In this town, everyone needs to do three dates by eighteen. You see, fail even one, and you're out. Pass all three, and you can take the mayor's job. But here's the weird part. Nobody has ever passed the third one. My name is Noah. I turn eighteen today. I've only done two. My third is Emma, my childhood crush."`

## Audio, Timing & Sound Rules
- **Voice-over:** Generate locally with **Piper** TTS, using **distinct voices** for **Noah, Emma, Liam, and the mayor**, sped up to **1.3× without changing pitch** (e.g., ffmpeg `atempo=1.3`).
- **Audio-driven timing (mandatory):** Time **everything** from the real sped-up (`1.3×`) voice audio:
  - Extract **real word timestamps after** speeding up to `1.3×` (e.g., `faster-whisper` word alignment).
  - Show every bold **1–3 word caption** exactly when its words are spoken.
  - Drive **camera cuts, character actions, face expression changes, and sound effects** directly from each sentence's real spoken timestamps.
- **Duration:** End the video **exactly 0.5 seconds after the last spoken word**, with **no stretching and no trailing silence** (it may be shorter than 20 seconds).
- **Background music:** Use `third_party/story-kit/music/town_music.mp3` quietly under every video, ducked lower than the voices (note: music is not MIT-licensed; check `music/README.md`).
- **Sound effects:** Place SFX at the right moments from `third_party/story-kit/assets/sfx/`, `skill/source/` (Henry zip), and verified free **CC0** sources for:
  - Dog bark
  - Big boom
  - Glass smash
  Record exact source URLs, authors, and CC0 licences in `studio/audio/SFX_LICENSES.md`.

## Approval Workflow
1. **Step 1:** Study inspiration videos → write `studio/STYLE.md` → delete the 5 `.mp4` videos from `main` → build reusable Blender studio in `studio/` → render **one preview still** (`720×1280`) → push to GitHub → show style notes and still to the user → **WAIT for user OK**.
2. **Step 2:** Only after user OK, render the 20-second video via **GitHub Actions**, provide the link, and stop.
