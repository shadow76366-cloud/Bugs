#!/usr/bin/env python3
"""Joins the rendered video parts in order, adds the mixed audio, and checks the result.

usage: python tools/join.py <project> [--parts-dir out/parts] [--plan prep/parts.json]
                            [--audio public/audio/<project>.wav] [--out out/<project>.mp4]

Checks: every part exists and holds the planned number of frames; the joined video holds all frames;
the final file has one video stream and one audio stream. If a lossless stream-copy concat fails,
it re-encodes the join with libx264 instead.
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def ffmpeg() -> str:
    return shutil.which("ffmpeg") or "ffmpeg"


def ffprobe() -> str:
    return shutil.which("ffprobe") or "ffprobe"


def run(cmd, check=True, capture=False):
    print("+ " + " ".join(str(c) for c in cmd), flush=True)
    return subprocess.run([str(c) for c in cmd], cwd=ROOT, check=check,
                          text=True, capture_output=capture)


def video_packets(path: Path) -> int:
    r = run([ffprobe(), "-v", "error", "-select_streams", "v:0", "-count_packets",
             "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", path], capture=True)
    return int(r.stdout.strip().splitlines()[0])


def streams(path: Path) -> list:
    r = run([ffprobe(), "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate",
             "-of", "json", path], capture=True)
    return json.loads(r.stdout)["streams"]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--parts-dir", default="out/parts")
    ap.add_argument("--plan", default="prep/parts.json")
    ap.add_argument("--audio")
    ap.add_argument("--out")
    a = ap.parse_args()
    name = a.project
    plan = json.loads((ROOT / a.plan).read_text(encoding="utf-8"))
    if plan["project"] != name:
        raise SystemExit(f"{a.plan} is for project '{plan['project']}', not '{name}'")
    parts_dir = ROOT / a.parts_dir
    audio = ROOT / (a.audio or plan["audio"])
    out = ROOT / (a.out or f"out/{name}.mp4")
    out.parent.mkdir(parents=True, exist_ok=True)
    total = int(plan["total_frames"])

    # 1. every part present, with the planned frame count
    files, problems = [], []
    for p in plan["parts"]:
        f = parts_dir / f"part-{p['index']:02d}.mp4"
        want = p["end"] - p["start"] + 1
        if not f.is_file():
            problems.append(f"missing {f.relative_to(ROOT)}")
            continue
        got = video_packets(f)
        if got != want:
            problems.append(f"{f.name}: {got} frames, planned {want}")
        files.append((f, want))
    if problems:
        raise SystemExit("cannot join:\n  " + "\n  ".join(problems))
    print(f"{len(files)} parts, {sum(w for _, w in files)} frames planned, {total} frames in the project", flush=True)

    # 2. join the video parts (no audio in them)
    lst = parts_dir / "parts.txt"
    lst.write_text("".join(f"file '{f.name}'\n" for f, _ in files), encoding="utf-8")
    joined = parts_dir / "video-only.mp4"
    copy_cmd = [ffmpeg(), "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-an", "-c:v", "copy",
                "-movflags", "+faststart", joined]
    ok = run(copy_cmd, check=False).returncode == 0 and joined.is_file() and video_packets(joined) == total
    if not ok:
        print("stream-copy join did not give the full frame count; re-encoding the join", flush=True)
        reencode = [ffmpeg(), "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-an",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
                    "-r", str(plan["fps"]), "-movflags", "+faststart", joined]
        run(reencode)
    got = video_packets(joined)
    if got != total:
        raise SystemExit(f"joined video has {got} frames, expected {total}")
    print(f"joined video: {got} frames", flush=True)

    # 3. add the mixed audio (it ends where speech ends; the picture holds silent to the end)
    if not audio.is_file():
        raise SystemExit(f"audio file {audio.relative_to(ROOT)} is missing (run tools/prepare.py first)")
    mux = [ffmpeg(), "-y", "-v", "error", "-i", joined, "-i", audio, "-map", "0:v:0", "-map", "1:a:0",
           "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out]
    run(mux)

    # 4. checks on the finished file
    st = streams(out)
    kinds = [s["codec_type"] for s in st]
    frames = video_packets(out)
    v = next(s for s in st if s["codec_type"] == "video")
    print(f"final: {out.relative_to(ROOT)}: {v['width']}x{v['height']} {v['codec_name']} {v['r_frame_rate']} fps, "
          f"{frames} frames ({frames / plan['fps']:.2f} s), streams {kinds}", flush=True)
    if frames != total:
        raise SystemExit(f"final file has {frames} frames, expected {total}")
    if kinds.count("video") != 1 or kinds.count("audio") != 1:
        raise SystemExit(f"final file should have one video and one audio stream, got {kinds}")
    print(f"video ready: {out.relative_to(ROOT)}", flush=True)


if __name__ == "__main__":
    main()
