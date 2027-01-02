"""Build Piper voice-over (1.3x pitch-preserved), extract real word timestamps
AFTER speeding up, build audio-driven timeline.json & words.json, and mix
quiet town_music.mp3 + sentence-synced SFX.

Duration rule (studio/AGENTS.md):
  Ends EXACTLY 0.5 seconds after the last spoken word, with NO stretching
  and NO trailing silence.
"""
import argparse
import difflib
import json
import math
import os
import re
import struct
import subprocess
import urllib.request
import wave


HF_BASE = "https://huggingface.co/rhasspy/piper-voices/resolve/main/"


def norm(w):
    return re.sub(r"[^a-z0-9']+", "", w.lower())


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
        s = [
            (math.sin(2 * math.pi * (320.0 - 160.0 * (i / n)) * (i / sr))
             + 0.5 * math.sin(4 * math.pi * (320.0 - 160.0 * (i / n)) * (i / sr)))
            * math.sin(min(1.0, (i / sr) / 0.04) * math.pi * 0.5) * math.exp(-(i / sr) * 10.0) * 0.7
            for i in range(n)
        ]
        _write_wav(bark, s, sr)

    boom = os.path.join(cc0_dir, "big_boom.wav")
    if not os.path.exists(boom):
        import random
        rng = random.Random(7)
        n = int(sr * 1.1)
        s = [
            (math.sin(2 * math.pi * (110.0 * math.exp(-(i / sr) * 4.0) + 32.0) * (i / sr)) * 0.75
             + rng.uniform(-0.35, 0.35)) * math.exp(-(i / sr) * 3.8)
            for i in range(n)
        ]
        _write_wav(boom, s, sr)

    glass = os.path.join(cc0_dir, "glass_smash.wav")
    if not os.path.exists(glass):
        import random
        rng = random.Random(19)
        n = int(sr * 0.75)
        s = [
            (rng.uniform(-0.6, 0.6) * math.exp(-(i / sr) * 18.0)
             + sum(math.sin(2 * math.pi * f * (i / sr)) for f in (2800, 4100, 5900, 7300)) * 0.14)
            * math.exp(-(i / sr) * 6.5)
            for i in range(n)
        ]
        _write_wav(glass, s, sr)


def synth_piper(model_path, text, out_wav):
    subprocess.run(
        ["piper", "--model", model_path, "--output_file", out_wav],
        input=text.encode("utf-8"),
        check=True,
    )
    return out_wav


def get_audio_duration(path):
    p = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", path],
        capture_output=True, text=True, check=True
    )
    return float(p.stdout.strip())


def extract_whisper_words(wav_path):
    """Run faster-whisper on the sped-up 1.3x audio to get real word timestamps."""
    from faster_whisper import WhisperModel
    model = WhisperModel("base.en", device="cpu", compute_type="int8")
    segments, _ = model.transcribe(wav_path, word_timestamps=True, language="en")
    out = []
    for seg in segments:
        for w in (seg.words or []):
            tok = w.word.strip()
            if tok:
                out.append({"word": tok, "start": round(float(w.start), 3), "end": round(float(w.end), 3)})
    return out


