#!/usr/bin/env python3
"""Sum 27 Round 1 fix - news-image entry, built fresh from DESIGN-FIX.md prose.

1024x1024 broadsheet: masthead, stat strip, region strip, UTC timeline,
3 hero cards, 10 mini cards, world map with region-coloured pins + legend,
30-item ALSO list (two columns, region chips, filled to the block bottom),
DATE CHECK footer box.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# ---------- fonts ----------
SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS_O = "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


# ---------- palette ----------
WHITE = (255, 255, 255)
INK = (16, 16, 16)
NAVY = (24, 42, 74)
RED = (178, 24, 24)
GREY = (90, 90, 90)
LGREY = (230, 230, 230)
CREAM = (252, 248, 240)
SEA = (214, 228, 240)
LAND = (196, 208, 182)
LAND_LINE = (150, 165, 140)

REGIONS = [
    ("EUROPE", (178, 24, 24), 8, "EUROPE"),
    ("MIDDLE EAST", (204, 102, 0), 6, "MIDEAST"),
    ("SOUTH ASIA", (0, 128, 128), 8, "S ASIA"),
    ("EAST & SE ASIA", (30, 80, 180), 6, "E ASIA"),
    ("NORTH AMERICA", (34, 139, 34), 6, "N AMER"),
    ("OCEANIA", (110, 60, 160), 3, "OCEANIA"),
    ("AFRICA", (146, 94, 20), 3, "AFRICA"),
    ("SOUTH AMERICA", (100, 100, 100), 1, "S AMER"),
    ("GLOBAL & SPACE", (24, 42, 74), 2, "GLOBAL"),
]
RCOL = {name: col for name, col, _, _ in REGIONS}
RSHORT = {name: short for name, _, _, short in REGIONS}

TAGCOL = {"CONFIRMED": (34, 139, 34), "REPORTED": (204, 102, 0),
          "OFFICIAL": NAVY}

# ---------- canvas + helpers ----------
img = Image.new("RGB", (W, H), WHITE)
d = ImageDraw.Draw(img, "RGBA")


def tw(text, font):
    return d.textlength(text, font=font)


def wrap(text, font, maxw):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if tw(t, font) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_lines(text, fonts, maxw, maxlines):
    for f in fonts:
        lines = wrap(text, f, maxw)
        if len(lines) <= maxlines:
            return lines, f
    return wrap(text, fonts[-1], maxw), fonts[-1]


def center_text(x, y, w, text, font, fill):
    d.text((x + w / 2, y), text, font=font, fill=fill, anchor="ma")


def tag_pill(right_x, y, text, h=14):
    f = F(SANS_B, 8)
    w = int(tw(text, f)) + 10
    d.rounded_rectangle([right_x - w, y, right_x, y + h], radius=3,
                        fill=TAGCOL[text])
    d.text((right_x - w / 2, y + h / 2), text, font=f, fill=WHITE,
           anchor="mm")
    return right_x - w


X0, X1 = 20, 1004
CW = X1 - X0  # 984

# =====================================================================
# TOP: red rule + kicker
# =====================================================================
d.rectangle([X0, 12, X1, 14], fill=RED)
d.text((X0, 19), "THE WORLD IN ONE DAY", font=F(SANS_B, 11), fill=INK)
rk = "43 STORIES \u00b7 9 REGIONS \u00b7 EVERY ONE FIRST REPORTED FRI 27 NOV 2026"
d.text((X1, 19), rk, font=F(SANS_B, 10), fill=GREY, anchor="ra")

# =====================================================================
# MASTHEAD
# =====================================================================
mf = F(SERIF_B, 44)
d.text((X0, 34), "Friday", font=mf, fill=RED)
d.text((X0 + tw("Friday", mf), 34), " 27 November 2026", font=mf, fill=INK)

deck = ("Refinery ablaze in Bangkok \u00b7 Iranian drones kill two Italians "
        "in Kuwait \u00b7 EU summit wraps up in Brussels")
d.text((X0, 88), deck, font=F(SERIF_I, 15), fill=RED)

# =====================================================================
# STAT STRIP — six boxes
# =====================================================================
STATS = [
    ("3", "DEAD \u2014 Karachi tower collapse"),
    ("2", "KILLED \u2014 Italians in Kuwait drone strike"),
    ("500,000+", "HOMES DARK IN US STORM"),
    ("67 / 131", "NZ COALITION\u2019S SLIM MAJORITY"),
    ("LOWEST SINCE 1997", "UK NET MIGRATION"),
    ("6,000", "NEW IIT SEATS IN AI & ROBOTICS"),
]
sy, sh = 112, 48
bw = CW / 6
for i, (num, cap) in enumerate(STATS):
    bx = X0 + i * bw
    d.rectangle([bx + 1, sy, bx + bw - 1, sy + sh], fill=CREAM,
                outline=LGREY)
    nf = F(SANS_B, 17) if len(num) <= 9 else F(SANS_B, 13)
    center_text(bx + 1, sy + 5, bw - 2, num, nf, NAVY)
    cf = F(SANS_B, 7)
    clines = wrap(cap, cf, bw - 12)
    cy = sy + sh - 6 - len(clines) * 9
    for ln in clines:
        center_text(bx + 1, cy, bw - 2, ln, cf, GREY)
        cy += 9

# =====================================================================
# REGION STRIP — segmented bar, counts sum to 43
# =====================================================================
ry, rh = 166, 22
segw = CW / len(REGIONS)
for i, (name, col, cnt, _) in enumerate(REGIONS):
    sx = X0 + i * segw
    d.rectangle([sx, ry, sx + segw - 1, ry + rh], fill=col)
    d.text((sx + segw / 2, ry + rh / 2), "%s %d" % (name, cnt),
           font=F(SANS_B, 9), fill=WHITE, anchor="mm")

# =====================================================================
# UTC TIMELINE
# =====================================================================
ty, th = 194, 20
d.rectangle([X0, ty, X1, ty + th], fill=INK)
tl = ("THE DAY IN UTC    00:30 Karachi collapse  \u00b7  03:00 Bangkok fire"
      "  \u00b7  06:00 Kyiv missiles  \u00b7  09:00 EU summit wraps"
      "  \u00b7  14:00 NZ final result")
d.text((X0 + 8, ty + th / 2), tl, font=F(SANS_B, 10), fill=WHITE,
       anchor="lm")

# =====================================================================
# HERO ILLUSTRATIONS (drawn scenes)
# =====================================================================
def hero_refinery(x, y, w, h):
    for i in range(h):
        t = i / h
        d.line([(x, y + i), (x + w, y + i)],
               fill=(int(20 + 100 * t), int(28 + 32 * t),
                     int(52 - 22 * t)))
    d.rectangle([x, y + h - 16, x + w, y + h], fill=(30, 30, 30))
    for sx, sw, shh in [(x + 18, 34, 52), (x + 56, 30, 44),
                         (x + 250, 36, 56)]:
        d.rounded_rectangle([sx, y + h - 16 - shh, sx + sw, y + h - 16],
                            radius=6, fill=(70, 74, 84),
                            outline=(120, 125, 135))
        d.line([(sx, y + h - 16 - shh + 10), (sx + sw, y + h - 16 - shh + 10)],
               fill=(120, 125, 135))
    for tx in (x + 105, x + 150, x + 205):
        d.rectangle([tx, y + 22, tx + 12, y + h - 16], fill=(88, 92, 102),
                    outline=(130, 135, 145))
        d.line([(tx, y + 34), (tx + 12, y + 46)], fill=(130, 135, 145))
        d.line([(tx + 12, y + 34), (tx, y + 46)], fill=(130, 135, 145))
        d.line([(tx, y + 52), (tx + 12, y + 64)], fill=(130, 135, 145))
        d.line([(tx + 12, y + 52), (tx, y + 64)], fill=(130, 135, 145))
    for sx, sy0 in [(x + 112, y + 8), (x + 158, y + 2), (x + 212, y + 10)]:
        for j in range(3):
            d.ellipse([sx - 8 + j * 3, sy0 + j * 8, sx + 14 - j * 3,
                       sy0 + j * 8 + 16], fill=(60, 60, 62))
    for fx, fh in [(x + 100, 30), (x + 146, 38), (x + 202, 28),
                   (x + 128, 22)]:
        d.polygon([(fx, y + h - 16), (fx + 7, y + h - 16 - fh),
                   (fx + 14, y + h - 16)], fill=(255, 120, 0))
        d.polygon([(fx + 3, y + h - 16), (fx + 7, y + h - 16 - fh + 12),
                   (fx + 11, y + h - 16)], fill=(255, 210, 60))
    d.rectangle([x + 228, y + h - 30, x + 262, y + h - 16],
                fill=(200, 30, 30))
    d.rectangle([x + 252, y + h - 38, x + 266, y + h - 16],
                fill=(200, 30, 30))
    for wx in (x + 234, x + 256):
        d.ellipse([wx, y + h - 18, wx + 8, y + h - 10], fill=(20, 20, 20))
    d.rectangle([x, y + h - 16, x + w, y + h], fill=RED)
    d.text((x + w / 2, y + h - 8), "ALL UNITS SHUT", font=F(SANS_B, 9),
           fill=WHITE, anchor="mm")


def hero_kuwait(x, y, w, h):
    for i in range(h):
        t = i / h
        d.line([(x, y + i), (x + w, y + i)],
               fill=(int(60 + 170 * t), int(40 + 100 * t),
                     int(90 - 30 * t)))
    d.ellipse([x + w - 78, y + 22, x + w - 38, y + 62], fill=(255, 200, 90))
    d.rectangle([x, y + 62, x + w, y + 78], fill=(40, 70, 110))
    d.line([(x, y + 68), (x + w, y + 68)], fill=(120, 160, 200))
    d.polygon([(x, y + 78), (x + w, y + 78), (x + w, y + h),
               (x, y + h)], fill=(198, 168, 120))
    cx, cy = x + 130, y + 30
    d.ellipse([cx - 12, cy - 5, cx + 12, cy + 5], fill=(25, 25, 30))
    for ax, ay in [(-22, -8), (22, -8), (-22, 8), (22, 8)]:
        d.line([(cx, cy), (cx + ax, cy + ay)], fill=(25, 25, 30), width=2)
        d.line([(cx + ax - 9, cy + ay), (cx + ax + 9, cy + ay)],
               fill=(25, 25, 30), width=2)
    for fx in (x + 42, x + 66):
        d.line([(fx, y + 62), (fx, y + 96)], fill=(60, 50, 40), width=2)
        d.rectangle([fx + 1, y + 66, fx + 4, y + 78], fill=(0, 140, 70))
        d.rectangle([fx + 4, y + 66, fx + 7, y + 78], fill=WHITE)
        d.rectangle([fx + 7, y + 66, fx + 10, y + 78], fill=(200, 40, 40))
    bx, by = x + 210, y + 84
    for k in range(8):
        a = k * math.pi / 4
        d.line([(bx, by), (bx + 14 * math.cos(a), by + 14 * math.sin(a))],
               fill=(220, 30, 30), width=2)
    d.ellipse([bx - 7, by - 7, bx + 7, by + 7], fill=(220, 30, 30))
    d.ellipse([bx - 3, by - 3, bx + 3, by + 3], fill=WHITE)


def hero_brussels(x, y, w, h):
    for i in range(h):
        t = i / h
        d.line([(x, y + i), (x + w, y + i)],
               fill=(int(200 + 50 * t), int(215 + 10 * t),
                     int(235 - 35 * t)))
    d.rounded_rectangle([x + 60, y + 26, x + w - 60, y + h - 22], radius=14,
                        fill=(150, 175, 200), outline=(90, 110, 135))
    for gy in range(y + 34, y + h - 26, 10):
        d.line([(x + 66, gy), (x + w - 66, gy)], fill=(110, 135, 165))
    for gx in range(x + 74, x + w - 66, 16):
        d.line([(gx, y + 30), (gx, y + h - 24)], fill=(110, 135, 165))
    ccx, ccy = x + w / 2, y + 52
    for k in range(14):
        a = -math.pi / 2 + k * (2 * math.pi / 14)
        sx = ccx + 96 * math.cos(a)
        sy = ccy + 26 * math.sin(a)
        d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(255, 210, 60))
    d.rectangle([x + 118, y + h - 34, x + 168, y + h - 14], fill=WHITE,
                outline=(120, 120, 120))
    for ly in range(y + h - 30, y + h - 16, 4):
        d.line([(x + 122, ly), (x + 164, ly)], fill=(150, 150, 150))
    for px, suit in [(x + 88, NAVY), (x + 196, (70, 70, 70))]:
        d.ellipse([px, y + h - 44, px + 12, y + h - 32],
                  fill=(230, 200, 170))
        d.polygon([(px - 2, y + h - 32), (px + 14, y + h - 32),
                   (px + 18, y + h - 14), (px - 6, y + h - 14)], fill=suit)
    d.ellipse([x + 140, y + h - 26, x + 148, y + h - 18],
              fill=(230, 200, 170))


HEROES = [
    ("BANGKOK \u00b7 DISASTER", "EAST & SE ASIA",
     "Massive fire engulfs Bangkok oil refinery",
     "Blaze at the Bangchak refinery injures several workers; the company "
     "shuts every unit.", "reports", "CONFIRMED", hero_refinery),
    ("KUWAIT \u00b7 WAR", "MIDDLE EAST",
     "Iranian drones kill two Italians in Kuwait",
     "Officials say two Italian nationals died in an Iranian drone attack "
     "on Kuwait.", "NYT", "REPORTED", hero_kuwait),
    ("BRUSSELS \u00b7 EUROPE", "EUROPE",
     "EU summit wraps up after two days on budget and Ukraine",
     "Leaders close the two-day Brussels summit on the 2028\u201334 budget "
     "and Ukraine funding.", "reports", "OFFICIAL", hero_brussels),
]

hy, hh = 220, 216
hgap = 12
hw = (CW - 2 * hgap) / 3
for i, (kick, region, head, body, src, tag, ill) in enumerate(HEROES):
    hx = X0 + i * (hw + hgap)
    d.rectangle([hx, hy, hx + hw, hy + hh], outline=LGREY)
    ill(int(hx), hy, int(hw), 104)
    d.text((hx + 8, hy + 110), kick, font=F(SANS_B, 10),
           fill=RCOL[region])
    hl, hf = fit_lines(head, [F(SERIF_B, 16), F(SERIF_B, 15),
                              F(SERIF_B, 14)], hw - 16, 2)
    yy = hy + 126
    for ln in hl:
        d.text((hx + 8, yy), ln, font=hf, fill=INK)
        yy += 19
    bl = wrap(body, F(SANS, 9), hw - 16)
    yy = hy + 168
    for ln in bl[:2]:
        d.text((hx + 8, yy), ln, font=F(SANS, 9), fill=(40, 40, 40))
        yy += 12
    d.text((hx + 8, hy + hh - 16), src, font=F(SANS_O, 8), fill=GREY)
    tag_pill(hx + hw - 8, hy + hh - 18, tag)

# =====================================================================
# MINI ILLUSTRATIONS + CARDS (10, two rows of five)
# =====================================================================
def mini_sky(x, y, w, h, top, bot):
    for i in range(h):
        t = i / h
        d.line([(x, y + i), (x + w, y + i)],
               fill=tuple(int(top[c] + (bot[c] - top[c]) * t)
                          for c in range(3)))


def mini_buildings(x, y, w, h, heights, col=(90, 95, 105)):
    bx = x + 4
    bw = (w - 8) / len(heights)
    for hh in heights:
        d.rectangle([bx, y + h - hh, bx + bw - 2, y + h], fill=col)
        bx += bw


def ill_gaza(x, y, w, h):
    mini_sky(x, y, w, h, (210, 190, 160), (240, 220, 190))
    mini_buildings(x, y, w, h, [26, 34, 22, 38, 28])
    for sx, sy0 in [(x + 60, y + 2), (x + 110, y + 6)]:
        for j in range(3):
            d.ellipse([sx - 6 + j * 2, sy0 + j * 7, sx + 10 - j * 2,
                       sy0 + j * 7 + 12], fill=(110, 110, 110))


def ill_kyiv(x, y, w, h):
    mini_sky(x, y, w, h, (70, 90, 130), (180, 190, 210))
    mini_buildings(x, y, w, h, [30, 24, 40, 28, 34])
    d.arc([x + 30, y - 6, x + 150, y + 46], 200, 340, fill=WHITE, width=2)
    d.arc([x + 60, y - 14, x + 170, y + 40], 200, 340, fill=(255, 160, 60),
          width=2)


def ill_riyadh(x, y, w, h):
    mini_sky(x, y, w, h, (240, 200, 140), (250, 230, 190))
    mini_buildings(x, y, w, h, [26, 44, 30, 40, 24], (120, 110, 95))
    d.arc([x + 20, y + 10, x + 120, y + 70], 180, 300, fill=(30, 80, 180),
          width=2)
    d.arc([x + 70, y + 4, x + 170, y + 64], 200, 320, fill=(30, 80, 180),
          width=2)


def ill_london(x, y, w, h):
    mini_sky(x, y, w, h, (170, 180, 190), (210, 210, 205))
    d.rectangle([x + 20, y + 8, x + 34, y + h], fill=(90, 85, 80))
    d.polygon([(x + 18, y + 8), (x + 36, y + 8), (x + 27, y)],
              fill=(70, 65, 60))
    d.ellipse([x + 23, y + 12, x + 31, y + 20], fill=CREAM)
    mini_buildings(x, y, w, h, [18, 22, 16, 20, 18], (110, 105, 95))


def ill_pyongyang(x, y, w, h):
    mini_sky(x, y, w, h, (60, 80, 120), (150, 170, 200))
    d.polygon([(x + 78, y + 2), (x + 104, y + h), (x + 52, y + h)],
              fill=(100, 105, 115))
    mini_buildings(x, y, w, h, [22, 30, 18, 26, 20])
    d.line([(x + 140, y + 14), (x + 140, y + 34)], fill=(60, 60, 60),
           width=2)
    d.rectangle([x + 141, y + 14, x + 154, y + 21], fill=(200, 40, 40))


def ill_pretoria(x, y, w, h):
    mini_sky(x, y, w, h, (190, 205, 225), (235, 235, 230))
    d.rectangle([x + 40, y + 18, x + w - 40, y + h], fill=(200, 190, 170))
    d.polygon([(x + 34, y + 18), (x + w - 34, y + 18), (x + w / 2, y + 4)],
              fill=(170, 150, 125))
    for cx in range(x + 52, x + w - 48, 22):
        d.rectangle([cx, y + 26, cx + 6, y + h], fill=(235, 230, 215))


def ill_wellington(x, y, w, h):
    mini_sky(x, y, w, h, (150, 185, 215), (215, 225, 235))
    d.ellipse([x + 30, y + 22, x + 66, y + h], fill=(140, 140, 135))
    d.rectangle([x + 30, y + 30, x + 66, y + h], fill=(140, 140, 135))
    d.rectangle([x + 78, y + 18, x + 130, y + h], fill=(110, 115, 125))
    d.rectangle([x + 142, y + 28, x + w - 12, y + h], fill=(125, 130, 140))


def ill_newyork(x, y, w, h):
    mini_sky(x, y, w, h, (50, 55, 70), (90, 95, 110))
    mini_buildings(x, y, w, h, [34, 44, 28, 48, 36], (35, 38, 48))
    for wx in range(x + 12, x + w - 8, 14):
        for wy in range(y + 12, y + h - 8, 12):
            if (wx + wy) % 28 < 14:
                d.rectangle([wx, wy, wx + 3, wy + 4], fill=(255, 210, 90))
    for sx, sy0 in [(x + 30, y + 8), (x + 90, y + 14), (x + 150, y + 6)]:
        d.ellipse([sx, sy0, sx + 3, sy0 + 3], fill=WHITE)


def ill_newdelhi(x, y, w, h):
    mini_sky(x, y, w, h, (200, 215, 235), (240, 235, 220))
    d.rectangle([x + 46, y + 24, x + w - 46, y + h], fill=(205, 190, 165))
    d.ellipse([x + w / 2 - 16, y + 6, x + w / 2 + 16, y + 30],
              fill=(180, 160, 130))
    for cx in range(x + 58, x + w - 54, 24):
        d.rectangle([cx, y + 32, cx + 6, y + h], fill=(240, 235, 220))


def ill_mumbai(x, y, w, h):
    mini_sky(x, y, w, h, (250, 190, 130), (250, 220, 180))
    mini_buildings(x, y, w, h, [30, 48, 36, 52, 28], (95, 85, 90))
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(60, 100, 140))

MINIS = [
    ("GAZA \u00b7 WAR", "MIDDLE EAST",
     "Hamas weighs response after Israel kills 10 in Gaza",
     "Israel kills 10; Hamas weighs response.", "REPORTED", ill_gaza),
    ("KYIV \u00b7 WAR", "EUROPE",
     "Russian missiles hit Kyiv, mayor says",
     "Missiles hit Kyiv, the mayor says.", "REPORTED", ill_kyiv),
    ("RIYADH \u00b7 WAR", "MIDDLE EAST",
     "Saudis intercept two Houthi missiles aimed at Riyadh",
     "Two Houthi missiles intercepted.", "CONFIRMED", ill_riyadh),
    ("LONDON \u00b7 MIGRATION", "EUROPE",
     "UK net migration falls to lowest since 1997",
     "Lowest net migration since 1997.", "OFFICIAL", ill_london),
    ("PYONGYANG \u00b7 NUCLEAR", "EAST & SE ASIA",
     "Kim vows more nuclear weapons, snubs Trump overture",
     "Kim vows more nukes, snubs Trump.", "REPORTED", ill_pyongyang),
    ("PRETORIA \u00b7 POLITICS", "AFRICA",
     "Ramaphosa wins court bid to overturn impeachment report",
     "Court bid to overturn report wins.", "CONFIRMED", ill_pretoria),
    ("WELLINGTON \u00b7 ELECTION", "OCEANIA",
     "NZ final result: coalition holds 67 of 131 seats",
     "Coalition holds 67 of 131 seats.", "OFFICIAL", ill_wellington),
    ("NEW YORK \u00b7 STORM", "NORTH AMERICA",
     "Thanksgiving storm leaves 500,000 without power",
     "Storm leaves 500,000 without power.", "REPORTED", ill_newyork),
    ("NEW DELHI \u00b7 COURT", "SOUTH ASIA",
     "Top court: PMLA attachment needs a judicial member",
     "PMLA needs a judicial member.", "OFFICIAL", ill_newdelhi),
    ("MUMBAI \u00b7 BUSINESS", "SOUTH ASIA",
     "Tata Trusts to fight Chandrasekaran reappointment in court",
     "Tata Trusts to fight in court.", "REPORTED", ill_mumbai),
]

mgap = 8
mw = (CW - 4 * mgap) / 5
mh, mrow_gap = 142, 6
for ri in range(2):
    my = 442 + ri * (mh + mrow_gap)
    for ci in range(5):
        kick, region, head, body, tag, ill = MINIS[ri * 5 + ci]
        mx = X0 + ci * (mw + mgap)
        d.rectangle([mx, my, mx + mw, my + mh], outline=LGREY)
        ill(int(mx), my, int(mw), 56)
        d.text((mx + 6, my + 60), kick, font=F(SANS_B, 8),
               fill=RCOL[region])
        hl, hf = fit_lines(head, [F(SERIF_B, 11), F(SERIF_B, 10)],
                           mw - 12, 2)
        yy = my + 73
        for ln in hl:
            d.text((mx + 6, yy), ln, font=hf, fill=INK)
            yy += 13
        bl = wrap(body, F(SANS, 8), mw - 12)
        d.text((mx + 6, my + 101), bl[0] if bl else "",
               font=F(SANS, 8), fill=(40, 40, 40))
        d.text((mx + 6, my + mh - 15), "reports", font=F(SANS_O, 8),
               fill=GREY)
        tag_pill(mx + mw - 6, my + mh - 17, tag, h=13)

# =====================================================================
# BOTTOM BAND: map + legend (left) | ALSO list (right)
# =====================================================================
band_y = 738
d.text((X0, band_y), "WHERE IT HAPPENED \u2014 STORIES 1\u201313",
       font=F(SANS_B, 11), fill=INK)
also_title = ("ALSO ON FRIDAY 27 NOVEMBER \u2014 30 MORE STORIES, NUMBERED "
              "AND COLOUR-MATCHED BY REGION")
d.text((388, band_y), also_title, font=F(SANS_B, 11), fill=INK)

# --- map ---
MAP_X, MAP_Y, MAP_W, MAP_H = X0, 756, 352, 150
d.rectangle([MAP_X, MAP_Y, MAP_X + MAP_W, MAP_Y + MAP_H], fill=SEA,
            outline=(160, 170, 180))
LAND_POLYS = [
    [(14, 22), (66, 10), (96, 22), (88, 44), (62, 56), (36, 52), (16, 38)],
    [(72, 70), (96, 66), (102, 92), (88, 124), (74, 104)],
    [(150, 14), (184, 8), (196, 24), (182, 40), (160, 38), (148, 26)],
    [(156, 54), (190, 48), (210, 60), (196, 100), (176, 116), (160, 94),
     (152, 70)],
    [(196, 12), (330, 8), (346, 28), (322, 52), (300, 58), (272, 62),
     (266, 82), (250, 88), (226, 82), (224, 60), (210, 40), (198, 22)],
    [(260, 58), (282, 56), (280, 82), (260, 80)],
    # Levant land bridge (Gaza / eastern Mediterranean coast)
    [(184, 34), (212, 32), (216, 50), (196, 56), (182, 46)],
    [(284, 76), (300, 72), (296, 86), (282, 84)],
    [(308, 90), (324, 88), (320, 100), (306, 98)],
    [(312, 102), (328, 100), (330, 116), (314, 114)],
]
for poly in LAND_POLYS:
    pts = [(MAP_X + px, MAP_Y + py) for px, py in poly]
    d.polygon(pts, fill=LAND, outline=LAND_LINE)

PINS = [
    (1, 268, 72, "EAST & SE ASIA"),
    (2, 218, 44, "MIDDLE EAST"),
    (3, 168, 32, "EUROPE"),
    (4, 192, 42, "MIDDLE EAST"),
    (5, 190, 18, "EUROPE"),
    (6, 206, 62, "MIDDLE EAST"),
    (7, 150, 18, "EUROPE"),
    (8, 292, 34, "EAST & SE ASIA"),
    (9, 168, 78, "AFRICA"),
    (10, 318, 108, "OCEANIA"),
    (11, 58, 34, "NORTH AMERICA"),
    (12, 250, 50, "SOUTH ASIA"),
    (13, 228, 78, "SOUTH ASIA"),
]
PIN_R = 8
pin_font = F(SANS_B, 9)
for num, px, py, region in PINS:
    cx, cy = MAP_X + px, MAP_Y + py
    d.ellipse([cx - PIN_R, cy - PIN_R, cx + PIN_R, cy + PIN_R],
              fill=RCOL[region], outline=WHITE, width=2)
    d.text((cx, cy), str(num), font=pin_font, fill=WHITE, anchor="mm")

# --- legend: two rows under the map ---
leg_y = 912
leg_font = F(SANS, 7)
items = []
for name, col, cnt, _ in REGIONS:
    lab = "%s %d" % (name, cnt)
    items.append((col, lab, int(tw(lab, leg_font)) + 11))
row1, row2 = [], []
w1 = 0
for it in items:
    if w1 + it[2] <= MAP_W and len(row1) < 5:
        row1.append(it)
        w1 += it[2] + 5
    else:
        row2.append(it)
for ri, row in enumerate((row1, row2)):
    lx = MAP_X
    ly = leg_y + ri * 16
    for col, lab, iw in row:
        d.rectangle([lx, ly + 2, lx + 8, ly + 10], fill=col)
        d.text((lx + 10, ly + 2), lab, font=leg_font, fill=INK)
        lx += iw + 5

# --- ALSO list ---
ALSO = [
    (14, "Karachi", "Building collapse kills 3, injures 14", "Dunya",
     "SOUTH ASIA"),
    (15, "New Delhi", "Court quashes ex-MP release", "SC", "SOUTH ASIA"),
    (16, "New Delhi", "Cabinet clears \u20b911,000 cr plan", "Govt",
     "SOUTH ASIA"),
    (17, "New Delhi", "GST cancellations auto from 1 Dec", "Govt",
     "SOUTH ASIA"),
    (18, "New Delhi", "IITs add 6,000 AI, robotics seats", "IIT",
     "SOUTH ASIA"),
    (19, "Beijing", 'China: border areas "generally stable"', "China",
     "EAST & SE ASIA"),
    (20, "Beijing", "Drones reshape Asia\u2019s militaries", "reports",
     "EAST & SE ASIA"),
    (21, "Washington", "Trump unveils new tariffs", "White House",
     "NORTH AMERICA"),
    (22, "Washington", "Army hails Iowa explosives success", "US Army",
     "NORTH AMERICA"),
    (23, "Washington", "Huang cleared, no security threat", "reports",
     "NORTH AMERICA"),
    (24, "Doha", "India A v Sri Lanka A in semi", "Asia Cup",
     "MIDDLE EAST"),
    (25, "Christchurch", "India begin 2nd Test vs NZ", "NZC", "OCEANIA"),
    (26, "London", "Sinner out of Aus Open 2027, knee", "ATP", "EUROPE"),
    (27, "London", "Barrett to captain All Blacks vs England", "NZR",
     "EUROPE"),
    (28, "Paris", "Depardieu to stand trial over 2018 rape", "court",
     "EUROPE"),
    (29, "Dhaka", "India weakened Pakistan in 1971", "Parliament",
     "SOUTH ASIA"),
    (30, "Islamabad", "Pakistan marks 25 Nov as space day", "Govt",
     "SOUTH ASIA"),
    (31, "Islamabad", "PM orders fast cybercrime reforms", "Govt",
     "SOUTH ASIA"),
    (32, "Muzaffarabad", "Assembly backs JAAC talks", "AJK Assembly",
     "SOUTH ASIA"),
    (33, "Geneva", "Gukesh faces Sindarov in Game 4", "FIDE", "EUROPE"),
    (34, "San Francisco", "Claude artifacts become apps", "Anthropic",
     "NORTH AMERICA"),
    (35, "Pasadena", "Giant planet hinted past Neptune", "astronomers",
     "NORTH AMERICA"),
    (36, "Mumbai", "Flipkart CEO to step down next month", "company",
     "SOUTH ASIA"),
    (37, "Auckland", "Half of deals no cheaper", "Consumer NZ", "OCEANIA"),
    (38, "Wellington", "School English curriculum on hold", "Ministry",
     "OCEANIA"),
    (39, "Auckland", "Driver licence waits hit 80 days", "reports",
     "OCEANIA"),
    (40, "Sydney", "Kibori tied 2nd after PGA opener", "DP World Tour",
     "OCEANIA"),
    (41, "New York", "US markets reopen for short session", "NYSE",
     "NORTH AMERICA"),
    (42, "Brussels", "EU budget summit ends, no deal", "reports", "EUROPE"),
    (43, "New York", "Target, Kohl\u2019s gift giveaways", "TheStreet",
     "NORTH AMERICA"),
]
COL_X = [388, 701]
COL_W = 303
LIST_TOP = 758
BLOCK_BOTTOM = 944

chip_font = F(SANS_B, 7)


def item_text(n, place, head, src):
    return "%d. %s \u2014 %s (%s)" % (n, place, head, src)


def fits(size):
    tf = F(SANS, size)
    for n, place, head, src, region in ALSO:
        cw = int(tw(RSHORT[region], chip_font)) + 8
        avail = COL_W - cw - 4
        if tw(item_text(n, place, head, src), tf) > avail:
            return False
    return True


also_size = 9 if fits(9) else 8
tf = F(SANS, also_size)
ITEM_H = 11
pitch = (BLOCK_BOTTOM - LIST_TOP - ITEM_H) / 14.0
diag = []
for idx, (n, place, head, src, region) in enumerate(ALSO):
    col = idx // 15
    row = idx % 15
    ix = COL_X[col]
    iy = LIST_TOP + row * pitch
    cw = int(tw(RSHORT[region], chip_font)) + 8
    d.rectangle([ix, iy, ix + cw, iy + ITEM_H], fill=RCOL[region])
    d.text((ix + cw / 2, iy + ITEM_H / 2), RSHORT[region], font=chip_font,
           fill=WHITE, anchor="mm")
    d.text((ix + cw + 4, iy + ITEM_H / 2), item_text(n, place, head, src),
           font=tf, fill=INK, anchor="lm")
    diag.append((n, int(tw(item_text(n, place, head, src), tf)),
                 COL_W - cw - 4))
last_bottom = LIST_TOP + 14 * pitch + ITEM_H

# =====================================================================
# DATE CHECK footer box
# =====================================================================
dy, dh = 950, 66
d.rectangle([X0, dy, X1, dy + dh], outline=RED, width=2)
d.text((X0 + 8, dy + 5), "DATE CHECK \u2014 Left out as other days\u2019 news:",
       font=F(SANS_B, 11), fill=RED)
dc = ("Macy\u2019s parade postponed (announced 25 Nov) \u00b7 Cairo tanker "
      "fire, 31 dead (25\u201326 Nov) \u00b7 Israel kills Hamas deputy "
      "minister in Gaza (26 Nov) \u00b7 Congo Ebola passes 12,000 cases "
      "(26 Nov) \u00b7 Chess Game 3 ends in a draw (26 Nov) \u00b7 FedEx jet "
      "overruns Miami runway (26 Nov) \u00b7 Hong Kong mourns Wang Fuk "
      "Court fire dead, one year on (26 Nov)")
dc_lines = wrap(dc, F(SANS, 9), CW - 16)
yy = dy + 22
for ln in dc_lines:
    d.text((X0 + 8, yy), ln, font=F(SANS, 9), fill=INK)
    yy += 12
tiny = ("Every story above happened or was first reported on Friday "
        "27 November 2026 (UTC). HOW SURE: OFFICIAL = government or "
        "institution \u00b7 CONFIRMED = two or more outlets \u00b7 REPORTED "
        "= one outlet. All drawings original, made for this page.")
d.text((X0 + 8, dy + dh - 12), tiny, font=F(SANS, 7), fill=GREY)

img.save(OUT, optimize=True)
size = os.path.getsize(OUT)
print("saved", OUT, img.size, "%d bytes (%.1f KiB)" % (size, size / 1024))
print("ALSO font size:", also_size, "pt; pitch: %.2f; last item bottom: %.1f"
      " (block bottom %d, gap %.1f)" % (pitch, last_bottom, BLOCK_BOTTOM,
                                        BLOCK_BOTTOM - last_bottom))
print("DATE CHECK lines:", len(dc_lines))
for n, w, avail in diag:
    flag = "  <-- TOO WIDE" if w > avail else ""
    print("  item %d: text %dpx avail %dpx%s" % (n, w, avail, flag))
