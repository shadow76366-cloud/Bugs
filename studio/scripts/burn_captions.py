"""Burn bold 1-3 word captions synced EXACTLY to real spoken word timestamps (words.json).

Matches studio/STYLE.md: bold white sans-serif, thick black outline, soft shadow,
subtle yellow highlight on key words, centered at ~69% height.
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from add_captions import find_font  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402


HIGHLIGHT_WORDS = {
    "three", "dates", "eighteen", "fail", "out", "mayor's", "job",
    "weird", "nobody", "third", "noah", "emma", "crush", "two"
}


def build_caption_chunks(words):
    """Group aligned words into punchy 1-3 word chunks keeping exact spoken start/end times."""
    chunks = []
    i = 0
    while i < len(words):
        w0 = words[i]
        # Break immediately on sentence-ending punctuation or short punchy clause
        if w0["word"].endswith((".", "!", "?", ",")):
            grp = [w0]
            i += 1
        elif i + 1 < len(words) and words[i + 1]["word"].endswith((".", "!", "?", ",")):
            grp = [w0, words[i + 1]]
            i += 2
        elif i + 2 < len(words) and (len(w0["word"]) + len(words[i + 1]["word"]) <= 6) and not words[i + 2]["word"].endswith((".", "!", "?")):
            grp = [w0, words[i + 1], words[i + 2]]
            i += 3
        elif i + 1 < len(words):
            grp = [w0, words[i + 1]]
            i += 2
        else:
            grp = [w0]
            i += 1

        text = " ".join(x["word"] for x in grp)
        start = float(grp[0]["start"])
        end = float(grp[-1]["end"])
        chunks.append((start, end, text))

    # Avoid micro-flicker gaps within a sentence; clear right after the very last word
    for k in range(len(chunks) - 1):
        gap = chunks[k + 1][0] - chunks[k][1]
        if 0 < gap < 0.14:
            chunks[k] = (chunks[k][0], chunks[k + 1][0], chunks[k][2])
    return chunks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames-dir", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--words", required=True, help="Path to real aligned words.json")
    ap.add_argument("--timeline", required=True, help="Path to timeline.json")
    ap.add_argument("--story-kit", default=None)
    ap.add_argument("--y", type=float, default=0.69)
    args = ap.parse_args()

    with open(args.words, "r", encoding="utf8") as f:
        words = json.load(f)
    with open(args.timeline, "r", encoding="utf8") as f:
        timeline = json.load(f)

    fps = int(timeline.get("fps", 30))
    chunks = build_caption_chunks(words)
    print(f"Prepared {len(chunks)} caption chunks synced to {len(words)} spoken words")

    os.makedirs(args.out_dir, exist_ok=True)
    font_path = find_font(args.story_kit)
    files = sorted(f for f in os.listdir(args.frames_dir) if f.endswith(".png"))
    if not files:
        raise RuntimeError(f"No PNG frames found in {args.frames_dir}")

    sample_img = Image.open(os.path.join(args.frames_dir, files[0]))
    w, h = sample_img.size
    font_size = int(w * 0.082)
    font = ImageFont.truetype(font_path, font_size) if font_path else ImageFont.load_default()
    stroke_w = max(4, int(font_size * 0.11))

    for idx, fname in enumerate(files):
        t = idx / float(fps)
        txt = next((c for s, e, c in chunks if s <= t <= e), "")
        img = Image.open(os.path.join(args.frames_dir, fname)).convert("RGBA")

        if txt:
            overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
            draw = ImageDraw.Draw(overlay)
            ws = txt.split()
            space_w = draw.textlength(" ", font=font)
            widths = [draw.textlength(wd, font=font) for wd in ws]
            total_w = sum(widths) + space_w * max(0, len(ws) - 1)
            x = (w - total_w) * 0.5
            y = h * args.y
            for wd, ww in zip(ws, widths):
                clean = wd.strip(".,!?\"'").lower()
                fill = "#FFD43B" if clean in HIGHLIGHT_WORDS else "#FFFFFF"
                draw.text((x + 4, y + 6), wd, font=font, fill=(0, 0, 0, 150),
                          stroke_width=stroke_w, stroke_fill=(0, 0, 0, 120))
                draw.text((x, y), wd, font=font, fill=fill,
                          stroke_width=stroke_w, stroke_fill="#000000")
                x += ww + space_w
            out = Image.alpha_composite(img, overlay).convert("RGB")
        else:
            out = img.convert("RGB")

        out.save(os.path.join(args.out_dir, fname))

    print(f"Burned real-time captions onto {len(files)} frames in {args.out_dir}")


if __name__ == "__main__":
    main()
