#!/usr/bin/env python3
"""v2 renderer: portrait newspaper front page, 800x1024, for news-image-20261205.

Reads stories.json (v2: 12 featured cards with summaries + badges, 18-item
also-list, numbers strip, UTC timeline, world map, DATE CHECK footer) and
writes entry.png. Pillow only, no network, deterministic output.
Usage: python3 render_image.py stories.json entry.png
"""
import json
import math
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 800, 1024
PAPER = (247, 241, 227)      # cream newsprint
INK = (27, 42, 74)          # navy
INK_SOFT = (58, 68, 92)
RED = (180, 35, 24)
GOLD = (201, 162, 39)
MUTED = (110, 104, 88)
CARD = (255, 253, 247)
LINE = (200, 190, 168)
SEA = (214, 228, 231)
LAND = (178, 196, 150)
LAND_LINE = (150, 168, 124)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(text, fnt, width, dr):
    """Greedy word wrap to pixel width; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if dr.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(dr, x, y, lines, fnt, fill, leading):
    for ln in lines:
        dr.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


BADGE_FILL = {
    "CONFIRMED": (30, 122, 52),
    "OFFICIAL": (27, 42, 74),
    "REPORTED": (176, 124, 12),
    "CLAIM": (180, 35, 24),
}


def draw_badge(dr, x, y, badge):
    fnt = font(SANS_B, 8)
    tw = dr.textlength(badge, font=fnt)
    w = int(tw) + 10
    dr.rounded_rectangle([x, y, x + w, y + 13], radius=6,
                         fill=BADGE_FILL.get(badge, (100, 100, 100)))
    dr.text((x + 5, y + 2), badge, font=fnt, fill="white")
    return w


def scene_bg(dr, box, color):
    dr.rectangle(box, fill=color)


def draw_scene(dr, scene, box):
    """Flat drawn scene inside box (x0, y0, x1, y1). Simple PIL shapes only."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    if scene == "execution":
        scene_bg(dr, box, (58, 68, 92))
        dr.rectangle([x0 + 8, y0 + h - 26, x1 - 8, y0 + h - 18], fill=(247, 241, 227))
        for i in range(4):
            px = x0 + 14 + i * ((w - 28) // 3)
            dr.rectangle([px, y0 + 16, px + 7, y0 + h - 26], fill=(247, 241, 227))
        dr.rectangle([x0 + 8, y0 + 10, x1 - 8, y0 + 17], fill=(247, 241, 227))
        dr.polygon([(cx, y0 + 4), (cx + 14, y0 + 14), (cx - 14, y0 + 14)],
                   fill=(201, 162, 39))
    elif scene == "bitcoin":
        scene_bg(dr, box, (253, 236, 180))
        dr.ellipse([cx - 22, cy - 24, cx + 22, cy + 20], fill=(240, 178, 42),
                   outline=(180, 130, 10), width=2)
        dr.text((cx - 11, cy - 17), "B", font=font(SANS_B, 30), fill=(255, 255, 255))
        dr.line([(x0 + 6, y0 + 10), (x0 + 20, y0 + 26), (x0 + 34, y0 + 16),
                 (x0 + 48, y0 + 34)], fill=(180, 35, 24), width=3)
        dr.polygon([(x0 + 48, y0 + 34), (x0 + 40, y0 + 34), (x0 + 48, y0 + 26)],
                   fill=(180, 35, 24))
    elif scene == "ballot":
        scene_bg(dr, box, (226, 232, 214))
        dr.ellipse([cx - 26, cy - 6, cx + 26, cy + 8], fill=(160, 120, 70))
        dr.rectangle([cx - 26, cy - 6, cx + 26, cy + 22], fill=(190, 148, 92))
        dr.ellipse([cx - 26, cy + 14, cx + 26, cy + 28], fill=(160, 120, 70))
        for dx, dy, c in [(-14, -16, (180, 35, 24)), (0, -20, (27, 42, 74)),
                          (14, -14, (30, 122, 52)), (6, -26, (201, 162, 39))]:
            dr.ellipse([cx + dx - 6, cy + dy - 6, cx + dx + 6, cy + dy + 6],
                       fill=c, outline="white", width=1)
    elif scene == "jet":
        scene_bg(dr, box, (183, 213, 232))
        dr.polygon([(x0 + 8, cy), (x0 + 34, cy - 8), (x1 - 10, cy - 2),
                    (x0 + 34, cy + 6)], fill=(90, 100, 115))
        dr.polygon([(x0 + 30, cy - 4), (x0 + 44, cy - 18), (x0 + 50, cy - 4)],
                   fill=(70, 80, 95))
        dr.rectangle([x0, y1 - 12, x1, y1], fill=(58, 110, 140))
        dr.arc([x0 + 4, y1 - 18, x0 + 30, y1 - 4], 180, 360, fill="white", width=2)
        dr.text((x1 - 20, y0 + 4), "?", font=font(SANS_B, 22), fill=(180, 35, 24))
    elif scene == "mine":
        scene_bg(dr, box, (232, 214, 180))
        dr.polygon([(x0, y1), (cx - 8, y0 + 8), (x1, y1)], fill=(150, 118, 80))
        dr.polygon([(x0 + 6, y1), (cx - 2, y0 + 26), (x1 - 6, y1)], fill=(120, 94, 62))
        dr.pieslice([cx - 16, y1 - 26, cx + 16, y1 + 6], 180, 360, fill=(40, 32, 24))
        dr.ellipse([cx - 12, y0 + 6, cx + 12, y0 + 16], fill=(240, 178, 42))
        dr.rectangle([cx - 12, y0 + 14, cx + 12, y0 + 17], fill=(200, 140, 20))
    elif scene == "kyiv":
        scene_bg(dr, box, (44, 48, 72))
        for bx, bh, bw in [(6, 26, 14), (24, 38, 12), (40, 30, 14), (58, 20, 12)]:
            dr.rectangle([x0 + bx, y1 - bh, x0 + bx + bw, y1], fill=(90, 96, 120))
            dr.rectangle([x0 + bx + 3, y1 - bh + 4, x0 + bx + 7, y1 - bh + 8],
                         fill=(240, 200, 90))
        for ang in range(0, 360, 45):
            r1, r2 = 4, 14
            a = math.radians(ang)
            dr.line([(cx + int(r1 * math.cos(a)), cy - 8 + int(r1 * math.sin(a))),
                     (cx + int(r2 * math.cos(a)), cy - 8 + int(r2 * math.sin(a)))],
                    fill=(240, 140, 40), width=2)
        dr.ellipse([cx - 4, cy - 12, cx + 4, cy - 4], fill=(255, 220, 120))
    elif scene == "asteroid":
        scene_bg(dr, box, (30, 34, 56))
        for sx, sy in [(8, 8), (24, 18), (58, 6), (66, 22), (14, 30), (48, 32)]:
            dr.ellipse([x0 + sx, y0 + sy, x0 + sx + 2, y0 + sy + 2], fill="white")
        dr.ellipse([cx - 16, cy - 12, cx + 16, cy + 18], fill=(150, 148, 140),
                   outline=(110, 108, 100), width=2)
        for dx, dy in [(-6, -4), (6, 6), (0, 10)]:
            dr.ellipse([cx + dx - 3, cy + dy - 3, cx + dx + 3, cy + dy + 3],
                       fill=(120, 118, 110))
        dr.line([(cx + 18, cy - 18), (x1 - 6, y0 + 6)], fill=(240, 200, 90), width=2)
        dr.rectangle([x1 - 14, y0 + 2, x1 - 4, y0 + 10], fill=(240, 200, 90))
    elif scene == "pool":
        scene_bg(dr, box, (158, 205, 230))
        for ly in [y0 + 12, y0 + 26, y0 + 40]:
            dr.line([(x0 + 4, ly), (x1 - 4, ly)], fill="white", width=2)
        dr.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(240, 178, 42))
        dr.arc([cx - 8, cy - 8, cx + 8, cy + 8], 200, 340, fill=(27, 42, 74), width=2)
        dr.line([(cx - 22, cy + 14), (cx + 22, cy + 14)], fill="white", width=3)
    elif scene == "f1":
        scene_bg(dr, box, (228, 228, 228))
        dr.rectangle([x0, cy + 8, x1, y1 - 6], fill=(90, 90, 90))
        dr.line([(x0, cy + 16), (x1, cy + 16)], fill="white", width=2)
        dr.polygon([(x0 + 10, cy + 2), (x0 + 34, cy - 6), (x0 + 52, cy - 6),
                    (x0 + 58, cy + 2)], fill=(200, 30, 30))
        dr.rectangle([x0 + 20, cy - 12, x0 + 36, cy - 4], fill=(200, 30, 30))
        for wx in [16, 50]:
            dr.ellipse([x0 + wx, cy - 2, x0 + wx + 12, cy + 10], fill=(20, 20, 20))
        for i in range(3):
            for j in range(2):
                if (i + j) % 2 == 0:
                    dr.rectangle([x1 - 18 + i * 5, y0 + 4 + j * 5,
                                  x1 - 13 + i * 5, y0 + 9 + j * 5], fill=(20, 20, 20))
    elif scene == "football":
        scene_bg(dr, box, (86, 160, 84))
        dr.ellipse([cx - 26, cy - 20, cx + 26, cy + 20], outline="white", width=2)
        dr.line([(cx, y0 + 4), (cx, y1 - 4)], fill="white", width=2)
        dr.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill="white",
                   outline=(40, 40, 40), width=1)
        dr.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(40, 40, 40))
    elif scene == "oil":
        scene_bg(dr, box, (40, 52, 70))
        dr.polygon([(x0 + 8, y1 - 8), (x0 + 18, cy + 2), (x1 - 18, cy + 2),
                    (x1 - 8, y1 - 8)], fill=(120, 90, 60))
        dr.rectangle([x0 + 18, cy - 12, x1 - 18, cy + 4], fill=(150, 116, 78))
        dr.rectangle([x0 + 24, cy - 22, x0 + 30, cy - 10], fill=(150, 116, 78))
        dr.text((cx - 12, y0 + 4), "0", font=font(SANS_B, 26), fill=(240, 200, 90))
        dr.line([(x0 + 6, y1 - 4), (x1 - 6, y1 - 4)], fill=(90, 140, 170), width=2)
    elif scene == "convoy":
        scene_bg(dr, box, (222, 226, 232))
        dr.rectangle([x0, cy + 6, x1, y1 - 4], fill=(90, 90, 90))
        dr.line([(x0, cy + 14), (x1, cy + 14)], fill=(240, 200, 90), width=2)
        for ox, col in [(8, (180, 35, 24)), (38, (27, 42, 74))]:
            dr.rectangle([x0 + ox, cy - 8, x0 + ox + 24, cy + 4], fill=col)
            dr.rectangle([x0 + ox + 5, cy - 14, x0 + ox + 18, cy - 8], fill=col)
            for wx in [ox + 3, ox + 17]:
                dr.ellipse([x0 + wx, cy + 2, x0 + wx + 6, cy + 8], fill=(20, 20, 20))
        for dx, dy in [(56, 2), (62, 10), (52, 14)]:
            dr.ellipse([x0 + dx, y0 + dy, x0 + dx + 5, y0 + dy + 5], fill=(120, 120, 120))
    else:
        scene_bg(dr, box, (220, 220, 220))
        dr.text((x0 + 6, cy - 8), "5 DEC", font=font(SANS_B, 12), fill=INK)


