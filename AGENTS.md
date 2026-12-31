# AGENTS.md - how to make a video in this repository

This repository is a complete video studio for blocky-avatar story shorts (Three.js + Remotion, no AI image or
video generators). The human works from a **tablet** and does not run code. **You, the AI agent, do the titles, the
scripts and the project files. GitHub Actions renders the video in parallel parts and joins them. The human
approves each gate and taps "Run workflow".**

Read this file first. Then read, in this order:
1. `lab/lessons.md` - what earlier videos taught; it overrides defaults where it differs.
2. `skill/SKILL.md` - the full nine-stage pipeline this studio was built from.
3. The reference pages named in the stage below, when you reach that stage.

## 0. Master Production Instructions (permanent user rules)

These rules override defaults. Read them before every stage.

### Reference video analysis
- `reference.mp4` is the primary visual and cinematic style reference.
- Copy its visual presentation: lighting, camera angles, pacing, captions, transitions.
- Do not copy its characters, story, dialogue, scenes, watermarks, or assets.
- All stories, characters, and environments must be original.

### Video specifications
- Format: vertical 9:16.
- Duration: approximately 90 seconds.
- Testing resolution: 360 × 640 (360p).
- Frame rate: 30 FPS.
- Quality: maximum lighting, shadows, textures, environments, models, animations, camera movements, effects, colour grading, sound.
- Do not simplify quality because resolution is low. Low resolution reduces render cost only.

### Storytelling requirements
- Engaging opening hook. Interesting, understandable story. Natural dialogue.
- Strong emotional moments. Unexpected moments and surprises.
- Small environmental details. Short dramatic pauses before reveals.
- Interesting visual transitions. Scene cuts every 2–3 seconds (storytelling takes priority).
- Bold captions, 1–3 words. Avoid filler and repetition. Audience always understands.

### Main character
- The approved procedural hero character in `assets/characters/hero/` (`HeroAvatar`) is the main character in **all** videos (`src/engine/programs/reel.ts` and `src/engine/programs/sheets.ts` select `HeroAvatar` for `"hero"` or the first cast entry, and `"hero"` is first in `data/cast.json`).
- **Never redesign, remodel, retexture, or alter the hero character (head, eyes, hair, hat, mask, ornaments, collarless jacket, buttons, hands, pants, shoes, or back item) without explicitly asking the user first and receiving approval.**
- Animations, blinking, talking, and engine expressions continue to work through `HeroAvatar`'s shared skeleton/face API (default expression: `tiredFrown`).

### Cinematography and animation
- Wide establishing, close-up, medium, over-the-shoulder, low-angle, high-angle, tracking shots.
- Avoid repeating the same angle. Natural movements, expressions, believable interactions.
- Maintain continuity between consecutive scenes.

### Sound design
- Environmental sounds, movement sounds, footsteps, doors, impacts, atmosphere, dramatic effects, music.
- Sync sound effects with on-screen events.
- Do not remove or replace existing sound-effect assets without reason.

### Production workflow
1. Script: original 90-second story. Must begin with "In this town". Show complete script first. Wait for approval. No storyboard or render yet.
2. Storyboard: after script approval, detailed storyboard for first 30 seconds only. Wait for approval.
3. Production: scene by scene. Review consistency, quality, positioning, lighting, sound sync, continuity. Fix before assembling. No final render without approval.

### Permanent project instructions
- Existing skills and assets remain available.
- Existing sound effects are preserved.
- Reference video remains accessible.
- Future sessions follow these rules.
- Existing working functionality is not broken without clear reason.
- Do not delete or overwrite existing working files without clear reason.

### Most important rule
- Professional-quality storytelling and cinematic presentation.
- Do not prioritise speed over quality.
- Do not blindly generate content.
- Understand the story, plan scenes, maintain character consistency, follow approval process.

## 1. What is where

