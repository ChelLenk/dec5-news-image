#!/usr/bin/env python3
"""Final renderer: 30 stories in a 1024x1024 square, two columns x 15 rows.
Usage: python3 render_image.py stories.json entry.png
Deterministic: same input -> same bytes (no timestamps, no randomness).
"""
import json, sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
BG = (12, 18, 32)        # navy page
CARD = (255, 255, 255)
INK = (15, 23, 42)
MUTED = (100, 116, 139)
ACCENT = (220, 38, 38)   # red
STRIP = (30, 41, 59)     # continent strip
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(text, fnt, width, draw):
    """Greedy word wrap to at most 2 lines; ellipsis if text was cut."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
            if len(lines) == 2:
                break
    if cur and len(lines) < 2:
        lines.append(cur)
    if " ".join(lines) != text:
        lines[-1] = lines[-1].rstrip() + "…"
    return lines[:2]


def main(inp, out):
    d = json.load(open(inp, encoding="utf-8"))
    stories = d["stories"]
    assert len(stories) == 30, f"expected 30 stories, got {len(stories)}"
    img = Image.new("RGB", (W, H), BG)
    dr = ImageDraw.Draw(img)

    # Header band.
    dr.rectangle([0, 0, W, 112], fill=ACCENT)
    dr.text((28, 10), d["title"], font=font(BOLD, 46), fill="white")
    dr.text((28, 62), d["date"], font=font(BOLD, 26), fill="white")
    dr.text((560, 72), d["subtitle"], font=font(REG, 15), fill=(255, 220, 220))

    # Continent strip.
    dr.rectangle([0, 112, W, 142], fill=STRIP)
    dr.text((28, 120), d["continents"], font=font(BOLD, 15), fill=(226, 232, 240))

    # Two columns x 15 rows of story cards.
    margin, gutter = 24, 16
    col_w = (W - 2 * margin - gutter) // 2
    card_h, pitch = 52, 55
    y0 = 152
    f_num = font(BOLD, 20)
    f_tag = font(BOLD, 11)
    f_head = font(BOLD, 16)
    for i, s in enumerate(stories):
        col, row = divmod(i, 15)
        x = margin + col * (col_w + gutter)
        y = y0 + row * pitch
        dr.rounded_rectangle([x, y, x + col_w, y + card_h], radius=8, fill=CARD)
        dr.text((x + 10, y + 13), f"{s['n']:02d}", font=f_num, fill=ACCENT)
        dr.text((x + 52, y + 5), s["tag"] + "  ·  " + s["source"],
                font=f_tag, fill=MUTED)
        lines = wrap(s["headline"], f_head, col_w - 62, dr)
        for j, line in enumerate(lines):
            dr.text((x + 52, y + 18 + j * 16), line, font=f_head, fill=INK)

    # Footer: date check + sources.
    dr.text((28, 988), d["date_check"], font=font(BOLD, 15), fill="white")
    dr.text((28, 1006), d["footer"], font=font(REG, 12), fill=(148, 163, 184))
    img.save(out)
    print(f"saved {out} {W}x{H} stories={len(stories)}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "entry.png")
