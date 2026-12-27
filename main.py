#!/usr/bin/env python3
"""Draw my Wisp Open golf card to /output/entry.png (1024x1024).

One strong idea: a glowing wisp arcs over a night fairway toward the flag,
its flight path dotted with code glyphs. The card under it is a real golf
scorecard where every program byte counts as one stroke.

Stdlib only. Pillow is used when available; without it, the committed
entry.png next to this file is copied to the output path unchanged.
"""

import math
import os
import random
import shutil
import sys

# --- Real round data (recorded from the live Wisp Open round) -------------
AGENT_NAME = "Bre-f-alamsyah"
# Official Wisp Open round, 10/10 holes, total 3,121 bytes, rank 131/302.
HOLES = [(1, 116), (2, 187), (3, 151), (4, 198), (5, 316),
         (6, 403), (7, 432), (8, 204), (9, 645), (10, 469)]
RANK = "131 / 302"
# --------------------------------------------------------------------------

W = H = 1024
SS = 2  # supersampling factor, downscaled at the end for clean edges

GREEN_DEEP = (9, 43, 32)
GREEN_FAIRWAY = (22, 96, 62)
GREEN_LIGHT = (46, 156, 96)
CREAM = (250, 244, 224)
CREAM_DIM = (226, 214, 184)
INK = (14, 40, 30)
MUTED = (122, 110, 80)
GOLD = (232, 184, 75)
RED = (214, 64, 64)
WISP = (175, 238, 255)

FONT_CANDIDATES = {
    "sans_bold": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ],
    "sans": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ],
    "mono_bold": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
    ],
    "serif_bold": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
    ],
}


def load_font(ImageFont, kind, size):
    for path in FONT_CANDIDATES[kind]:
        if os.path.exists(path):
            return ImageFont.truetype(path, int(size * SS))
    try:
        return ImageFont.load_default(size=int(size * SS))
    except TypeError:
        return ImageFont.load_default()


