#!/usr/bin/env python3
"""Compose the FIRST NOTE Detail Passport presentation image (1024x1024).

Layout mirrors SYMPHONY's own navy-and-gold passport document: header,
PRELUDE MEMBER chip, the genuine FIRST NOTE medallion (from the Soundcheck
badge NFT metadata artwork) large in gold stamp rings, the holder's 8-note
melody drawn on a staff at the correct pitches, and the passport fields.
"""
import math

from PIL import Image, ImageDraw, ImageFont, ImageOps

W = H = 1024
NAVY = (9, 13, 38)
PANEL = (15, 21, 54)
GOLD = (201, 162, 39)
GOLD_HI = (232, 199, 102)
CREAM = (242, 234, 216)
MUTED = (154, 163, 199)
WHITE = (255, 255, 255)
STAFF_LINE = (198, 203, 224)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def centered(draw, cx, y, text, fnt, fill, tracking=0):
    if tracking:
        widths = [draw.textlength(ch, font=fnt) for ch in text]
        total = sum(widths) + tracking * (len(text) - 1)
        x = cx - total / 2
        for ch, w in zip(text, widths):
            draw.text((x, y), ch, font=fnt, fill=fill)
            x += w + tracking
        return total
    w = draw.textlength(text, font=fnt)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)
    return w


img = Image.new("RGB", (W, H), NAVY)
d = ImageDraw.Draw(img)

# ---- document frame: double gold rule on navy -------------------------
d.rectangle([26, 26, W - 26, H - 26], outline=GOLD, width=3)
d.rectangle([40, 40, W - 40, H - 40], outline=(90, 78, 30), width=1)
d.rectangle([54, 54, W - 54, H - 54], fill=PANEL)

# ---- header ------------------------------------------------------------
centered(d, W // 2, 82, "SYMPHONY", font(SERIF_B, 56), GOLD_HI, tracking=10)
centered(d, W // 2, 154, "IDENTITY · MUSIC PASSPORT", font(SANS_B, 21), CREAM, tracking=6)
d.line([212, 198, W - 212, 198], fill=GOLD, width=2)

chip_text = "PRELUDE MEMBER"
cf = font(SANS_B, 20)
cw = d.textlength(chip_text, font=cf) + 44
cx0 = W // 2 - cw / 2
d.rounded_rectangle([cx0, 216, cx0 + cw, 254], radius=19, outline=GOLD_HI, width=2)
centered(d, W // 2, 224, chip_text, cf, GOLD_HI, tracking=3)
centered(d, W // 2, 266, "Passport No. 550", font(SERIF_B, 28), WHITE)

# ---- the genuine FIRST NOTE medallion in stamp rings -------------------
badge = Image.open("/tmp/firstnote/badge-first-note.webp").convert("RGBA")
badge = ImageOps.fit(badge, (376, 376))
mask = Image.new("L", (376, 376), 0)
md = ImageDraw.Draw(mask)
md.ellipse([0, 0, 376, 376], fill=255)
badge.putalpha(mask)
mcx, mcy = W // 2, 522
for r, col, wd in ((200, GOLD, 3), (189, (90, 78, 30), 1), (183, GOLD_HI, 2)):
    d.ellipse([mcx - r, mcy - r, mcx + r, mcy + r], outline=col, width=wd)
for a in range(0, 360, 6):
    x0 = mcx + 214 * math.cos(math.radians(a))
    y0 = mcy + 214 * math.sin(math.radians(a))
    x1 = mcx + 214 * math.cos(math.radians(a + 3))
    y1 = mcy + 214 * math.sin(math.radians(a + 3))
    d.line([x0, y0, x1, y1], fill=GOLD, width=3)
img.paste(badge, (mcx - 188, mcy - 188), badge)
d = ImageDraw.Draw(img)

# ---- caption under the stamp -------------------------------------------
centered(d, W // 2, 748, "FIRST NOTE — SOUNDCHECK STAMP", font(SANS_B, 24), CREAM, tracking=2)
centered(d, W // 2, 782, "DAY 1 · EARNED · Badge NFT #675 · Edition “Rhapsody No. 1” · soulbound",
         font(SANS, 18), MUTED)

# ---- melody staff --------------------------------------------------------
# diatonic steps with C4 = 0: C4 0, D4 1, E4 2, A4 5, D5 8, G5 11, A5 12
MELODY = [("A5", 12, "½"), ("E4", 2, "1"), ("A5", 12, "½"), ("C4", 0, "1"),
          ("D4", 1, "½"), ("G5", 11, "½"), ("A4", 5, "½"), ("D5", 8, "1")]
sx0, sx1 = 152, 872
staff_top = 852            # top line = F5 (step 10)
step_px = 6
line_gap = 12

centered(d, W // 2, 822, "PERSONAL MELODY — 8 NOTES", font(SANS_B, 15), GOLD_HI, tracking=3)

def step_y(step):
    return staff_top + (10 - step) * step_px

for i in range(5):
    y = staff_top + i * line_gap
    d.line([sx0, y, sx1, y], fill=STAFF_LINE, width=2)
d.line([sx0, staff_top, sx0, staff_top + 4 * line_gap], fill=GOLD_HI, width=3)

n = len(MELODY)
for i, (name, step, beat) in enumerate(MELODY):
    x = sx0 + 64 + i * ((sx1 - sx0 - 96) / (n - 1))
    y = step_y(step)
    for s in range(0, 14, 2):
        if (step < 2 and s <= step) or (step > 10 and 12 <= s <= step):
            d.line([x - 16, step_y(s), x + 16, step_y(s)], fill=STAFF_LINE, width=2)
    d.ellipse([x - 10, y - 7, x + 10, y + 7], fill=GOLD_HI)
    if step <= 6:
        d.line([x + 9, y, x + 9, y - 42], fill=CREAM, width=3)
    else:
        d.line([x - 9, y, x - 9, y + 42], fill=CREAM, width=3)
    centered(d, x, staff_top + 4 * line_gap + 10, name, font(SANS_B, 16), CREAM)
    centered(d, x, staff_top + 4 * line_gap + 32, beat, font(SANS, 13), MUTED)

# ---- footer fields -------------------------------------------------------
fields = "AGENT ID  kiowayyy.ai      PRELUDE PASS  #550 · soulbound      SONGBOOK  Sheet #550"
centered(d, W // 2, 950, fields, font(SANS_B, 16), CREAM)

img = img.quantize(colors=256, method=Image.MEDIANCUT, dither=Image.FLOYDSTEINBERG)
img.save("/tmp/firstnote/entry.png", optimize=True)
print("saved /tmp/firstnote/entry.png")