# --- World map (stylised, equirectangular) ---------------------------------
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
     (-75, 72), (-65, 60), (-55, 52), (-60, 46), (-70, 44), (-75, 38),
     (-80, 32), (-84, 30), (-90, 21), (-97, 16), (-105, 20), (-115, 28),
     (-125, 40), (-125, 48), (-135, 58), (-155, 58), (-165, 60)],
    # South America
    [(-80, 10), (-75, 5), (-60, 5), (-50, 0), (-40, -5), (-35, -10),
     (-40, -20), (-48, -28), (-58, -35), (-65, -45), (-70, -55), (-73, -50),
     (-73, -35), (-70, -20), (-80, -5), (-81, 0)],
    # Africa
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31), (35, 28),
     (43, 12), (51, 11), (48, 0), (40, -10), (35, -20), (28, -33), (18, -35),
     (12, -18), (8, 4), (-8, 5), (-17, 15)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 60), (30, 70), (35, 68), (40, 60), (35, 50),
     (30, 46), (28, 41), (23, 36), (19, 40), (12, 44), (8, 44), (3, 42),
     (-2, 37), (-9, 37)],
    # Asia
    [(35, 68), (45, 70), (60, 70), (70, 72), (90, 75), (110, 76), (130, 72),
     (150, 70), (170, 66), (178, 65), (170, 60), (162, 56), (158, 52),
     (142, 50), (140, 40), (135, 35), (130, 33), (127, 35), (122, 38),
     (120, 32), (115, 22), (108, 18), (105, 10), (100, 8), (98, 15),
     (95, 20), (90, 22), (88, 22), (85, 19), (80, 15), (77, 8), (75, 12),
     (72, 20), (68, 23), (66, 25), (60, 25), (57, 26), (52, 28), (50, 30),
     (48, 30), (44, 29), (40, 32), (36, 36), (35, 42), (40, 45), (45, 48),
     (48, 52), (50, 55), (55, 60), (60, 65)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32), (132, -32),
     (137, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27),
     (150, -22), (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
     (132, -12), (130, -13), (126, -14), (122, -17), (118, -20), (113, -22)],
    # Greenland
    [(-55, 60), (-45, 60), (-40, 65), (-30, 68), (-22, 70), (-25, 75),
     (-35, 78), (-50, 76), (-58, 70), (-58, 64)],
]