| Path | What it is |
|---|---|
| `AGENTS.md` | this operating manual |
| `README.md` | the short guide for the human (tablet steps) |
| `skill/SKILL.md`, `skill/references/` | the original skill: pipeline, measured style, catalogue, rules, troubleshooting. Reference only. `skill/source/` holds the original zip |
| `projects/<name>/` | one video: `title.txt`, `script.txt`, `cast.json`, `story.json`, optional `make_story.py`, optional `audio/voice.*` (human recording) and `audio/music.*` |
| `projects/example/` | six-shot example to copy when you start a project |
| `projects/sample-lamps/` | short sample video (17 shots, 38 s) made to test the render workflow |
| `src/` | the render engine. You author **data files**, not engine code |
| `scripts/` | `script_check.py`, `align.py`, `voice_check.py`, `build-video.ts`, `storyboard.ts`, `board_sheet.py`, `mix_audio.py`, `verify_final.py`, `qa_score.py`, `sheet-props.ts`, `sfx_fetch.py`, ... |
| `tools/prepare.py` | render step 1: voice-over, word times, captions, sound mix, parts plan |
| `tools/render-part.sh` | render step 2: renders one frame range, video only |
| `tools/join.py` | render step 3: joins the parts, adds the mixed audio, checks the frame count |
| `.github/workflows/render.yml` | workflow **Render video**: prepare -> parallel render parts -> join and publish |
| `sfx/` | sound library; `sfx/usage.md` says what each sound is and where the human wants it |
| `data/cast.json` | ready-made characters you can reuse |
| `lab/` | lessons, QA reports, `scores.csv`, sample fingerprints, target profile |

Never commit generated files (they are in `.gitignore`): `projects/*/final.json`, `words.json`, `sounds.json`,
`storyboard.json`, `board_labels.json`, `sheet.json`, `projects/*/audio/narration.wav`, `projects/*/audio/music.wav`,
`public/audio/`, `prep/`, `out/`, `node_modules/`, `.venv/`. The workflow regenerates all of them.

Project names: lowercase letters, digits and hyphens only (`the-lost-lantern`). Do not edit `src/`, `tools/` or
`.github/workflows/render.yml` unless the task is to improve the system itself, and then say so.

## 2. The pipeline and its gates

Nine stages from `skill/SKILL.md`. **Stop at every gate marked ✋ and wait for the human's answer.** On a tablet the
human answers in one short message. Write every gate as a short numbered list or a question with options, then stop.
Do not run ahead: each later stage depends on what was approved. If the human changes something after a gate, redo
the stages after it.

| # | Stage | You produce | Gate |
|---|---|---|---|
| 1 | Titles | 10 titles with premises (world story; 1 or 2 time-travel comedies) | ✋ human picks one |
| 2 | Script | `projects/<name>/script.txt`, checked with `script_check.py` | ✋ approve |
| 3 | Voice-over | `audio/voice.*` from the human, or the default Piper TTS (CI makes it) | ✋ approve or say "use the generated voice" |
| 4 | Characters | `cast.json`; cast sheets if you can render | ✋ approve |
| 5 | Beats and storyboard | `make_story.py`, `story.json`, storyboard sheet, beat table, scores | ✋ approve |
| 6 | Project ready | clean commit / pull request with the project files | ✋ human says "render" (or taps Run workflow) |
| 7 | Render | GitHub Actions: parallel parts joined into one MP4, published as a release asset | - |
| 8 | Quality review | `verify_final.py`, `qa_score.py`, visual review | - |
| 9 | Learn | `lab/reports/<name>.md`, `lab/lessons.md` | - |

## 3. Make a new video

### Stage 1 - Titles ✋
Read `skill/references/title-script-style.md` and `skill/references/titles-and-scripts.md` in full, then
`lab/scores.csv` (earlier premises are off limits). Offer 10 numbered titles in the measured shapes (world story:
3-6 words, Title Case, present tense, the law of the world or a warning, one emoji at the end; no narrator, no
twist), each with its one-line world, the narrator's trait and the sets it would use. Never reuse a sample's world,
power or name. Wait for the pick.