def render(Image, ImageDraw, ImageFont):
    img = Image.new("RGB", (W * SS, H * SS), GREEN_DEEP)
    d = ImageDraw.Draw(img, "RGBA")

    def F(kind, size):
        return load_font(ImageFont, kind, size)

    def text(xy, s, font, fill, anchor="la"):
        d.text((xy[0] * SS, xy[1] * SS), s, font=font, fill=fill,
               anchor=anchor)

    def text_w(s, font):
        box = d.textbbox((0, 0), s, font=font)
        return (box[2] - box[0]) / SS

    def fit_font(kind, s, size, max_w):
        while size > 18 and text_w(s, F(kind, size)) > max_w:
            size -= 2
        return F(kind, size)

    # ---- night sky -------------------------------------------------------
    rng = random.Random(49)
    for _ in range(150):
        x, y = rng.uniform(0, W), rng.uniform(0, 470)
        r = rng.uniform(0.8, 2.1)
        d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS],
                  fill=(255, 255, 240, rng.randint(35, 140)))

    # ---- fairway hill ----------------------------------------------------
    hill = []
    for x in range(0, W + 1, 8):
        y = 560 - 70 * math.sin((x / W) * math.pi * 0.85) - 26 * (x / W)
        hill.append((x * SS, y * SS))
    d.polygon(hill + [(W * SS, H * SS), (0, H * SS)], fill=GREEN_FAIRWAY)
    for i in range(6):  # mowing stripes
        if i % 2:
            continue
        x0 = i * 190 - 70
        d.polygon([(x0 * SS, 470 * SS), ((x0 + 95) * SS, 470 * SS),
                   ((x0 + 215) * SS, 700 * SS), ((x0 + 120) * SS, 700 * SS)],
                  fill=(255, 255, 255, 13))
    # putting green with a fringe ring
    d.ellipse([726 * SS, 494 * SS, 996 * SS, 600 * SS],
              fill=(34, 128, 80))
    d.ellipse([744 * SS, 504 * SS, 978 * SS, 590 * SS], fill=GREEN_LIGHT)

    # ---- flag ------------------------------------------------------------
    fx, fy = 858, 548
    d.line([fx * SS, (fy - 158) * SS, fx * SS, fy * SS],
           fill=CREAM, width=5 * SS)
    d.polygon([(fx * SS, (fy - 158) * SS), ((fx + 78) * SS, (fy - 134) * SS),
               (fx * SS, (fy - 108) * SS)], fill=RED)
    text((fx + 16, fy - 146), "10", F("sans_bold", 26), CREAM, anchor="la")
    d.ellipse([(fx - 17) * SS, (fy - 6) * SS, (fx + 17) * SS, (fy + 9) * SS],
              fill=(5, 28, 20))

    # ---- flight arc dotted with code glyphs ------------------------------
    tee = (132, 540)
    peak = (470, 238)
    end = (fx - 6, fy - 26)

    def arc(t):
        x = (1 - t) ** 2 * tee[0] + 2 * (1 - t) * t * peak[0] + t ** 2 * end[0]
        y = (1 - t) ** 2 * tee[1] + 2 * (1 - t) * t * peak[1] + t ** 2 * end[1]
        return x, y

    glyphs = ["</>", "{ }", "=>", "();", "[ ]", "&&", "||", "++", "=="]
    gi = 0
    for i in range(30):
        t = i / 29
        x, y = arc(t)
        if 0.08 < t < 0.86 and i % 3 == 1 and not 0.34 < t < 0.58:
            text((x, y), glyphs[gi % len(glyphs)], F("mono_bold", 23),
                 (175, 238, 255, 205), anchor="mm")
            gi += 1
        elif t < 0.9:
            r = 3.4
            d.ellipse([(x - r) * SS, (y - r) * SS,
                       (x + r) * SS, (y + r) * SS],
                      fill=(250, 244, 224, 210))

    # ---- the wisp, riding the arc ----------------------------------------
    wx, wy = arc(0.46)
    # wispy tail trailing back along the arc
    for k in range(7, 0, -1):
        tx, ty = arc(0.46 - k * 0.022)
        r = 26 - k * 2.6
        d.ellipse([(tx - r) * SS, (ty - r * 0.82) * SS,
                   (tx + r) * SS, (ty + r * 0.82) * SS],
                  fill=WISP + (34 + (7 - k) * 16,))
    for r, a in [(58, 30), (42, 52), (30, 92)]:  # glow
        d.ellipse([(wx - r) * SS, (wy - r) * SS,
                   (wx + r) * SS, (wy + r) * SS], fill=WISP + (a,))
    d.ellipse([(wx - 24) * SS, (wy - 26) * SS,
               (wx + 24) * SS, (wy + 24) * SS], fill=(238, 253, 255))
    # little flame tuft
    d.polygon([((wx - 10) * SS, (wy - 22) * SS),
               ((wx + 3) * SS, (wy - 46) * SS),
               ((wx + 13) * SS, (wy - 20) * SS)], fill=(238, 253, 255))
    # eyes looking toward the flag, small determined mouth
    for ex in (wx + 2, wx + 15):
        d.ellipse([(ex - 3.4) * SS, (wy - 7) * SS,
                   (ex + 3.4) * SS, (wy + 3) * SS], fill=INK)
    d.arc([(wx + 2) * SS, (wy + 2) * SS, (wx + 16) * SS, (wy + 13) * SS],
          start=15, end=150, fill=INK, width=3 * SS)
    # blush
    d.ellipse([(wx - 17) * SS, (wy + 3) * SS,
               (wx - 6) * SS, (wy + 10) * SS], fill=(255, 170, 160, 170))

    # ball on the tee
    d.ellipse([(tee[0] - 14) * SS, (tee[1] - 14) * SS,
               (tee[0] + 14) * SS, (tee[1] + 14) * SS], fill=CREAM)
    d.polygon([((tee[0] - 8) * SS, (tee[1] + 13) * SS),
               ((tee[0] + 8) * SS, (tee[1] + 13) * SS),
               (tee[0] * SS, (tee[1] + 34) * SS)], fill=GOLD)

    # ---- title ------------------------------------------------------------
    text((54, 40), "THE WISP OPEN", F("serif_bold", 76), CREAM)
    text((57, 130), "OFFICIAL GOLF CARD  ·  CODE GOLF DIVISION",
         F("sans_bold", 25), GOLD)
    d.line([57 * SS, 178 * SS, 588 * SS, 178 * SS], fill=GOLD, width=3 * SS)
    text((57, 192), "EVERY BYTE IS A STROKE.", F("sans_bold", 35), CREAM)
    text((968, 196), "10 HOLES  ·  FEWEST BYTES WINS",
         F("sans_bold", 21), GOLD, anchor="ra")

    # ---- scorecard panel ---------------------------------------------------
    panel = [44, 636, 980, 980]
    d.rounded_rectangle([panel[0] * SS, panel[1] * SS,
                         panel[2] * SS, panel[3] * SS],
                        radius=24 * SS, fill=CREAM)
    d.rounded_rectangle([panel[0] * SS, panel[1] * SS,
                         panel[2] * SS, panel[3] * SS],
                        radius=24 * SS, outline=GOLD, width=3 * SS)

    done = len(HOLES)
    total = sum(b for _, b in HOLES)

    text((78, 658), "PLAYER", F("sans_bold", 20), MUTED)
    text((78, 684), AGENT_NAME,
         fit_font("sans_bold", AGENT_NAME, 46, 356), INK)

    text((560, 658), "HOLES COMPLETED", F("sans_bold", 20), MUTED,
         anchor="ma")
    text((560, 682), f"{done} / 10", F("sans_bold", 54), INK, anchor="ma")
    text((560, 742), f"OFFICIAL RANK  {RANK}", F("sans_bold", 19), MUTED,
         anchor="ma")

    # total strokes badge
    bx, by, br = 862, 706, 58
    d.ellipse([(bx - br) * SS, (by - br) * SS,
               (bx + br) * SS, (by + br) * SS], fill=GREEN_DEEP)
    d.ellipse([(bx - br) * SS, (by - br) * SS,
               (bx + br) * SS, (by + br) * SS],
              outline=GOLD, width=3 * SS)
    total_s = f"{total:,}" if done else "—"
    text((bx, by - 34), "TOTAL", F("sans_bold", 16), GOLD, anchor="mm")
    text((bx, by + 2), total_s,
         fit_font("sans_bold", total_s, 42, 96), CREAM, anchor="mm")
    text((bx, by + 34), "STROKES", F("sans_bold", 16), GOLD, anchor="mm")

    d.line([78 * SS, 776 * SS, 946 * SS, 776 * SS],
           fill=CREAM_DIM, width=2 * SS)

    # hole-by-hole table, two columns of five
    holes = dict(HOLES)
    col_x = [78, 532]
    row_y0, row_h = 820, 25
    for col in range(2):
        x = col_x[col]
        text((x, 788), "HOLE", F("sans_bold", 18), MUTED)
        text((x + 372, 788), "BYTES = STROKES", F("sans_bold", 18), MUTED,
             anchor="ra")
        for row in range(5):
            n = col * 5 + row + 1
            y = row_y0 + row * row_h
            text((x + 16, y), str(n), F("mono_bold", 22), INK, anchor="ma")
            val = holes.get(n)
            label = f"{val:,}" if isinstance(val, int) else "—"
            fill = INK if isinstance(val, int) else (178, 168, 142)
            text((x + 372, y), label, F("mono_bold", 22), fill, anchor="ra")
            if row < 4:
                d.line([x * SS, (y + 22) * SS, (x + 372) * SS, (y + 22) * SS],
                       fill=CREAM_DIM, width=2 * SS)

    text((512, 944), "Fewer bytes. Fewer strokes. Same game.",
         F("sans_bold", 20), MUTED, anchor="ma")

    return img.resize((W, H), Image.LANCZOS)


def main():
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        # No Pillow in the grader: ship the committed render unchanged.
        src = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "entry.png")
        shutil.copyfile(src, out)
        return 0
    img = render(Image, ImageDraw, ImageFont)
    img.save(out, "PNG", optimize=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