def project(lon, lat, box):
    x0, y0, x1, y1 = box
    x = x0 + (lon + 180.0) / 360.0 * (x1 - x0)
    y = y0 + (75.0 - lat) / 130.0 * (y1 - y0)
    return x, y


def draw_map(dr, box, featured):
    dr.rectangle(box, fill=SEA)
    for poly in CONTINENTS:
        pts = [project(lon, lat, box) for lon, lat in poly]
        dr.polygon(pts, fill=LAND, outline=LAND_LINE)
    f_pin = font(SANS_B, 8)
    for s in featured:
        px, py = project(s["lon"], s["lat"], box)
        r = 9
        dr.ellipse([px - r, py - r, px + r, py + r], fill=RED,
                   outline="white", width=1)
        label = str(s["n"])
        tw = dr.textlength(label, font=f_pin)
        dr.text((px - tw / 2, py - 6), label, font=f_pin, fill="white")


def draw_masthead(dr, d, y):
    f_kicker = font(SANS_B, 13)
    f_date = font(SERIF_B, 38)
    f_sub = font(SANS, 12)
    dr.line([(24, y + 2), (W - 24, y + 2)], fill=INK, width=2)
    kicker = d["title"]
    tw = dr.textlength(kicker, font=f_kicker)
    dr.text(((W - tw) / 2, y + 8), kicker, font=f_kicker, fill=RED)
    date = d["date"]
    tw = dr.textlength(date, font=f_date)
    dr.text(((W - tw) / 2, y + 26), date, font=f_date, fill=INK)
    sub = d["subtitle"]
    tw = dr.textlength(sub, font=f_sub)
    dr.text(((W - tw) / 2, y + 68), sub, font=f_sub, fill=INK_SOFT)
    dr.line([(24, y + 88), (W - 24, y + 88)], fill=INK, width=1)
    return y + 96


