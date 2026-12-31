#!/usr/bin/env python3
"""Turns a project into a render-ready state and plans the parallel render parts.

usage: python tools/prepare.py <project>

Steps:
  1. Voice-over: uses projects/<name>/audio/voice.* or narration.wav when present;
     otherwise makes one with Piper text-to-speech (offline, free).
  2. Word times: scripts/align.py -> projects/<name>/words.json
  3. Voice check: scripts/voice_check.py (report only)
  4. Captions and shots: scripts/build-video.ts -> projects/<name>/final.json, sounds.json
  5. Sound mix: scripts/mix_audio.py -> public/audio/<name>.wav
  6. Parts plan: prep/parts.json  {project, total_frames, fps, width, height, audio, parts: [{index, start, end}]}

Environment (all optional):
  VOICE            Piper voice id (default en_US-ryan-high); see https://huggingface.co/rhasspy/piper-voices
  LENGTH_SCALE     Piper speed; 1.0 = normal, smaller = faster (default 1.0)
  FRAMES_PER_PART  target frames per part when PARTS=0 (default 120)
  MAX_PARTS        cap on automatic parts (default 20 = free-plan parallel job limit)
  PIPER_CACHE      where voice models are kept (default ~/.cache/piper)
When GITHUB_OUTPUT is set, writes matrix, max_parallel, total_frames, width, height, audio.
"""
import json
import math
import os
import re
import shutil
import subprocess
import sys
import urllib.request
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FPS = 30
VERSION = "4.0.545"
VOICE_URL = "https://huggingface.co/rhasspy/piper-voices/resolve/main"


def say(msg: str) -> None:
    print(f"\n== {msg}", flush=True)


def run(cmd, check=True, **kw):
    print("+ " + " ".join(str(c) for c in cmd), flush=True)
    return subprocess.run([str(c) for c in cmd], cwd=ROOT, check=check, **kw)


def gf_output(**values) -> None:
    out = os.environ.get("GITHUB_OUTPUT")
    if not out:
        return
    with open(out, "a", encoding="utf-8") as f:
        for k, v in values.items():
            f.write(f"{k}={v}\n")


def convert(src: Path, dst: Path) -> None:
    import imageio_ffmpeg

    print(f"converting {src.name} -> {dst.name}", flush=True)
    run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-v", "error", "-i", src, "-ac", "1", "-ar", "48000", dst])


def piper_model(voice: str) -> Path:
    m = re.fullmatch(r"([a-z]{2})_([A-Z]{2})-([a-z_]+)-(x_low|low|medium|high)", voice)
    if not m:
        raise SystemExit(f"voice '{voice}' is not a Piper voice id like en_US-ryan-high (see {VOICE_URL})")
    lang, region, name, quality = m.groups()
    cache = Path(os.environ.get("PIPER_CACHE") or Path.home() / ".cache" / "piper") / voice
    cache.mkdir(parents=True, exist_ok=True)
    base = f"{VOICE_URL}/{lang}/{lang}_{region}/{name}/{quality}/{voice}"
    for ext in (".onnx", ".onnx.json"):
        p = cache / (voice + ext)
        if p.exists() and p.stat().st_size > 1000:
            continue
        print(f"downloading {p.name} ...", flush=True)
        try:
            urllib.request.urlretrieve(base + ext, p)
        except Exception as e:  # noqa: BLE001
            raise SystemExit(f"could not download {base + ext}: {e}")
    return cache / (voice + ".onnx")


def piper_bin() -> str:
    piper = Path(sys.executable).parent / "piper"
    return str(piper if piper.exists() else shutil.which("piper") or "piper")


def piper_say(out: Path, voice: str, text: str, length_scale: str, sentence_silence: str) -> None:
    model = piper_model(voice)
    cmd = [piper_bin(), "-m", str(model), "-f", str(out),
           "--length-scale", length_scale, "--sentence-silence", sentence_silence]
    run(cmd, input=text.encode("utf-8"))


