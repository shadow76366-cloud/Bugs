"""Build Piper voice-over (1.3x pitch-preserved), CC0 SFX, and ducked town_music.mp3 mix.

Usage:
    python3 studio/scripts/build_audio.py \
        --story-kit /path/to/third_party/story-kit \
        --plan studio/scripts/script_20s.json \
        --voices-dir /tmp/piper_voices \
        --out /tmp/audio_mix.wav
"""
import argparse
import json
import math
import os
import struct
import subprocess
import urllib.request
import wave


HF_BASE = "https://huggingface.co/rhasspy/piper-voices/resolve/main/"


def ensure_piper_voices(plan, voices_dir):
    os.makedirs(voices_dir, exist_ok=True)
    paths = {}
    for char, cfg in plan["piper_voices"].items():
        model = cfg["model"]
        hf = cfg["hf_path"]
        onnx = os.path.join(voices_dir, f"{model}.onnx")
        js = os.path.join(voices_dir, f"{model}.onnx.json")
        for ext, dst in ((".onnx", onnx), (".onnx.json", js)):
            if not os.path.exists(dst):
                url = HF_BASE + hf + ext
                print(f"Downloading Piper voice ({char}): {url}")
                urllib.request.urlretrieve(url, dst)
        paths[char] = onnx
    return paths


def _write_wav(path, samples, sr=44100):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with wave.open(path, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        frames = bytearray()
        for s in samples:
            v = max(-1.0, min(1.0, s))
            frames.extend(struct.pack("<h", int(v * 32767)))
        wf.writeframes(bytes(frames))


def ensure_cc0_sfx(cc0_dir):
    """Ensure dog_bark.wav, big_boom.wav, glass_smash.wav exist (CC0 1.0 procedural fallback)."""
    os.makedirs(cc0_dir, exist_ok=True)
    sr = 44100
    bark = os.path.join(cc0_dir, "dog_bark.wav")
    if not os.path.exists(bark):
        n = int(sr * 0.35)
        s = []
        for i in range(n):
            t = i / sr
            env = math.sin(min(1.0, t / 0.04) * math.pi * 0.5) * math.exp(-t * 10.0)
            freq = 320.0 - 160.0 * (t / 0.35)
            val = (math.sin(2 * math.pi * freq * t) + 0.5 * math.sin(4 * math.pi * freq * t)) * env * 0.7
            s.append(val)
        _write_wav(bark, s, sr)

    boom = os.path.join(cc0_dir, "big_boom.wav")
    if not os.path.exists(boom):
        import random
        rng = random.Random(7)
        n = int(sr * 1.1)
        s = []
        for i in range(n):
            t = i / sr
            env = math.exp(-t * 3.8)
            freq = 110.0 * math.exp(-t * 4.0) + 32.0
            val = (math.sin(2 * math.pi * freq * t) * 0.75 + rng.uniform(-0.35, 0.35)) * env
            s.append(val)
        _write_wav(boom, s, sr)

    glass = os.path.join(cc0_dir, "glass_smash.wav")
    if not os.path.exists(glass):
        import random
        rng = random.Random(19)
        n = int(sr * 0.75)
        s = []
        for i in range(n):
            t = i / sr
            env = math.exp(-t * 6.5)
            shimmer = sum(math.sin(2 * math.pi * f * t) for f in (2800, 4100, 5900, 7300)) * 0.14
            val = (rng.uniform(-0.6, 0.6) * math.exp(-t * 18.0) + shimmer) * env
            s.append(val)
        _write_wav(glass, s, sr)


def synth_piper(model_path, text, out_wav):
    proc = subprocess.run(
        ["piper", "--model", model_path, "--output_file", out_wav],
        input=text.encode("utf-8"),
        check=True,
    )
    return out_wav


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--story-kit", required=True)
    ap.add_argument("--plan", default="studio/scripts/script_20s.json")
    ap.add_argument("--voices-dir", default="/tmp/piper_voices")
    ap.add_argument("--cc0-dir", default="studio/audio/sfx_cc0")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    with open(args.plan, "r", encoding="utf8") as f:
        plan = json.load(f)

    dur = float(plan.get("duration_s", 20.0))
    voice_paths = ensure_piper_voices(plan, args.voices_dir)
    ensure_cc0_sfx(args.cc0_dir)

    # Exact wording; insert pause space after "one.Rumour" only for TTS clarity
    tts_text = plan["script_exact"].replace("one.Rumour", "one. Rumour")
    vo_raw = os.path.join(args.voices_dir, "vo_raw.wav")
    vo_fast = os.path.join(args.voices_dir, "vo_130.wav")
    synth_piper(voice_paths["noah"], tts_text, vo_raw)

    # Speed up 1.3x WITHOUT changing pitch
    subprocess.run([
        "ffmpeg", "-y", "-i", vo_raw,
        "-filter:a", "atempo=1.3",
        "-ar", "44100", "-ac", "1",
        vo_fast
    ], check=True)

    # Background music (story-kit town_music.mp3), quieter than voice
    music_path = os.path.join(args.story_kit, "music", "town_music.mp3")
    sfx_dir = os.path.join(args.story_kit, "assets", "sfx")

    inputs = ["-i", vo_fast]
    filter_parts = [f"[0:a]apad=whole_dur={dur},atrim=0:{dur},volume=1.0[vo]"]
    mix_labels = ["[vo]"]

    idx = 1
    if os.path.exists(music_path):
        inputs += ["-stream_loop", "-1", "-i", music_path]
        filter_parts.append(f"[{idx}:a]atrim=0:{dur},volume=0.14[mus]")
        mix_labels.append("[mus]")
        idx += 1

    # Add SFX cues at shot transitions
    for shot in plan.get("shots", []):
        sfx_name = shot.get("sfx")
        if not sfx_name:
            continue
        sfx_file = os.path.join(sfx_dir, sfx_name)
        if not os.path.exists(sfx_file):
            continue
        delay_ms = int(round(shot["start"] * 1000))
        inputs += ["-i", sfx_file]
        lbl = f"sfx{idx}"
        filter_parts.append(f"[{idx}:a]adelay={delay_ms}|{delay_ms},volume=0.35[{lbl}]")
        mix_labels.append(f"[{lbl}]")
        idx += 1

    mix_in = "".join(mix_labels)
    filter_parts.append(f"{mix_in}amix=inputs={len(mix_labels)}:duration=first:normalize=0[out]")
    filter_complex = ";".join(filter_parts)

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-y", *inputs, "-filter_complex", filter_complex, "-map", "[out]",
         "-t", str(dur), "-ar", "44100", "-ac", "2", args.out],
        check=True
    )
    print(f"Built audio mix at {args.out}")


if __name__ == "__main__":
    main()
