# Bugs video studio

This repository makes short story videos with blocky 3D characters, one word at a time on screen, a voice-over and
sound effects. An AI agent writes the titles, the script and the project files. **GitHub Actions renders the video
on free standard runners in parallel parts and joins them into one MP4.** You only need a tablet and a browser.

The full operating manual for the AI agent is in [AGENTS.md](AGENTS.md). The original skill is in
[skill/SKILL.md](skill/SKILL.md).

## Render a video (tablet steps)

1. Open this repository in the browser on your tablet: `github.com/shadow76366-cloud/Bugs`.
2. Tap **Actions** (top menu; on a small screen first tap the menu button `☰`).
3. Tap **Render video** in the left list.
4. Tap the **Run workflow** button (on the right on a computer; on a tablet it is just below the workflow name). A small form opens.
5. Leave the project name as it is to test (`sample-lamps`), or type the name of your project (lowercase, with
   hyphens, the same as its folder in `projects/`).
6. Tap the green **Run workflow** button. The page shows a new run with a yellow dot.
7. Wait. A short video takes about 10 to 25 minutes. The run turns green with a tick when the video is ready.
8. Tap the run, then scroll down to **Summary**. Tap the link **"Tap to play or download the video"**. The MP4 plays
   or downloads. A release also keeps it: **Releases** on the repository home page, newest first.

Inside a run you can watch the three steps: **Prepare**, then **Part 1**, **Part 2**, ... (they render at the same
time), then **Join parts, add audio, publish video**.

## Make a new video

Talk to your AI agent (for example in a Freebuff chat with this repository open, or GitHub Copilot coding agent:
create an issue with your idea and assign it to Copilot). The agent follows `AGENTS.md`:

1. It offers 10 titles. You pick one (send its number).
2. It writes the script and shows the check result. You say "approve" or ask for changes.
3. Voice: by default the workflow makes the voice with Piper text-to-speech (free, no key). To use your own voice,
   record on the tablet, open `projects/<name>/audio/` on GitHub, tap **Add file -> Upload files**, choose your
   recording, name it `voice.m4a` (or `voice.wav`), and commit.
4. It shows the characters and the storyboard. You approve.
5. It commits the project. Then do "Render a video" above with your project name.

## What runs where

| Part | Where | Cost |
|---|---|---|
| Titles, script, cast, story, checks | your AI agent (in the repo) | - |
| Voice-over, word times, captions, sound mix | GitHub Actions job "Prepare" | free on standard runners |
| Frame rendering, split into parallel parts | GitHub Actions jobs "Part 1..N" (at most 20 at once) | free for a public repository |
| Join parts + add audio + publish | GitHub Actions job "Join" | free on standard runners |
| Finished MP4 | Releases (`video-<name>-r<run number>`) and the run Summary | public |

Free-plan limits: a public repository has no minute limit on standard runners; a private repository gets 2,000
minutes a month. One standard runner has 2 CPU cores and no GPU, so rendering uses software WebGL (`--gl=swangle`);
that is why the render is split into parts.

## Good to know

- Sounds are from `sfx/` (the user's pack and a public-domain set, see `sfx/usage.md` and `sfx/credits.json`).
- Background music: add `music.wav` (or `.m4a`) to `projects/<name>/audio/`; you must have the right to use it.
- The first test video is **Streetlights Find The Lost** in `projects/sample-lamps/` (17 shots, 38 s, 720x960).
- Lessons from finished videos live in `lab/lessons.md`; scores in `lab/scores.csv`; reports in `lab/reports/`.
- The Remotion license is free for individuals and small teams; companies need a license from Remotion.
