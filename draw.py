#!/usr/bin/env python3
"""Render the 27 November 2026 news image (1024x1024 PNG).

A newspaper front page drawn with Pillow from the day's wire reports:
the Strait of Hormuz blockade escalation leads, with the EU summit
deadlock, Russia's overnight drone attack on Ukraine, New Zealand's
hung parliament, U.S. Thanksgiving storms and Gaza strikes below,
plus a ticker of the day's other developments. Only events that
happened, or were first reported, on Friday 27 November 2026 appear.
Run: python3 draw.py  ->  writes entry.png beside this file.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024

PAPER = (247, 243, 232)
INK = (20, 20, 20)
NAVY = (22, 40, 63)
RED = (179, 40, 45)
GOLD = (232, 185, 60)
GRAY = (110, 108, 100)
DARK = (28, 32, 40)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)


def star_points(cx, cy, r_out, r_in, rot=-90.0, n=5):
    pts = []
    for i in range(2 * n):
        r = r_out if i % 2 == 0 else r_in
        a = math.radians(rot + i * 180.0 / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def sea_panel(d, x0, y0, x1, y1):
    """Strait of Hormuz: tanker on the sea under a dashed blockade line."""
    top, bot = (127, 178, 217), (30, 90, 138)
    bands = 48
    for i in range(bands):
        t = i / (bands - 1)
        col = tuple(int(top[c] + (bot[c] - top[c]) * t) for c in range(3))
        yy0 = y0 + (y1 - y0) * i // bands
        yy1 = y0 + (y1 - y0) * (i + 1) // bands
        d.rectangle([x0, yy0, x1, yy1], fill=col)
    # sun glow
    d.ellipse([x0 + 330, y0 + 28, x0 + 430, y0 + 128], fill=(245, 220, 150))
    d.ellipse([x0 + 350, y0 + 48, x0 + 410, y0 + 108], fill=(252, 238, 190))
    # dashed blockade line
    dash_y = y0 + 78
    x = x0 + 16
    while x < x1 - 16:
        d.line([x, dash_y, min(x + 26, x1 - 16), dash_y], fill=(255, 255, 255), width=5)
        x += 40
    d.text((x0 + 18, dash_y - 30), "BLOCKADE LINE", font=SANS_B(19), fill=(255, 255, 255))
    # jet silhouette with contrail
    jx, jy = x1 - 150, y0 + 52
    d.line([jx - 120, jy + 34, jx - 18, jy + 8], fill=(255, 255, 255), width=4)
    jet = [(jx, jy), (jx + 62, jy + 12), (jx + 70, jy + 18), (jx + 30, jy + 22),
           (jx + 22, jy + 34), (jx + 8, jy + 30), (jx + 14, jy + 20), (jx - 8, jy + 16)]
    d.polygon(jet, fill=(20, 24, 30))
    # tanker: hull, deck, containers, bridge
    hull_y = y1 - 74
    hull = [(x0 + 40, hull_y), (x0 + 470, hull_y), (x0 + 440, hull_y + 52),
            (x0 + 70, hull_y + 52)]
    d.polygon(hull, fill=(16, 18, 22))
    d.rectangle([x0 + 40, hull_y - 6, x0 + 470, hull_y + 2], fill=(179, 40, 45))
    cont_cols = [(198, 70, 52), (232, 185, 60), (52, 120, 92), (198, 70, 52), (70, 110, 160)]
    cx = x0 + 66
    for i, col in enumerate(cont_cols):
        ch = 44 if i % 2 == 0 else 34
        d.rectangle([cx, hull_y - 6 - ch, cx + 62, hull_y - 6], fill=col, outline=(20, 20, 20))
        cx += 68
    d.rectangle([x0 + 428, hull_y - 66, x0 + 468, hull_y - 6], fill=(240, 240, 235))
    for wy in range(hull_y - 58, hull_y - 12, 14):
        d.rectangle([x0 + 434, wy, x0 + 462, wy + 8], fill=(22, 40, 63))
    # bow wave
    for k in range(3):
        d.arc([x0 + 8 + k * 12, hull_y + 28 + k * 6, x0 + 90 + k * 12, hull_y + 60 + k * 6],
              start=200, end=340, fill=(255, 255, 255), width=4)


def eu_panel(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(28, 62, 140))
    cx, cy = x0 + 58, (y0 + y1) // 2
    for k in range(12):
        a = math.radians(k * 30 - 90)
        sx, sy = cx + 36 * math.cos(a), cy + 36 * math.sin(a)
        d.polygon(star_points(sx, sy, 9, 3.8), fill=GOLD)
    d.text((x0 + 112, cy - 24), "\u20ac45bn", font=SERIF_B(44), fill=(255, 255, 255))
    d.rectangle([x0 + 292, cy - 18, x0 + 428, cy + 18], outline=(255, 110, 110), width=3)
    d.text((x0 + 302, cy - 13), "NO DEAL", font=SANS_B(20), fill=(255, 130, 130))


def drones_panel(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(14, 20, 34))
    for k in range(26):  # stars
        sx = x0 + 14 + (k * 67) % (x1 - x0 - 28)
        sy = y0 + 8 + (k * 37) % 30
        d.ellipse([sx, sy, sx + 3, sy + 3], fill=(220, 225, 235))
    for (dx, dy, s) in [(x0 + 90, y0 + 52, 1.0), (x0 + 250, y0 + 34, 0.8), (x0 + 380, y0 + 58, 0.9)]:
        d.rectangle([dx - 16 * s, dy - 6 * s, dx + 16 * s, dy + 6 * s], fill=(200, 205, 215))
        d.line([dx - 30 * s, dy - 12 * s, dx + 30 * s, dy - 12 * s], fill=(160, 165, 175), width=3)
        d.line([dx - 30 * s, dy + 12 * s, dx + 30 * s, dy + 12 * s], fill=(160, 165, 175), width=3)
        d.line([dx - 6 * s, dy + 6 * s, dx - 10 * s, dy + 20 * s], fill=(160, 165, 175), width=3)
        d.line([dx + 6 * s, dy + 6 * s, dx + 10 * s, dy + 20 * s], fill=(160, 165, 175), width=3)
    for (bx, by, r) in [(x0 + 170, y0 + 62, 20), (x0 + 330, y0 + 44, 14)]:
        d.polygon(star_points(bx, by, r, r * 0.45), fill=(240, 150, 40))
        d.polygon(star_points(bx, by, r * 0.55, r * 0.25), fill=(250, 220, 120))


def nz_panel(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(24, 68, 52))
    cx, cy = (x0 + x1) // 2, y1 - 4
    for ring, col, n in [(38, (210, 215, 220), 9), (26, (90, 140, 200), 7), (14, (200, 70, 70), 5)]:
        for k in range(n):
            a = math.radians(200 + k * (140.0 / max(n - 1, 1)))
            sx, sy = cx + ring * math.cos(a), cy + (ring - 4) * math.sin(a)
            d.ellipse([sx - 5, sy - 5, sx + 5, sy + 5], fill=col)
    d.text((x0 + 12, y0 + 4), "65 / 130", font=SANS_B(20), fill=(255, 255, 255))


def storms_panel(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(96, 116, 138))
    for (ex, ey, r) in [(x0 + 52, y0 + 16, 18), (x0 + 86, y0 + 10, 22), (x0 + 122, y0 + 18, 16),
                        (x0 + 190, y0 + 14, 20), (x0 + 222, y0 + 18, 14)]:
        d.ellipse([ex - r, ey - r // 2, ex + r, ey + r // 2], fill=(235, 238, 242))
    d.rectangle([x0 + 30, y0 + 22, x0 + 244, y0 + 30], fill=(235, 238, 242))
    for k in range(7):
        rx = x0 + 26 + k * 32
        d.line([rx, y0 + 32, rx - 9, y0 + 46], fill=(210, 225, 245), width=3)
    bolt = [(x0 + 262, y0 + 26), (x0 + 242, y0 + 26), (x0 + 252, y0 + 36),
            (x0 + 240, y0 + 36), (x0 + 258, y0 + 52), (x0 + 252, y0 + 36), (x0 + 264, y0 + 36)]
    d.polygon(bolt, fill=GOLD)


def gaza_panel(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(226, 148, 96))
    d.ellipse([x0 + 232, y0 + 6, x0 + 272, y0 + 46], fill=(246, 205, 140))
    for (sx, sy, sw) in [(x0 + 10, y0 + 24, 34), (x0 + 52, y0 + 14, 30),
                         (x0 + 90, y0 + 28, 40), (x0 + 138, y0 + 18, 30),
                         (x0 + 176, y0 + 30, 36), (x0 + 220, y0 + 24, 30),
                         (x0 + 258, y0 + 30, 34)]:
        d.rectangle([sx, sy, sx + sw, y1], fill=(52, 44, 44))
    for (px, py, r) in [(x0 + 70, y0 + 6, 10), (x0 + 82, y0 + 2, 8), (x0 + 155, y0 + 8, 9)]:
        d.ellipse([px - r, py - r, px + r, py + r], fill=(120, 116, 112))


def story_panel(d, x0, y0, x1, y1, art_fn, kicker, headline, sub,
                head_size=30, sub_size=20, art_h=76):
    d.rectangle([x0, y0, x1, y1], fill=PAPER, outline=INK, width=3)
    art_fn(d, x0 + 3, y0 + 3, x1 - 3, y0 + 3 + art_h)
    d.line([x0, y0 + 3 + art_h, x1, y0 + 3 + art_h], fill=INK, width=3)
    tx = x0 + 16
    ty = y0 + 3 + art_h + 8
    d.text((tx, ty), kicker, font=SANS_B(19), fill=RED)
    ty += 26
    lines = wrap(d, headline, SERIF_B(head_size), x1 - x0 - 32)
    ty = draw_lines(d, lines, tx, ty, SERIF_B(head_size), INK, head_size + 6)
    ty += 4
    sub_lines = wrap(d, sub, SANS(sub_size), x1 - x0 - 32)
    draw_lines(d, sub_lines, tx, ty, SANS(sub_size), (52, 52, 52), sub_size + 6)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # masthead
    d.line([24, 10, 1000, 10], fill=INK, width=3)
    d.text((512, 18), "THE WORLD TODAY", font=SERIF_B(58), fill=INK, anchor="ma")
    d.rectangle([24, 84, 1000, 90], fill=RED)
    d.text((512, 96), "FRIDAY, 27 NOVEMBER 2026", font=SANS_B(30), fill=RED, anchor="ma")
    # lead story
    lx0, ly0, lx1, ly1 = 24, 130, 1000, 450
    d.rectangle([lx0, ly0, lx1, ly1], fill=PAPER, outline=INK, width=3)
    sea_panel(d, lx0 + 3, ly0 + 3, lx0 + 503, ly1 - 3)
    d.line([lx0 + 506, ly0, lx0 + 506, ly1], fill=INK, width=3)
    tx = lx0 + 524
    d.text((tx, ly0 + 16), "STRAIT OF HORMUZ", font=SANS_B(23), fill=RED)
    head = wrap(d, "U.S. disables ship running Iran blockade", SERIF_B(40), lx1 - tx - 18)
    y = draw_lines(d, head, tx, ly0 + 48, SERIF_B(40), INK, 46)
    y += 6
    sub = wrap(d, "CENTCOM stopped the Pacific Archer in the Gulf of Oman. Tehran vows action \u201cfrom air and sea.\u201d",
               SANS(23), lx1 - tx - 18)
    y = draw_lines(d, sub, tx, y, SANS(23), (52, 52, 52), 29)
    y += 8
    d.text((tx, y), "Oil nears $96 on supply fears.", font=SANS_B(23), fill=INK)
    # second row
    story_panel(d, 24, 462, 500, 706, eu_panel, "EUROPE",
                "EU summit fails on Ukraine aid",
                "Leaders leave the \u20ac45bn loan and 2028\u201334 budget undecided until December.",
                head_size=30, sub_size=20, art_h=76)
    story_panel(d, 524, 462, 1000, 706, drones_panel, "UKRAINE WAR",
                "Russia fires 155 drones overnight",
                "110 downed, 27 sites hit; NATO jets scrambled as Estonia warned.",
                head_size=30, sub_size=20, art_h=76)
    # third row
    story_panel(d, 24, 718, 336, 922, nz_panel, "NEW ZEALAND",
                "Hung parliament in New Zealand",
                "Coalition falls one seat short of a majority.", head_size=25, sub_size=19, art_h=48)
    story_panel(d, 356, 718, 668, 922, storms_panel, "UNITED STATES",
                "Thanksgiving storms batter U.S.",
                "100th Macy\u2019s parade postponed; floods, outages.", head_size=25, sub_size=19, art_h=48)
    story_panel(d, 688, 718, 1000, 922, gaza_panel, "GAZA",
                "Deadly strikes hit Gaza again",
                "More Palestinians killed across the Strip, medics say.", head_size=25, sub_size=19, art_h=48)
    # ticker
    d.rectangle([24, 934, 1000, 982], fill=NAVY)
    ticker = "EBOLA PASSES 12,000 IN CONGO  \u2022  KARACHI TOLL: 7  \u2022  STOCKS REBOUND"
    d.text((512, 946), ticker, font=SANS_B(19), fill=(255, 255, 255), anchor="ma")
    # footer
    d.text((512, 990), "The world on Friday, 27 November 2026 \u2014 the day\u2019s events, as reported that day.",
           font=SANS(17), fill=GRAY, anchor="ma")
    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