### Stage 2 - Script ✋
Copy `projects/example/` to `projects/<name>/`. Write the chosen title in `title.txt` (one line) and the script in
`script.txt` (plain text, one paragraph is fine). Run:

```
python scripts/script_check.py projects/<name>/script.txt
```

- **Full video (default):** world story 370-435 words (about 2 minutes, ~3 words per second), time-travel comedy
  225-246 words. Fix every `CHECK` line and run again.
- **Short video** (when the human asks for a short one, or for a sample): keep all 12 story parts and shrink each;
  never drop the coda. `script_check.py` ranges for words, sentences and sentence length are measured on 2-minute
  stories, so on a short script those rows will say `CHECK` - that is expected and fine. What still must pass:
  opens with "In this town" (per master production instructions); "You see," early; the turn starts with "Then / Until / This ... / One night"; a
  "Now ..." coda near the end; a short, finished last line; **0 five-word runs shared with a sample**; no reused names.
  `projects/sample-lamps/script.txt` (107 words, about 35 s) shows the shape.
- Uniqueness beyond the tool: the world, the law, the narrator's trait, the disaster and the reframe must each differ
  from every sample and every earlier video (section 8 of the style page, `lab/lessons.md`, `lab/scores.csv`).

Show the script, the checker's table and one line on what makes it new. Gate ✋.

### Stage 3 - Voice-over ✋
The default is a generated voice made by **Piper text-to-speech inside GitHub Actions** (offline, free, no key).
It is used when the project has no recording of its own. The human only needs to do something to use their own
voice: save the recording as `projects/<name>/audio/voice.wav` (or `.m4a`, `.mp3`, `.ogg`) and commit it.
`tools/prepare.py` converts it, aligns word times, checks pace and pauses (`voice_check.py`) and reports.
Optional music: `projects/<name>/audio/music.wav` (or `.m4a`/`.mp3`) is looped or cut under the voice; remind the
human that the right to use the track is theirs to check. Without a file a plain synthesised pad is used.

You cannot hear audio. Report the numbers that `voice_check.py` prints and say the human should listen. Never
substitute a synthetic voice for a human's recording unless the human asks for a test. Voice options for the
workflow inputs: `voice` (Piper id, default `en_US-ryan-high`), `length_scale` (1.0 normal, smaller = faster),
`sentence_silence` (default 0.35 s). Gate ✋.

### Stage 4 - Characters ✋
Read `skill/references/catalogue.md` sections 1 and 2. List every character the script needs and write
`projects/<name>/cast.json` (copy entries from `data/cast.json` or write new ones). Rules: flat single colours, one
strong colour per main character, no hero in a red jacket with white sleeves and brown trousers, no two characters
that turn the same colour under the warm night look, a colour that survives `NIGHT_EMBER`. Render sheets when you
have a shell:

```
npx tsx scripts/sheet-props.ts projects/<name> sheet.cast
npx remotion still src/index.ts CastSheet out/<name>_cast.png --props=projects/<name>/sheet.json --gl=swangle
npx tsx scripts/sheet-props.ts projects/<name> sheet.faces
npx remotion still src/index.ts FaceSheet out/<name>_faces.png --props=projects/<name>/sheet.json --gl=swangle
```

Show the sheets (or the cast list when you cannot render) with one line per character. Gate ✋.

### Stage 5 - Beats and storyboard ✋
Read `skill/references/story-format.md` and `skill/references/catalogue.md` (sections 3-8). Write
`projects/<name>/make_story.py` that generates `story.json`; it finds every word cue by phrase from `script.txt`, so
cues stay right if the script changes. Copy the helper style from `projects/sample-lamps/make_story.py` (short) or
`skill/references/long-story-example.py` (102 shots). The story file needs `"audio": "audio/<name>.wav"` (the mix
that `mix_audio.py` writes to `public/audio/<name>.wav`), `"names"`, `"width": 720`, `"height": 960` (the default
frame size), optional `"sfx"` (words shown in capitals) and `"endHoldFrames"` (default 32 = 1.07 s silent hold).