def make_voice(proj: Path, name: str, voice: str) -> None:
    script = proj / "script.txt"
    text = " ".join(script.read_text(encoding="utf-8").split())
    print(f"text-to-speech: Piper voice {voice}", flush=True)
    piper_say(proj / "audio" / "narration.wav", voice, text,
              os.environ.get("LENGTH_SCALE") or "1.0", os.environ.get("SENTENCE_SILENCE") or "0.35")


def make_multi_voice(proj: Path, name: str) -> bool:
    """projects/<name>/voices.json: [{ "speaker", "voice", "text" }]. Each segment is spoken by its own Piper voice
    (a speaker with "voice": "" is not spoken, e.g. a dog bark), then all segments are joined with a short pause.
    Returns False when the project has no voices.json."""
    cfg = proj / "voices.json"
    if not cfg.is_file():
        return False
    import wave
    import numpy as np

    segments = json.loads(cfg.read_text(encoding="utf-8"))
    tmp = proj / "audio" / "_voice_parts"
    tmp.mkdir(parents=True, exist_ok=True)
    gap = float(os.environ.get("VOICE_GAP") or 0.36)
    length_scale = os.environ.get("LENGTH_SCALE") or "1.0"
    silence = os.environ.get("SENTENCE_SILENCE") or "0.22"
    parts: list[tuple[np.ndarray, int]] = []
    for i, seg in enumerate(segments):
        voice = (seg.get("voice") or "").strip()
        text = " ".join(seg["text"].split())
        if not voice or not text:
            print(f"voice [{seg.get('speaker')}]: silent segment (not spoken)", flush=True)
            continue
        out = tmp / f"seg_{i:02d}.wav"
        print(f"text-to-speech [{seg.get('speaker')}]: Piper voice {voice}: {text[:60]}{'...' if len(text) > 60 else ''}", flush=True)
        piper_say(out, voice, text, str(seg.get("length_scale", length_scale)), str(seg.get("sentence_silence", silence)))
        with wave.open(str(out), "rb") as w:
            sr = w.getframerate(); ch = w.getnchannels(); a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
        if ch > 1:
            a = a.reshape(-1, ch).mean(axis=1).astype(np.int16)
        parts.append((a, sr))
    if not parts:
        raise SystemExit("voices.json has no spoken segment")
    sr = max(sr for _, sr in parts)
    gap_n = int(gap * sr)
    chunks: list[np.ndarray] = []
    for k, (a, r) in enumerate(parts):
        if r != sr:  # linear resample if voices use different rates
            x = np.linspace(0, len(a) - 1, int(len(a) * sr / r))
            a = np.interp(x, np.arange(len(a)), a.astype(np.float32)).astype(np.int16)
        if k:
            chunks.append(np.zeros(gap_n, dtype=np.int16))
        chunks.append(a)
    joined = np.concatenate(chunks)
    with wave.open(str(proj / "audio" / "narration.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(joined.tobytes())
    print(f"multi-voice: {len(parts)} spoken segments, {len(joined) / sr:.2f} s -> audio/narration.wav", flush=True)
    return True


def fetch_music(proj: Path) -> None:
    """projects/<name>/music.json: { "url": "https://..." } -> audio/music.mp3 (used when no local music file exists)."""
    cfg = proj / "music.json"
    if not cfg.is_file():
        return
    if any((proj / "audio" / f"music.{e}").exists() for e in ("wav", "mp3", "m4a", "ogg")):
        return
    meta = json.loads(cfg.read_text(encoding="utf-8"))
    url = meta.get("url")
    if not url:
        return
    dst = proj / "audio" / "music.mp3"
    print(f"music: downloading {url}", flush=True)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "blocky-studio/1.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            dst.write_bytes(r.read())
        print(f"music: {dst.stat().st_size} bytes -> {dst.relative_to(ROOT)}", flush=True)
    except Exception as e:  # noqa: BLE001
        print(f"music: download failed ({e}); the mix will use the synthesised pad", flush=True)


KIT_RAW = "https://raw.githubusercontent.com/shadow76366-cloud/Bugs/story-kit/third_party/story-kit/assets/sfx/"


def ensure_sfx(proj: Path) -> None:
    """projects/<name>/sfx.json: sound effects the project needs but does not commit as binaries.
    "kit": [name]            -> sfx/kit_<name>.wav from the story-kit branch (CC0 / BigSoundBank, see assets/kit licences)
    "fetch": [sfx_fetch spec] -> sfx/<name>.wav from Openverse CC0 candidates (scripts/sfx_fetch.py, credits in sfx/credits.json)
    Each file is only made when it is missing, so local libraries are never overwritten."""
    cfg = proj / "sfx.json"
    if not cfg.is_file():
        return
    meta = json.loads(cfg.read_text(encoding="utf-8"))
    sfx_dir = ROOT / "sfx"
    sfx_dir.mkdir(exist_ok=True)
    for name in meta.get("kit", []):
        dst = sfx_dir / f"kit_{name}.wav"
        if dst.exists():
            continue
        try:
            req = urllib.request.Request(KIT_RAW + f"{name}.wav", headers={"User-Agent": "blocky-studio/1.0"})
            with urllib.request.urlopen(req, timeout=60) as r:
                dst.write_bytes(r.read())
            print(f"sfx: {dst.name} <- story-kit", flush=True)
        except Exception as e:  # noqa: BLE001
            print(f"sfx: kit_{name}.wav download failed ({e})", flush=True)
    need = [w for w in meta.get("fetch", []) if not (sfx_dir / f"{w['name']}.wav").exists()]
    if need:
        wanted = proj / "_wanted_sfx.json"
        wanted.write_text(json.dumps(need), encoding="utf-8")
        try:
            run([sys.executable, "scripts/sfx_fetch.py", str(wanted), "sfx"], check=False, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        finally:
            wanted.unlink(missing_ok=True)


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    name = sys.argv[1].strip()
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", name):
        raise SystemExit(f"project name '{name}' must use only lowercase letters, digits and hyphens")
    proj = ROOT / "projects" / name
    if not proj.is_dir():
        have = sorted(p.name for p in (ROOT / "projects").iterdir() if p.is_dir())
        raise SystemExit(f"projects/{name} does not exist. Projects: {', '.join(have)}")
    if not (proj / "script.txt").is_file():
        raise SystemExit(f"projects/{name}/script.txt is missing")
    if not (proj / "story.json").is_file():
        maker = proj / "make_story.py"
        if maker.is_file():
            print(f"story.json missing; rebuilding it from {maker.relative_to(ROOT)}", flush=True)
            run([sys.executable, str(maker)])
        if not (proj / "story.json").is_file():
            raise SystemExit(f"projects/{name}/story.json is missing")

    audio_dir = proj / "audio"
    audio_dir.mkdir(exist_ok=True)
    narr = audio_dir / "narration.wav"
    py = sys.executable

    say("1/6 voice-over")
    own = next((audio_dir / f"voice.{e}" for e in ("wav", "m4a", "mp3", "ogg", "webm") if (audio_dir / f"voice.{e}").exists()), None)
    if own is not None and own.suffix != ".wav":
        convert(own, narr)
        print(f"using your recording {own.relative_to(ROOT)}", flush=True)
    elif own is not None:
        shutil.copyfile(own, narr)
        print(f"using your recording {own.relative_to(ROOT)}", flush=True)
    elif narr.exists():
        print(f"using existing {narr.relative_to(ROOT)}", flush=True)
    else:
        voice = os.environ.get("VOICE") or "en_US-ryan-high"
        try:
            multi = make_multi_voice(proj, name)
        except SystemExit:
            raise
        except Exception as e:  # noqa: BLE001
            raise SystemExit(f"multi-voice synthesis failed: {e}")
        if not multi:
            make_voice(proj, name, voice)

    say("2/6 word times (align.py)")
    run([py, "scripts/align.py", narr, proj / "script.txt", proj / "words.json"])

    say("3/6 voice check (report only)")
    run([py, "scripts/voice_check.py", narr, proj / "words.json"], check=False)

    say("4/6 captions and shots (build-video.ts)")
    run(["npx", "tsx", "scripts/build-video.ts", f"projects/{name}"])

    say("5/6 sound mix (mix_audio.py)")
    try:
        fetch_music(proj)
    except Exception as e:  # noqa: BLE001
        print(f"music: {e}", flush=True)
    try:
        ensure_sfx(proj)
    except Exception as e:  # noqa: BLE001
        print(f"sfx: {e}", flush=True)
    music = audio_dir / "music.wav"
    if not music.exists():
        for ext in ("m4a", "mp3", "ogg", "webm"):
            if (audio_dir / f"music.{ext}").exists():
                convert(audio_dir / f"music.{ext}", music)
                break
    out_wav = ROOT / "public" / "audio" / f"{name}.wav"
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    mix_cmd = [py, "scripts/mix_audio.py", narr, proj / "words.json", out_wav,
               "--sounds", proj / "sounds.json", "--sfx-dir", "sfx"]
    if music.exists():
        mix_cmd += ["--music", music]
    run(mix_cmd)
    maxs = float(os.environ.get("MAX_SECONDS") or 0)   # partial render: keep only the first MAX_SECONDS of the mix
    if maxs > 0:
        import numpy as np
        with wave.open(str(out_wav), "rb") as w:
            sr, ch, sw, nf = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
            raw = w.readframes(nf)
        cut = min(nf, int(maxs * sr)) * ch * sw
        with wave.open(str(out_wav), "wb") as w:
            w.setnchannels(ch); w.setsampwidth(sw); w.setframerate(sr); w.writeframes(raw[:cut])
        print(f"MAX_SECONDS={maxs:g}: audio trimmed to {cut / (sr * ch * sw):.2f} s", flush=True)

    say("6/6 parts plan")
    fin = json.loads((proj / "final.json").read_text(encoding="utf-8"))
    shots = fin["shots"]
    total = int(sum(s["frames"] for s in shots["shots"]))
    width, height = int(shots["width"]), int(shots["height"])
    want = int(os.environ.get("PARTS") or 0)
    per = max(1, int(os.environ.get("FRAMES_PER_PART") or 120))
    cap = max(1, int(os.environ.get("MAX_PARTS") or 20))
    n = want if want > 0 else min(cap, math.ceil(total / per))
    n = max(1, min(n, total, 60))
    size = math.ceil(total / n)  # equal parts; only the last one may be shorter
    parts, start = [], 0
    for i in range(n):
        if start >= total:
            break
        end = min(total - 1, start + size - 1)
        parts.append({"index": i + 1, "start": start, "end": end})
        start = end + 1
    plan = {"project": name, "fps": FPS, "width": width, "height": height, "total_frames": total,
            "audio": f"public/audio/{name}.wav", "parts": parts}
    prep = ROOT / "prep"
    prep.mkdir(exist_ok=True)
    (prep / "parts.json").write_text(json.dumps(plan, indent=1) + "\n", encoding="utf-8")
    matrix = {"part": parts}
    max_parallel = str(min(len(parts), int(os.environ.get("MAX_PARALLEL") or 20)))
    gf_output(matrix=json.dumps(matrix, separators=(",", ":")), max_parallel=max_parallel,
              total_frames=str(total), width=str(width), height=str(height),
              audio=plan["audio"], part_count=str(len(parts)))
    print(f"project {name}: {width}x{height}, {total} frames ({total / FPS:.2f} s), "
          f"{len(shots['shots'])} shots, {len(parts)} part(s)", flush=True)
    for p in parts:
        print(f"  part {p['index']:02d}: frames {p['start']}-{p['end']} ({p['end'] - p['start'] + 1} frames)", flush=True)


if __name__ == "__main__":
    main()