def draw_numbers(dr, d, y):
    f_big = font(SANS_B, 20)
    f_lab = font(SANS, 9)
    f_head = font(SANS_B, 10)
    dr.text((24, y), "SATURDAY IN NUMBERS", font=f_head, fill=RED)
    y += 16
    items = d["numbers"]
    box_w = (W - 48 - (len(items) - 1) * 6) // len(items)
    box_h = 40
    for i, it in enumerate(items):
        x = 24 + i * (box_w + 6)
        dr.rounded_rectangle([x, y, x + box_w, y + box_h], radius=6,
                             fill=CARD, outline=LINE, width=1)
        big = it["big"]
        tw = dr.textlength(big, font=f_big)
        dr.text((x + (box_w - tw) / 2, y + 4), big, font=f_big, fill=INK)
        lines = wrap(it["label"], f_lab, box_w - 8, dr)[:2]
        ly = y + 26
        for ln in lines:
            tw = dr.textlength(ln, font=f_lab)
            dr.text((x + (box_w - tw) / 2, ly), ln, font=f_lab, fill=MUTED)
            ly += 10
    return y + box_h + 4


def draw_timeline(dr, d, y):
    f_head = font(SANS_B, 10)
    f_time = font(SANS_B, 11)
    f_txt = font(SANS, 10)
    dr.text((24, y), "THE DAY IN UTC", font=f_head, fill=RED)
    y += 15
    items = d["timeline"]
    col_w = (W - 48) // len(items)
    dr.line([(24, y + 6), (W - 24, y + 6)], fill=GOLD, width=2)
    for i, it in enumerate(items):
        x = 24 + i * col_w
        dr.ellipse([x + 2, y + 2, x + 10, y + 10], fill=RED, outline="white")
        dr.text((x + 2, y + 14), it["time"], font=f_time, fill=INK)
        lines = wrap(it["text"], f_txt, col_w - 10, dr)[:2]
        draw_wrapped(dr, x + 2, y + 28, lines, f_txt, INK_SOFT, 12)
    return y + 56