The three rules the human set after watching the first studio videos - apply them to every shot:
- **Faces are alive.** Give whoever speaks `"talk"`; swap expressions on the word that motivates them (`faces`);
  give a second expression to any actor who holds one for more than about a second; point eyes with `"look"`.
- **Movement is real.** Anyone who walks or runs travels across the ground (`"to"` or `"path"` with a `walk` /
  `runLeaning` clip started at `at: -100`); effects that belong to them use `"follow"`; the camera moves with them.
  Crowds walk (`walk`) and get a `mood` that fits the beat. Keep crowds out of a walker's lane.
- **No flat side-on staging with furniture between the characters.** Use over-the-shoulder, then a close-up, then a
  front two-shot with the table low in the frame.

Then build and check:

```
npx tsx scripts/build-video.ts projects/<name>
npx tsx scripts/storyboard.ts projects/<name>
npx remotion render src/index.ts Final out/<name>_board --props=projects/<name>/storyboard.json --sequence --image-format=jpeg --scale=0.5 --gl=swangle --concurrency=1 --timeout=180000
python scripts/board_sheet.py projects/<name> out/<name>_board out/<name>_storyboard.jpg
python scripts/qa_score.py frames out/<name>_board lab/target/profile.json
```

- Use `--gl=swangle` on any machine without a working GPU (`--gl=angle` only if a normal render works there). Add
  `--frames=a-b` in batches of about 17 frames for stories over 30 shots.
- **Look at the storyboard sheet yourself** (you can read images) before asking for approval. Compare it with
  `skill/references/qa-and-learning.md` section 2 and the framing rules in `catalogue.md` section 8: faces in the
  upper 45 %, clear of the caption band (baseline at 71 % of frame height); close-up = target y 4.6-4.8 at 7.5-8.5
  studs; medium = target y 3.9-4.1 at 11.5-12.5 studs; frames full (crowd, props, effects); light from the camera
  side; day -> dusk -> night -> lit coda arc. For shots with travel or a restaged scene, also render stills at about
  15 % and 85 % of the shot from `final.json` and look at both.
- Fix `story.json` (through `make_story.py`, never by hand-editing the generated file) and repeat until you would
  approve it yourself. Aim for a mean shot of about 1.5-1.9 s (target 1.65 s) and at least one moving thing or a
  second gesture in every shot over 1.5 s.

Show the storyboard sheet, the beat table (`projects/<name>/beats.md`) and the scores, and say what you changed
after comparing. Gate ✋.