def align_script_to_whisper(script_words, whisper_words, fallback_dur):
    """Map exact script words onto Whisper's real timestamps using SequenceMatcher."""
    if not whisper_words:
        step = fallback_dur / max(1, len(script_words))
        return [{"word": w, "start": round(i * step, 3), "end": round((i + 1) * step, 3)}
                for i, w in enumerate(script_words)]

    sn = [norm(w) for w in script_words]
    wn = [norm(w["word"]) for w in whisper_words]
    sm = difflib.SequenceMatcher(a=sn, b=wn, autojunk=False)
    aligned = [None] * len(script_words)

    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                ww = whisper_words[j1 + k]
                aligned[i1 + k] = {"word": script_words[i1 + k], "start": ww["start"], "end": ww["end"]}
        elif tag == "replace" and j2 > j1:
            t0 = whisper_words[j1]["start"]
            t1 = whisper_words[j2 - 1]["end"]
            count = i2 - i1
            step = max(0.01, t1 - t0) / count
            for k in range(count):
                aligned[i1 + k] = {
                    "word": script_words[i1 + k],
                    "start": round(t0 + k * step, 3),
                    "end": round(t0 + (k + 1) * step, 3),
                }

    # Fill any remaining gaps cleanly from neighboring matched timestamps
    for i in range(len(aligned)):
        if aligned[i] is not None:
            continue
        prev_end = aligned[i - 1]["end"] if i > 0 and aligned[i - 1] else 0.0
        next_idx = next((m for m in range(i + 1, len(aligned)) if aligned[m] is not None), None)
        next_start = aligned[next_idx]["start"] if next_idx is not None else fallback_dur
        gap_len = (next_idx - i) if next_idx is not None else (len(aligned) - i)
        step = max(0.04, (next_start - prev_end) / max(1, gap_len))
        aligned[i] = {
            "word": script_words[i],
            "start": round(prev_end, 3),
            "end": round(prev_end + step, 3),
        }

    # Ensure strictly non-decreasing timestamps
    for i in range(1, len(aligned)):
        if aligned[i]["start"] < aligned[i - 1]["start"]:
            aligned[i]["start"] = aligned[i - 1]["start"]
        if aligned[i]["end"] < aligned[i]["start"]:
            aligned[i]["end"] = aligned[i]["start"]
    return aligned


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--story-kit", required=True)
    ap.add_argument("--plan", default="studio/scripts/script_20s.json")
    ap.add_argument("--voices-dir", default="/tmp/piper_voices")
    ap.add_argument("--cc0-dir", default="studio/audio/sfx_cc0")
    ap.add_argument("--out", required=True, help="Output mixed WAV path")
    ap.add_argument("--words-out", required=True, help="Output words.json path")
    ap.add_argument("--timeline-out", required=True, help="Output timeline.json path")
    args = ap.parse_args()

    with open(args.plan, "r", encoding="utf8") as f:
        plan = json.load(f)

    fps = int(plan.get("fps", 30))
    voice_paths = ensure_piper_voices(plan, args.voices_dir)
    ensure_cc0_sfx(args.cc0_dir)

    vo_raw = os.path.join(args.voices_dir, "vo_raw.wav")
    vo_fast = os.path.join(args.voices_dir, "vo_130.wav")
    synth_piper(voice_paths["noah"], plan["script_exact"], vo_raw)

    # Speed up 1.3x WITHOUT changing pitch
    subprocess.run([
        "ffmpeg", "-y", "-i", vo_raw,
        "-filter:a", "atempo=1.3",
        "-ar", "44100", "-ac", "1",
        vo_fast
    ], check=True)

    raw_dur = get_audio_duration(vo_fast)
    whisper_words = extract_whisper_words(vo_fast)
    print(f"vo_130 duration: {raw_dur:.3f}s | Whisper words detected: {len(whisper_words)}")

    # Align exact script words onto real sped-up audio timestamps
    script_words = plan["script_exact"].split()
    aligned_words = align_script_to_whisper(script_words, whisper_words, raw_dur)

    # End video EXACTLY 0.5s after the last spoken word
    last_word_end = aligned_words[-1]["end"]
    duration_s = round(last_word_end + 0.5, 3)
    total_frames = int(math.ceil(duration_s * fps))
    print(f"Last word ends at {last_word_end:.3f}s -> Video duration: {duration_s:.3f}s ({total_frames} frames @ {fps}fps)")

    # Snap each shot's start/end directly to its sentence's real spoken timestamps
    shots_out = []
    word_cursor = 0
    for idx, shot in enumerate(plan["shots"]):
        sent_words = shot["sentence"].split()
        count = len(sent_words)
        s_word = aligned_words[word_cursor]
        e_word = aligned_words[min(len(aligned_words) - 1, word_cursor + count - 1)]
        s_start = 0.0 if idx == 0 else s_word["start"]
        word_cursor += count
        so = dict(shot)
        so["start"] = round(s_start, 3)
        so["speech_end"] = round(e_word["end"], 3)
        so["end"] = round(duration_s, 3) if idx == len(plan["shots"]) - 1 else 0.0
        shots_out.append(so)

    # Make shot boundaries contiguous (cut right on the start of the next sentence)
    for i in range(len(shots_out) - 1):
        shots_out[i]["end"] = shots_out[i + 1]["start"]

    timeline = {
        "title": plan.get("title", "Three Dates By 18"),
        "fps": fps,
        "resolution": plan.get("resolution", [720, 1280]),
        "last_word_end_s": last_word_end,
        "duration_s": duration_s,
        "total_frames": total_frames,
        "script_exact": plan["script_exact"],
        "shots": shots_out,
    }

    os.makedirs(os.path.dirname(os.path.abspath(args.words_out)), exist_ok=True)
    with open(args.words_out, "w", encoding="utf8") as f:
        json.dump(aligned_words, f, indent=2)
    os.makedirs(os.path.dirname(os.path.abspath(args.timeline_out)), exist_ok=True)
    with open(args.timeline_out, "w", encoding="utf8") as f:
        json.dump(timeline, f, indent=2)

    # Mix VO (1.3x) + quiet town_music.mp3 + sentence-synced SFX
    music_path = os.path.join(args.story_kit, "music", "town_music.mp3")
    sfx_dir = os.path.join(args.story_kit, "assets", "sfx")

    inputs = ["-i", vo_fast]
    filter_parts = [f"[0:a]apad=whole_dur={duration_s},atrim=0:{duration_s},volume=1.0[vo]"]
    mix_labels = ["[vo]"]

    idx = 1
    if os.path.exists(music_path):
        inputs += ["-stream_loop", "-1", "-i", music_path]
        filter_parts.append(f"[{idx}:a]atrim=0:{duration_s},volume=0.14[mus]")
        mix_labels.append("[mus]")
        idx += 1

    for shot in shots_out:
        sfx_name = shot.get("sfx")
        if not sfx_name:
            continue
        sfx_file = os.path.join(sfx_dir, sfx_name)
        if not os.path.exists(sfx_file):
            continue
        delay_ms = int(round(shot["start"] * 1000))
        inputs += ["-i", sfx_file]
        lbl = f"sfx{idx}"
        filter_parts.append(f"[{idx}:a]adelay={delay_ms}|{delay_ms},volume=0.32[{lbl}]")
        mix_labels.append(f"[{lbl}]")
        idx += 1

    mix_in = "".join(mix_labels)
    filter_parts.append(f"{mix_in}amix=inputs={len(mix_labels)}:duration=first:normalize=0[out]")
    filter_complex = ";".join(filter_parts)

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-y", *inputs, "-filter_complex", filter_complex, "-map", "[out]",
         "-t", str(duration_s), "-ar", "44100", "-ac", "2", args.out],
        check=True
    )
    print(f"Built audio mix ({duration_s:.3f}s), words.json, and timeline.json")


if __name__ == "__main__":
    main()