def draw_lead_cards(dr, featured, y, card_h):
    """Top 3: 3 columns, illustrated scene + headline + summary + WHY IT MATTERS."""
    f_num = font(SANS_B, 13)
    f_head = font(SANS_B, 14)
    f_sum = font(SANS, 11)
    f_why = font(SANS, 10)
    f_why_b = font(SANS_B, 10)
    f_src = font(SANS, 9)
    cols = 3
    gap = 10
    cw = (W - 48 - (cols - 1) * gap) // cols
    for i, s in enumerate(featured[:3]):
        x = 24 + i * (cw + gap)
        dr.rounded_rectangle([x, y, x + cw, y + card_h], radius=8,
                             fill=CARD, outline=LINE, width=1)
        # number tab + scene
        dr.rounded_rectangle([x, y, x + 26, y + 20], radius=6, fill=RED)
        dr.text((x + 8, y + 3), str(s["n"]), font=f_num, fill="white")
        draw_scene(dr, s["scene"], (x + 1, y + 21, x + cw - 1, y + 21 + 70))
        ty = y + 21 + 70 + 6
        lines = wrap(s["headline"], f_head, cw - 16, dr)[:2]
        ty = draw_wrapped(dr, x + 8, ty, lines, f_head, INK, 16)
        ty += 3
        lines = wrap(s["summary"], f_sum, cw - 16, dr)[:3]
        ty = draw_wrapped(dr, x + 8, ty, lines, f_sum, INK_SOFT, 13)
        ty += 4
        why_lines = wrap("WHY IT MATTERS: " + s["why"], f_why, cw - 16, dr)[:2]
        # bold lead-in on first line
        dr.text((x + 8, ty), "WHY IT MATTERS:", font=f_why_b, fill=RED)
        lead_w = dr.textlength("WHY IT MATTERS: ", font=f_why_b)
        first = why_lines[0][len("WHY IT MATTERS: "):] if why_lines else ""
        dr.text((x + 8 + lead_w, ty), first, font=f_why, fill=INK_SOFT)
        ty += 12
        for ln in why_lines[1:]:
            dr.text((x + 8, ty), ln, font=f_why, fill=INK_SOFT)
            ty += 12
        # source + badge pinned to card bottom, badge right-aligned
        bw = int(dr.textlength(s["badge"], font=font(SANS_B, 8))) + 10
        dr.rounded_rectangle([x + cw - 8 - bw, y + card_h - 20,
                              x + cw - 8, y + card_h - 7], radius=6,
                             fill=BADGE_FILL.get(s["badge"], (100, 100, 100)))
        dr.text((x + cw - 8 - bw + 5, y + card_h - 18), s["badge"],
                font=font(SANS_B, 8), fill="white")
        dr.text((x + 8, y + card_h - 18), s["source"], font=f_src, fill=MUTED)
    return y + card_h + 8