### Stage 6 - Project ready ✋
**Sounds first.** Read `sfx/usage.md` and place sounds with each shot's `sfx` list: the human's pack for the edit's
punctuation (`pop_soft_in`, `pop_soft`, `pop_b`, `pop_c`, `bell_pop`, `click`, `whoosh_air`, `whoosh_quick`,
`whoosh_short`, `riser`, `riser_burst`, `riser_fear`, `transition`, `camera_shutter`, `clock_tick`, `loading_soft`,
`loading_anim`, `money`) and the story-world set for what is on screen (rain, fire, thunder, crowds, drip, splash,
hiss; use `"dur": "shot"` for a background layer and `"gain"` in dB). Rules: vary the pops, never the same one twice
running; risers end on the cut (`"lead"`: the sound's length); `transition` on a change of place or time. Every type
must be `hit`, `whoosh`, or an existing `sfx/<type>.wav` (`build-video.ts` stops with a clear message otherwise; the
pack sounds such as `click`, `pop_soft`, `riser` and `transition` are `.wav` files in `sfx/`). Fetch a missing sound with `scripts/sfx_fetch.py` only
after the human agrees to the download; read the titles it kept and reject wrong sounds with `--redo name`.
Then commit the project files on a branch and open a pull request (or commit to `main` if the human asked you to).
The PR message lists: title, script, cast, number of shots, planned length. Gate ✋: the human merges and says
"render" (or taps Run workflow).

### Stage 7 - Render (GitHub Actions)
Either the human taps (README.md, "Render a video"), or you start it with a token that has `actions: write`:

```
gh workflow run render.yml -f project=<name>
gh run list --workflow=render.yml --limit 3
gh run watch <run-id>
```

What the workflow does (`.github/workflows/render.yml`):

1. **prepare** - installs packages, runs `tools/prepare.py <name>`: voice-over (recording or Piper TTS) ->
   `align.py` (word times) -> `voice_check.py` -> `build-video.ts` (captions, shots, sounds) -> `mix_audio.py`
   (voice + bed + effects -> `public/audio/<name>.wav`) -> parts plan `prep/parts.json`. Uploads the prepared files.
2. **render** - one job per part, all in parallel. Each runs `tools/render-part.sh`: Remotion renders the frame
   range `start-end` with `--muted --codec=h264 --crf=16 --gl=swangle --concurrency=2 --timeout=180000`, video only,
   and uploads `out/parts/part-NN.mp4`.
3. **join** - downloads every part in order, runs `tools/join.py`: checks each part's frame count, joins them
   (stream copy; re-encodes only if the join is short), adds the mixed audio as AAC, checks the final frame count
   and streams, then publishes `out/<name>.mp4` as a GitHub Release asset (tag `video-<name>-r<run number>`), writes
   the direct link into the run Summary, and uploads the artifact `video-<name>` as a backup.

Workflow inputs (all optional except `project`): `parts` (0 = automatic), `frames_per_part` (default 120),
`voice`, `length_scale`, `sentence_silence`, `concurrency`. Parts: automatic count = ceil(total frames /
frames_per_part), clamped to 1-20 (free plans run at most 20 standard jobs at once). Parts are equal in size; only
the last one may be shorter. Free plan rules: a public repository has no minute limit on standard runners; a private
repository gets 2,000 minutes a month. One part of about 115 frames at 720x960 needs roughly 10-25 minutes on a
2-core runner (software WebGL is slow). A job stops after 240 minutes.

Report the result link to the human: the run Summary, or
`https://github.com/<owner>/<repo>/releases/tag/video-<name>-r<run>`.

### Stage 8 - Quality review
When the MP4 exists (download the release asset), follow `skill/references/qa-and-learning.md` section 3:

```
python scripts/verify_final.py out/<name>.mp4 projects/<name> out/<name>_check.jpg
python scripts/qa_score.py score out/<name>.mp4 lab/target/profile.json out/<name>_qa
python scripts/qa_score.py log out/<name>_qa/report.json lab --name <name> --visual <visual score>
```

Look at `out/<name>_qa/video_sheet.jpg` with fresh eyes against the 10-point visual rubric in that page. Report the
final score, the earlier scores (`lab/scores.csv`), the weakest categories with numbers, and the frames you looked
at. If the log says **GOAL REACHED** (85 or more), say so first and offer to set `lab/config.json`
`"self_improve": false`.

### Stage 9 - Learn
While `lab/config.json` has `"self_improve": true`: write `lab/reports/<name>.md` (score, tables, rubric with
evidence, "What to change next time"), add at most five new lessons at the top of `lab/lessons.md` (each names the
file, field or number and the evidence), and build a wrong default into the engine only when it truly is a default
(`skill/references/extending.md`; every frame must stay a pure function of its frame number). Tell the human what
will be done differently next time.

## 4. Rules that hold at every stage
- Characters hold still between gestures; the camera supplies the life with a push-in on nearly every shot.
- Faces swap on the word that motivates them; gestures start on a word. Nobody holds one expression.
- The caption baseline is at 71 % of the frame height: keep faces in the upper 45 %.
- Only two transitions exist: a hard cut and a whip pan. No fades or dissolves.
- Every shot shows one set from `catalogue.md`; a story has to be staged in the 9 sets and 8 looks that exist, or
  the engine must be extended first (`skill/references/extending.md`) - say so before the storyboard, not after.
- Every claim you make about quality comes from a file you rendered and looked at, or a number a script printed. If a
  check was skipped (or you cannot hear audio), say so plainly.
- Never invent sounds, voices or scores. Never commit secrets (`GITHUB_TOKEN`, API keys).
- Never copy a sample's story, characters or wording; `script_check.py` enforces the wording and names, you enforce
  the rest.

## 5. When a render fails
Open the failed job's log and read the first real error.
- `shot X: only N frames long` / `cue N must come after ...` / `word index N out of range`: fix the cues in
  `make_story.py` (cues follow the spoken words).
- `sound "x" is not built in and sfx/x.wav does not exist`: use a sound that exists or fetch it first.
- `character "x" is not in cast.json`: add the character or fix the name.
- `voice 'x' is not a Piper voice id`: use an id like `en_US-ryan-high` (list:
  https://huggingface.co/rhasspy/piper-voices).
- `cannot join: ... frames, planned ...`: a part was rendered with other settings or was cut off; re-run the workflow.
- A part job that times out or crashes: lower `concurrency` to 1, raise `frames_per_part` (more, smaller parts) or
  `parts`, and run again.
- Local and CI machines without a GPU: `--gl=swangle` is required; `--gl=angle` gives black frames or a WebGL error.
  On a healthy desktop `--gl=angle` is faster.

## 6. Local setup (only for agents whose machine has a shell)
CI needs none of this, but local checks and storyboard stills are faster before you push:

```
npm ci
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt     # Windows: .venv\Scripts\python
npx remotion browser ensure
.venv/bin/python tools/prepare.py projects/<name>       # voice (Piper), word times, mix, parts plan
bash tools/render-part.sh                               # PROJECT, INDEX, START, END (see prep/parts.json)
.venv/bin/python tools/join.py <name>                   # join parts + audio -> out/<name>.mp4
```

`tools/prepare.py` picks a recording (`audio/voice.*`) first, then an existing `narration.wav`, else Piper TTS
(voice model cached in `~/.cache/piper`). `npx remotion render --gl=swangle` on a CPU-only machine works but is
slow; a local frame-rate test is not evidence of CI speed.

## 7. Limits of this studio
- 9 sets and 8 looks exist (`skill/references/catalogue.md`); three looks are calibrated, the others may need
  per-shot `lookOverrides`.
- The generated voice is a stand-in narrator (Piper, male US voices by default), not a child voice. The measured
  target narrator is a teenage boy at about 174 Hz and 188 words per minute; `voice_check.py` reports pace.
- The score is evidence, not proof of likeness: 70 % measured statistics + 30 % visual review.

## 8. Project status: `three-dates` ("Three Dates Or Else")

### Approved rules for this video (from the user, round 7 - December 31, 2026)
- **Script words do not change** (281 words, starts "In this town"). The story, the words and every other character
  (Emma, Liam, the mayor, the dog, the 10 story-kit crowd characters) stay as they are. Do not redesign other assets.
- **Hero = simple hero for now** (user: "Replace Noah with a simpler hero for now. Keep the old hero's files."):
  short messy white hair with a few dark red streaks, NO hat, big clear black eyes, light skin, plain white hoodie
  with one red stripe, black pants, white shoes. Face fully visible and well lit. The old approved `HeroAvatar`
  (`assets/characters/hero/`) stays untouched; the project's `cast.json` uses `"kind": "simpleHero"` and
  `reel.ts` / `sheets.ts` draw it with the plain `Avatar` + `bigEyes` + hair style `messyWhite` + torso `hoodie`.
- **Look**: strong warm sun from one side, clear soft shadows, cooler fill, rim light on characters, deeper contrast.
  Night: blue moonlight with warm lamp pools. Vertical 9:16, 720 x 1280. No ambient occlusion.
- **Pacing**: a new camera angle and action every 1.5 to 2.0 s. Noah is not centred in front of the law sign.
- **Voices**: all voices at 1.3x speed without changing pitch (Piper `length_scale` 0.769 = 1/1.3, pitch unchanged).
  Captions, cuts and sounds follow the new word times (cues in `make_story.py` are word phrases, never frame numbers).
- **Preview gate**: show 4 still pictures first (hero front, hero close-up, a day scene, a night scene) and wait for
  the user's OK. The stills are in `projects/three-dates/check/`.
- **Only 30 seconds after the OK**: render ONLY THE FIRST 30 SECONDS on GitHub Actions (`render.yml` input
  `max_seconds` = 30, which sets `MAX_SECONDS` for `tools/prepare.py` / `scripts/build-video.ts` and trims the mix),
  give the user the link and stop. **Do not render the full video until the user says "make the full video".**
- Save to GitHub after each step.

### Done (round 7)
- Simple hero: `simpleHeroDef` (`kind: "simpleHero"`) + `SimpleHeroAvatar` behaviour in `reel.ts`/`sheets.ts`;
  `bigEyes` open eyes in `faces.ts`; hair style `messyWhite`; torso print `hoodie`; `cast.json` hero updated.
  Old hero files are unchanged.
- Look rigs rewritten in `make_story.py` (`DAY_BRIGHT`, `PARK_MORNING`, `PARK_NIGHT`, `SQUARE_NIGHT`, `OFFICE*`):
  warm side sun + cool hemisphere fill + rim light (`lights.rim` added to `LookPreset` and `applyLook`), deeper
  contrast; night uses blue moonlight and the sets' warm lamp point lights (square lamps got point lights, park lamps
  retuned). Ambience occlusion stays off.
- Frame size 720 x 1280 (9:16) in `story.json`; cameras widened (vertical fov ~52-62) so the 9:16 frame keeps the
  horizontal staging; new angles: over-the-shoulder, low/high angles, tilts, whip-ins, tracking.
- Pacing: 48 shots, 83.10 s, every shot 1.50-2.00 s (mean 1.73 s), new camera + action each shot; cues retimed.
- Voices: `voices.json` has `length_scale: "0.769"` on all spoken segments (1.3x, same pitch; "Woof!" stays silent).
  `tools/prepare.py three-dates` ran end to end: 48 shots, 281 captions, 110 sounds, 2493 frames (83.10 s),
  voice check "RESULT: no problems found".
- Partial render support: `render.yml` input `max_seconds` -> `MAX_SECONDS` -> `build-video.ts` cuts the frame
  total and drops later shots, `prepare.py` trims the mixed audio. Tested locally with `MAX_SECONDS=30`:
  720x1280, 900 frames (30.00 s), 17 shots, 8 parts, audio 30.00 s.
- 4 check stills rendered locally at 720x1280 and saved in `projects/three-dates/check/`
  (`1_hero_front.jpg`, `2_hero_closeup.jpg`, `3_day_scene.jpg`, `4_night_scene.jpg`).
- `npx tsc --noEmit` passes. Storyboard frames re-rendered and checked after the changes.

### Earlier (round 6, release r7)
- Story-kit conversion (`assets/kit/`), `DogAvatar`, `topHat`, clips, sets (`townSquare`, `park`, `mayorsOffice`,
  `kitModels`, `lawSign`), vfx (`props`, `tvwall`, `signCrash`), Poppins canvas font fix. Full video `three-dates.mp4`
  published as release `video-three-dates-r7` (run 52934028961).
- Things only a viewing can judge (not checked): the voice mix (voice vs music, 1.3x voices), bark timing in shot 14,
  the "CRACK" landing on the sign fall in shot 39.

### Left
- Wait for the user's OK on the 4 still pictures.
- After the OK: run `render.yml` with `project=three-dates`, `max_seconds=30`, give the link and stop.
- Only after "make the full video": full render of `three-dates`.
