"""Burn bold 1-3 word captions across rendered animation frames.

Matches studio/STYLE.md: bold white sans-serif, thick black outline, soft shadow,
subtle yellow highlight on key words, centered at ~68% height.
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from add_captions import find_font  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402


HIGHLIGHT_WORDS = {"three", "dates", "eighteen", "fail", "out", "mayor's", "job", "weird", "nobody", "third", "noah", "emma", "crush"}


def chunk_words(text, max_words=3):
    words = text.replace("one.Rumour", "one. Rumour").split()
    chunks = []
    i = 0
    while i < len(words):
        # 2-word punchy rhythm with occasional 1 or 3 word group
        n = 2
        if i < len(words) and words[i].endswith((".", ",", "!")):
            n = 1
        elif i + 2 < len(words) and len(words[i]) + len(words[i+1]) <= 6:
            n = 3
        chunks.append(" ".join(words[i:i + n]))
        i += n
    return chunks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames-dir", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--plan", default=os.path.join(HERE, "script_20s.json"))
    ap.add_argument("--story-kit", default=None)
    ap.add_argument("--y", type=float, default=0.69)
    args = ap.parse_args()

    with open(args.plan, "r", encoding="utf8") as f:
        plan = json.load(f)

    fps = int(plan.get("fps", 30))
    dur = float(plan.get("duration_s", 20.0))
    chunks = chunk_words(plan["script_exact"])
    total_chars = sum(len(c) for c in chunks)

    # Proportional timing across the 20s video
    timeline = []
    cur = 0.0
    for c in chunks:
        span = dur * (len(c) / max(1, total_chars))
        timeline.append((cur, cur + span, c))
        cur += span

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
        txt = next((c for s, e, c in timeline if s <= t < e), timeline[-1][2])
        img = Image.open(os.path.join(args.frames_dir, fname)).convert("RGBA")
        overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)

        words = txt.split()
        space_w = draw.textlength(" ", font=font)
        widths = [draw.textlength(wd, font=font) for wd in words]
        total_w = sum(widths) + space_w * max(0, len(words) - 1)
        x = (w - total_w) * 0.5
        y = h * args.y

        for wd, ww in zip(words, widths):
            clean = wd.strip(".,!?\"'").lower()
            fill = "#FFD43B" if clean in HIGHLIGHT_WORDS else "#FFFFFF"
            draw.text((x + 4, y + 6), wd, font=font, fill=(0, 0, 0, 150),
                      stroke_width=stroke_w, stroke_fill=(0, 0, 0, 120))
            draw.text((x, y), wd, font=font, fill=fill,
                      stroke_width=stroke_w, stroke_fill="#000000")
            x += ww + space_w

        out = Image.alpha_composite(img, overlay).convert("RGB")
        out.save(os.path.join(args.out_dir, fname))

    print(f"Burned captions onto {len(files)} frames in {args.out_dir}")


if __name__ == "__main__":
    main()