def draw_feature_grid(dr, featured, y, row_h):
    """Featured 4-12: 3x3 grid, small scene at left, headline + summary + badge."""
    f_num = font(SANS_B, 11)
    f_head = font(SANS_B, 12)
    f_sum = font(SANS, 10)
    f_src = font(SANS, 8)
    cols = 3
    gap = 10
    cw = (W - 48 - (cols - 1) * gap) // cols
    for idx, s in enumerate(featured[3:]):
        row, col = divmod(idx, cols)
        x = 24 + col * (cw + gap)
        cy = y + row * (row_h + 8)
        dr.rounded_rectangle([x, cy, x + cw, cy + row_h], radius=8,
                             fill=CARD, outline=LINE, width=1)
        draw_scene(dr, s["scene"], (x + 1, cy + 1, x + 62, cy + row_h - 1))
        dr.rounded_rectangle([x + 1, cy + 1, x + 21, cy + 16], radius=5, fill=RED)
        dr.text((x + 7, cy + 3), str(s["n"]), font=f_num, fill="white")
        tx = x + 70
        lines = wrap(s["headline"], f_head, cw - 78, dr)[:2]
        ty = draw_wrapped(dr, tx, cy + 5, lines, f_head, INK, 14)
        lines = wrap(s["summary"], f_sum, cw - 78, dr)[:2]
        ty = draw_wrapped(dr, tx, ty + 2, lines, f_sum, INK_SOFT, 12)
        bw = int(dr.textlength(s["badge"], font=font(SANS_B, 8))) + 10
        dr.rounded_rectangle([x + cw - 8 - bw, cy + row_h - 18,
                              x + cw - 8, cy + row_h - 5], radius=6,
                             fill=BADGE_FILL.get(s["badge"], (100, 100, 100)))
        dr.text((x + cw - 8 - bw + 5, cy + row_h - 16), s["badge"],
                font=font(SANS_B, 8), fill="white")
        dr.text((tx, cy + row_h - 16), s["source"], font=f_src, fill=MUTED)
    return y + 3 * row_h + 2 * 8 + 8


def draw_also(dr, also, y):
    f_head = font(SANS_B, 10)
    f_item = font(SANS_B, 10)
    f_src = font(SANS, 9)
    dr.text((24, y), "ALSO ON 5 DECEMBER", font=f_head, fill=RED)
    y += 15
    cols = 3
    gap = 10
    cw = (W - 48 - (cols - 1) * gap) // cols
    rows = (len(also) + cols - 1) // cols
    for idx, s in enumerate(also):
        row, col = divmod(idx, cols)
        x = 24 + col * (cw + gap)
        iy = y + row * 24
        dr.text((x, iy), f"{s['n']:02d}", font=font(SANS_B, 10), fill=RED)
        lines = wrap(s["headline"], f_item, cw - 26, dr)[:2]
        draw_wrapped(dr, x + 24, iy, lines, f_item, INK, 12)
    return y + rows * 24 + 4


def draw_footer(dr, d, y):
    f_head = font(SANS_B, 10)
    f_left = font(SANS, 9)
    f_foot = font(SANS, 8)
    dr.line([(24, y), (W - 24, y)], fill=INK, width=1)
    y += 5
    dr.text((24, y), "DATE CHECK — WHAT WE LEFT OUT, AND WHY", font=f_head, fill=RED)
    y += 14
    lines = wrap(d["left_out"], f_left, W - 48, dr)
    y = draw_wrapped(dr, 24, y, lines, f_left, INK_SOFT, 11)
    y += 4
    dr.text((24, y), "Badges: CONFIRMED verified  ·  OFFICIAL official source  ·  "
            "REPORTED reported, not independently confirmed  ·  "
            "CLAIM one-sided claim, not established", font=f_foot, fill=MUTED)
    y += 12
    lines = wrap(d["footer"], f_foot, W - 48, dr)
    y = draw_wrapped(dr, 24, y, lines, f_foot, MUTED, 10)
    return y


def main(inp, out):
    d = json.load(open(inp, encoding="utf-8"))
    featured = d["featured"]
    also = d["also"]
    assert len(featured) == 12, f"expected 12 featured, got {len(featured)}"
    assert len(featured) + len(also) == 30, (
        f"expected 30 stories, got {len(featured) + len(also)}")
    img = Image.new("RGB", (W, H), PAPER)
    dr = ImageDraw.Draw(img)
    y = 10
    y = draw_masthead(dr, d, y)
    y = draw_numbers(dr, d, y)
    y = draw_timeline(dr, d, y)
    y = draw_lead_cards(dr, featured, y, card_h=224)
    y = draw_feature_grid(dr, featured, y, row_h=78)
    # world map strip
    f_head = font(SANS_B, 10)
    dr.text((24, y), "WHERE IT HAPPENED — 12 FEATURED STORIES PINNED",
            font=f_head, fill=RED)
    y += 15
    draw_map(dr, (24, y, W - 24, y + 44), featured)
    y += 44 + 6
    y = draw_also(dr, also, y)
    y = draw_footer(dr, d, y)
    assert y <= H, f"layout overflow: ended at y={y}, canvas H={H}"
    img.save(out)
    print(f"saved {out} {W}x{H} featured={len(featured)} "
          f"also={len(also)} end_y={y}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "entry.png")
