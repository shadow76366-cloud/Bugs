"""Reusable bold 1-3 word caption overlay (PIL).

Matches studio/STYLE.md:
- Bold rounded/geometric sans-serif font (Fredoka / Montserrat from story-kit)
- White fill, thick black outline/stroke, soft drop shadow
- Optional highlight colour on a key word
- Centered horizontally at ~65% frame height (below character faces)
"""
import argparse
import os

from PIL import Image, ImageDraw, ImageFont


def find_font(story_kit_root=None):
    candidates = []
    if story_kit_root:
        candidates += [
            os.path.join(story_kit_root, "assets", "fonts", "Montserrat-900.ttf"),
            os.path.join(story_kit_root, "assets", "fonts", "Montserrat-800.ttf"),
            os.path.join(story_kit_root, "assets", "fonts", "Fredoka-var.ttf"),
        ]
    candidates += [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return None


def draw_caption(img_path, out_path, text, story_kit_root=None, y_frac=0.66, highlight=None, highlight_color="#FFD43B"):
    img = Image.open(img_path).convert("RGBA")
    w, h = img.size
    font_size = int(w * 0.088)
    font_path = find_font(story_kit_root)
    font = ImageFont.truetype(font_path, font_size) if font_path else ImageFont.load_default()

    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    words = text.strip().split()
    stroke_w = max(4, int(font_size * 0.11))
    space_w = draw.textlength(" ", font=font)
    word_widths = [draw.textlength(wd, font=font) for wd in words]
    total_w = sum(word_widths) + space_w * max(0, len(words) - 1)

    x = (w - total_w) * 0.5
    y = h * y_frac

    for wd, ww in zip(words, word_widths):
        is_hl = highlight and wd.strip(".,!?\"'").lower() == highlight.lower()
        fill = highlight_color if is_hl else "#FFFFFF"
        # Soft drop shadow
        draw.text((x + 4, y + 6), wd, font=font, fill=(0, 0, 0, 150), stroke_width=stroke_w, stroke_fill=(0, 0, 0, 120))
        # Crisp white/highlight text with thick black outline
        draw.text((x, y), wd, font=font, fill=fill, stroke_width=stroke_w, stroke_fill="#000000")
        x += ww + space_w

    combined = Image.alpha_composite(img, overlay).convert("RGB")
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    combined.save(out_path, quality=95)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("output")
    ap.add_argument("--text", required=True)
    ap.add_argument("--story-kit", default=None)
    ap.add_argument("--y", type=float, default=0.66)
    ap.add_argument("--highlight", default=None)
    args = ap.parse_args()
    draw_caption(args.input, args.output, args.text, args.story_kit, args.y, args.highlight)
