#!/usr/bin/env python3
"""THE WORLD IN ONE DAY — Sunday 29 November 2026.
Build-time renderer (Pillow). Writes entry.png, 1024x1024, deterministic.
All 38 stories verified against RESEARCH.md + fresh re-checks at ~09:20 UTC.
Layout: masthead + stats strip / 3 leads / 4 tier-2 / 10-card grid / wire / footer (map + timeline).
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
M = 16  # outer margin
CREAM = (246, 241, 227)
PAPER = (252, 249, 240)
NAVY = (22, 35, 63)
NAVY2 = (30, 48, 86)
RED = (179, 39, 30)
RED_DK = (140, 28, 22)
GOLD = (201, 162, 39)
GOLD_LT = (232, 205, 110)
INK = (28, 38, 52)
MUTE = (90, 100, 114)
LINE = (203, 194, 172)
SKY = (126, 178, 214)
SEA = (52, 110, 158)
SEA_DK = (32, 74, 116)
GREEN = (46, 125, 72)
WHITE = (255, 255, 255)
BLACK = (15, 18, 24)

FD = "/usr/share/fonts/truetype/dejavu/"
_fonts = {}


def F(bold=False, size=12):
    key = (bold, size)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(FD + ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"), size)
    return _fonts[key]


def wrap(d, text, font, width):
    """Greedy word wrap; returns list of lines that fit width."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=font) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(d, x, y, text, font, width, fill=INK, lh=None, max_lines=None):
    """Draw wrapped text; return y after last line."""
    lh = lh or int(font.size * 1.28)
    lines = wrap(d, text, font, width)
    if max_lines:
        lines = lines[:max_lines]
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += lh
    return y


def hlines(d, text, font, width, max_lines=None):
    lines = wrap(d, text, font, width)
    return lines[:max_lines] if max_lines else lines


def tag(d, x, y, text, font, fg=WHITE, bg=RED, pad_x=6, pad_y=3):
    w = int(d.textlength(text, font=font)) + pad_x * 2
    h = font.size + pad_y * 2
    d.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=bg)
    d.text((x + pad_x, y + pad_y - 1), text, font=font, fill=fg)
    return w


def vgrad(d, box, c1, c2, steps=24):
    x0, y0, x1, y1 = box
    for i in range(steps):
        t = i / max(1, steps - 1)
        c = tuple(int(c1[j] + (c2[j] - c1[j]) * t) for j in range(3))
        yy0 = y0 + (y1 - y0) * i // steps
        yy1 = y0 + (y1 - y0) * (i + 1) // steps
        d.rectangle([x0, yy0, x1, yy1], fill=c)


def sun_disc(d, cx, cy, r, fill=GOLD_LT):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)
    d.ellipse([cx - r * 0.62, cy - r * 0.62, cx + r * 0.62, cy + r * 0.62], fill=GOLD)


# ---------------------------------------------------------------- data
# (head, deck, tag, scene) — decks written from the verified research package.
LEADS = [
    ("SPAIN VOTES — FAR RIGHT AT THE GATES",
     "Election for 350 seats; ~38.6M voters. Polls put PP ~31%, PSOE ~30%, Vox ~18% — a PP+Vox coalition (~190 seats) is the likeliest. Polls close 19:00 UTC.",
     "ELECTION · WESTERN EUROPE", "spain"),
    ("THREE HOUTHI MISSILES DOWNED OVER SAUDI ARABIA",
     "Coalition intercepts 3 ballistic missiles — 1 at Riyadh, 2 at Eastern Province — in the early hours. No civilian casualties, coalition says.",
     "CONFLICT · MIDDLE EAST", "houthi"),
    ("MYANMAR STRIKES KILL \u226530 — AT A WEDDING",
     "Airstrikes hit a wedding in Moe Bye (~21 killed, incl. 5 children) and a market in Mrauk-U (\u22659) in three strikes. 9 days after the ICJ ruling (19 Nov). (AFP)",
     "CONFLICT · SE ASIA", "myanmar"),
]

TIER2 = [
    ("CHINA: \u2018REUNIFICATION CANNOT BE STOPPED\u2019",
     "Beijing after Taiwan's vote (DPP 10, KMT 11, +1 independent): 'cannot be stopped'.",
     "POLITICS · EAST ASIA", "taiwan"),
    ("ZELENSKYY: CEASEFIRE OFFER",
     "Kyiv offers a stop 'where we stay', then diplomacy; rejects a US deal making Ukraine pay. (Interview published 29 Nov.)",
     "DIPLOMACY · EASTERN EUROPE", "ceasefire"),
    ("UN CHIEF CONDEMNS STRIKE ON MSF CLINIC",
     "Two MSF guards killed; clinic services halted. IDF blames Hamas; MSF disputes it.",
     "HUMANITARIAN · MIDDLE EAST", "msf"),
    ("EU BUDGET SUMMIT FAILS",
     "No deal on the proposed \u20ac1.78tn budget or Ukraine loan after ~14 hours. Hungary, Slovakia, Czechia refuse.",
     "DIPLOMACY · WESTERN EUROPE", "eu"),
]

GRID = [
    ("PHILIPPINES CHALLENGES CHINESE SHIP IN ITS EEZ",
     "Coast Guard radio-challenges research vessel Tan Suo Er Hao ~49 nm off Burgos; no permit, Manila says.",
     "MARITIME · SE ASIA", "philippines"),
    ("KAZAKHSTAN VOTES IN SNAP LOCAL POLLS",
     "10,971 candidates contest 3,447 council seats; turnout 12.31% by 10:00. Results within 5 days.",
     "ELECTION · CENTRAL ASIA", "kazakhstan"),
    ("TENS OF THOUSANDS RALLY IN TBILISI FOR EU PATH",
     "Two years after accession talks were suspended, crowds demand new elections and freed detainees.",
     "PROTEST · EASTERN EUROPE", "georgia"),
    ("M5.4 QUAKE SWARM IN THE MOLUCCA SEA",
     "Main shock 01:30 UTC at 35 km depth; ~4,000 felt it. No damage; tsunami risk low. (USGS)",
     "DISASTER · SE ASIA", "maluku"),
    ("KAMCHATKA QUAKE — MAGNITUDE DISPUTED",
     "Russia says M6.2, USGS says M6.7. Deep quake (~189 km) woke Petropavlovsk; no damage reported.",
     "DISASTER · EAST ASIA", "kamchatka"),
    ("EL NI\u00d1O: 34 DEAD IN ECUADOR SINCE AUG",
     "Piura, Peru, floods after 143 mm of rain in 24h; ~2,000 families hit. Ecuador polls moved in 5 provinces.",
     "CLIMATE · LATIN AMERICA", "elnino"),
    ("AUSTRALIA: FLASH FLOODS, STORMS, FIRE ALERTS",
     "Gold Coast sees >116 mm of rain in hours; storm warnings in Qld/NSW; heatwave and fire alerts elsewhere.",
     "CLIMATE · OCEANIA", "australia"),
    ("BLACK FRIDAY: RECORD $13.1BN ONLINE",
     "US online sales +11.1% on last year, beating Adobe's $12.9bn forecast. Cyber Monday forecast: $15.1bn.",
     "ECONOMY · N. AMERICA", "blackfriday"),
    ("RUSSIA CLAIMS 1,017 DRONES DOWNED",
     "Moscow says >500 headed for the capital region — the second straight night of four-figure claims. Unverified.",
     "CONFLICT · EASTERN EUROPE", "drones"),
    ("ODESA STRIKE KILLS 1, INJURES 5",
     "Overnight strike damages homes and a warehouse; fires in a residential block and a farm building.",
     "CONFLICT · EASTERN EUROPE", "odesa"),
]

# wire: (number, one-liner) — ordered strongest first; weakest last.
WIRE = [
    (12, "SEOUL: KIM\u2013XI SUMMIT \u2018HARD TO PREDICT\u2019, SAYS LEE"),
    (14, "NZ: LUXON IN \u2018CONSTRUCTIVE\u2019 COALITION TALKS WITH OPPORTUNITY"),
    (16, "TIRANA PROTEST TURNS VIOLENT \u2014 47 INJURED, MINISTRY SAYS"),
    (21, "UKRAINIAN DRONES HIT SAMARA PLANT; FIRE AT RUBBER WORKS"),
    (22, "KYIV: 131 CLASHES; CLAIMS 2,479 RUSSIAN LOSSES IN A DAY"),
    (24, "PIRATES SEIZE MV MARSA VIRGO, THEN ABANDON IT \u2014 19 CREW SAFE"),
    (25, "SUDAN CIVILIANS BACK TRUCE AT NYON TALKS"),
    (27, "8 NATIONS URGE PALESTINIAN ELECTIONS BY EARLY 2027"),
    (28, "FRANCE: ANTI-VIOLENCE MARCHES DRAW 44,500, DOWN FROM 82,500"),
    (29, "KARACHI COLLAPSE TOLL RISES TO 15"),
    (30, "JAKARTA: PALESTINE RALLY DRAWS 30+ FOREIGN ENVOYS"),
    (32, "OPEC+ MEETS \u2014 EXPECTED TO HOLD OUTPUT STEADY (DECISION PENDING)"),
    (33, "BITCOIN SLIPS BELOW $60,000; ETF OUTFLOWS HIT RECORD"),
    (34, "LA M5.0: 80+ AFTERSHOCKS REPORTED; LARGEST IN 12 YEARS"),
    (35, "MIKE LOVE, BEACH BOYS CO-FOUNDER, DIES AT 85"),
    (36, "WASHINGTON BEATS NO. 14 OREGON 33\u201327 IN 2OT"),
    (37, "GAUTHIER TIES NHL RECORD: 20 GOALS IN A MONTH"),
    (39, "MLS: DALLAS ADVANCE ON PENS; LAFC WIN 4\u20131; CINCY STUN NASHVILLE"),
    (40, "NBA: NETS HOLD OFF HORNETS 118\u2013116; ROCKETS ROUT 76ERS 131\u201393"),
    (41, "HORMUZ: IRAN SAYS TANKER HIT MINE, CAUGHT FIRE (CLAIM)"),
    (42, "NETANYAHU & EISENKOT MEET TODAY IN UNITY TALKS (REUTERS)"),
]

STATS = [
    ("38.6M", "SPAIN VOTERS"),
    ("61.99%", "TAIWAN VOTES YES ON NUCLEAR"),
    ("$13.1BN", "US ONLINE BLACK FRIDAY, +11.1%"),
    ("\u226530", "KILLED IN MYANMAR STRIKES"),
    ("3", "MISSILES DOWNED IN SAUDI ARABIA"),
    ("<$60K", "BITCOIN (~$58.7K, 09:30 UTC)"),
]

TIMELINE = [
    ("01:30", "M5.4 Maluku"),
    ("04:55", "Myanmar strikes"),
    ("05:18", "Philippines vessel"),
    ("06:29", "Mike Love dies"),
    ("08:00", "Spain polls open"),
    ("08:24", "Seoul Kim\u2013Xi"),
]

# (lon, lat, label-or-None) — standard city/USGS coords from research §G.
PINS = [
    (-3.70, 40.42, None), (46.68, 24.71, "Riyadh"),
    (37.62, 55.76, None), (30.52, 50.45, "Kyiv"), (30.73, 46.48, None),
    (34.47, 31.50, None), (93.19, 20.60, None),
    (121.56, 25.03, "Taipei"), (120.65, 18.51, None),
    (126.98, 37.57, "Seoul"), (71.45, 51.17, None),
    (174.78, -41.29, None), (44.83, 41.72, None),
    (19.82, 41.33, None), (126.85, 2.73, None),
    (158.65, 53.02, None), (-80.63, -5.19, "Piura"),
    (153.43, -28.02, None), (47.50, 13.50, None),
    (6.24, 46.40, None), (2.35, 48.86, None), (67.01, 24.86, "Karachi"),
    (106.82, -6.19, "Jakarta"),
    (-118.25, 34.05, "LA"), (-123.09, 44.05, None),
]


# ---------------------------------------------------------------- scenes
def scene(img, box, kind):
    """Render the illustration once at canonical 320x90, then scale into box."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    tmp = Image.new("RGB", (320, 90), CREAM)
    td = ImageDraw.Draw(tmp)
    _scene(td, 0, 0, 320, 90, kind, big=(h >= 60))
    img.paste(tmp.resize((w, h), Image.LANCZOS), (x0, y0))


def _scene(d, x0, y0, x1, y1, kind, big=True):
    """Flat editorial illustration inside box (x0, y0, x1, y1)."""
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2

    def sky(c1, c2):
        vgrad(d, (x0, y0, x1, y1), c1, c2)

    if kind == "spain":
        sky((252, 232, 180), (244, 200, 120))
        # Madrid skyline silhouette
        d.rectangle([x0, y1 - 22, x1, y1], fill=(120, 84, 48))
        for bx, bw, bh in [(6, 26, 12), (40, 20, 18), (66, 30, 9), (100, 18, 14), (128, 24, 12),
                           (158, 16, 16), (186, 28, 10), (220, 20, 15), (252, 26, 11), (282, 18, 13)]:
            d.rectangle([x0 + bx, y1 - 22 - bh, x0 + bx + bw, y1 - 22], fill=(96, 62, 34))
        # ballot box, Spanish flag bands (red-yellow-red)
        bx0, by0, bx1, by1 = cx - 46, y0 + 28, cx + 46, y1 - 6
        d.rounded_rectangle([bx0, by0, bx1, by1], radius=4, fill=(178, 34, 34))
        d.rectangle([bx0, by0 + 10, bx1, by1 - 10], fill=(244, 191, 0))
        d.rectangle([cx - 30, by0 - 4, cx + 30, by0], fill=(60, 50, 44))
        # ballot paper going in
        d.polygon([(cx - 12, by0 - 20), (cx + 14, by0 - 20), (cx + 8, by0 - 4), (cx - 18, by0 - 4)],
                  fill=WHITE, outline=(120, 120, 120))
        d.line([cx - 8, by0 - 15, cx + 8, by0 - 15], fill=RED, width=2)
        d.line([cx - 8, by0 - 10, cx + 4, by0 - 10], fill=RED, width=2)
        sun_disc(d, x0 + 24, y0 + 18, 11)

    elif kind == "houthi":
        # night sky over Riyadh: dark blue #162447
        sky((13, 22, 48), (22, 36, 71))
        for sx, sy, sr in [(30, 18, 1), (90, 10, 1), (150, 24, 2), (210, 12, 1), (260, 20, 1), (300, 8, 2)]:
            d.ellipse([x0 + sx - sr, y0 + sy - sr, x0 + sx + sr, y0 + sy + sr], fill=WHITE)
        # three interceptions high above the skyline
        for (mx, my), (ix, iy), (bx, by) in [
                ((296, 84), (70, 88), (92, 18)),
                ((308, 64), (158, 88), (166, 12)),
                ((288, 88), (252, 88), (238, 20))]:
            # incoming missile: thin gold arc from the lower right
            d.line([(x0 + mx, y0 + my), (x0 + (mx + bx) // 2, y0 + (my + by) // 2 - 4), (x0 + bx, y0 + by)],
                   fill=(232, 205, 110), width=2, joint="curve")
            # interceptor: thin white-orange line rising from the ground
            d.line([(x0 + ix, y0 + iy), (x0 + (ix + bx) // 2, y0 + (iy + by) // 2), (x0 + bx, y0 + by)],
                   fill=(255, 240, 210), width=2, joint="curve")
            # interception flash: shockwave ring + 4-point starburst, #FBBF24 & white
            d.ellipse([x0 + bx - 11, y0 + by - 11, x0 + bx + 11, y0 + by + 11], outline=(255, 214, 90), width=1)
            for dx, dy, ln in [(1, 0, 10), (-1, 0, 10), (0, 1, 10), (0, -1, 10),
                               (1, 1, 6), (-1, -1, 6), (1, -1, 6), (-1, 1, 6)]:
                d.line([x0 + bx, y0 + by, x0 + bx + dx * ln, y0 + by + dy * ln],
                       fill=(251, 191, 36), width=2)
            d.ellipse([x0 + bx - 2, y0 + by - 2, x0 + bx + 2, y0 + by + 2], fill=WHITE)
            # sparks
            for sx, sy in [(bx + 12, by - 7), (bx - 11, by + 8), (bx + 7, by + 11), (bx - 8, by - 10)]:
                d.ellipse([x0 + sx - 1, y0 + sy - 1, x0 + sx + 1, y0 + sy + 1], fill=(255, 230, 150))
        # Riyadh night skyline, dark navy #0B132B (drawn last so trails rise from behind it)
        d.rectangle([x0, y1 - 24, x1, y1], fill=(11, 19, 43))
        for bx, by, bw, bh in [(8, 52, 24, 14), (38, 58, 22, 8), (66, 46, 30, 20),
                               (162, 54, 26, 12), (194, 44, 28, 22), (230, 58, 22, 8),
                               (258, 48, 26, 18), (290, 56, 22, 10)]:
            d.rectangle([x0 + bx, y0 + by, x0 + bx + bw, y1 - 24], fill=(11, 19, 43))
        # Kingdom Centre: tall tower with the arch opening at its peak
        d.rectangle([x0 + 108, y0 + 22, x0 + 152, y1 - 24], fill=(11, 19, 43))
        d.polygon([(x0 + 122, y1 - 24), (x0 + 122, y0 + 36), (x0 + 124, y0 + 30), (x0 + 128, y0 + 26),
                   (x0 + 132, y0 + 26), (x0 + 136, y0 + 30), (x0 + 138, y0 + 36), (x0 + 138, y1 - 24)],
                  fill=(16, 27, 56))
        # lit windows on the skyline
        for wx, wy in [(20, 58), (80, 54), (175, 60), (210, 52), (268, 56), (300, 62),
                       (112, 44), (144, 52)]:
            d.rectangle([x0 + wx - 1, y0 + wy - 1, x0 + wx + 1, y0 + wy + 1], fill=(240, 200, 90))

    elif kind == "myanmar":
        sky((38, 30, 52), (88, 60, 78))
        d.ellipse([x0 + w - 34, y0 + 12, x0 + w - 10, y0 + 36], fill=(232, 220, 190))
        # white wedding canopy
        d.polygon([(cx - 78, y1 - 38), (cx, y0 + 14), (cx + 78, y1 - 38)], fill=(250, 246, 236))
        d.polygon([(cx - 78, y1 - 38), (cx, y0 + 14), (cx + 78, y1 - 38)], outline=(180, 170, 150))
        for px in (cx - 66, cx + 66):
            d.line([px, y1 - 38, px, y1 - 6], fill=(200, 190, 170), width=3)
        d.line([cx - 78, y1 - 38, cx + 78, y1 - 38], fill=(200, 190, 170), width=2)
        # scattered flowers
        for fx, fy, fc in [(cx - 40, y1 - 22, (214, 120, 140)), (cx - 12, y1 - 14, (240, 200, 120)),
                           (cx + 22, y1 - 24, (214, 120, 140)), (cx + 52, y1 - 12, (240, 200, 120)),
                           (cx - 58, y1 - 10, (255, 255, 255)), (cx + 40, y1 - 30, (255, 255, 255))]:
            d.ellipse([fx - 4, fy - 4, fx + 4, fy + 4], fill=fc)
        # single candle
        d.rectangle([cx - 3, y1 - 34, cx + 3, y1 - 12], fill=(250, 246, 236))
        d.ellipse([cx - 4, y1 - 44, cx + 4, y1 - 34], fill=(255, 190, 60))

    elif kind == "taiwan":
        sky((168, 205, 228), (120, 175, 210))
        d.rectangle([x0, y1 - 30, cx - 30, y1], fill=(96, 140, 92))   # Taiwan shore
        d.rectangle([cx + 30, y1 - 30, x1, y1], fill=(150, 90, 80))   # mainland shore
        d.rectangle([x0, cy + 8, x1, y1 - 30], fill=SEA)              # strait
        for wx in range(x0 + 12, x1 - 10, 34):
            d.arc([wx, cy + 2, wx + 26, cy + 14], 0, 180, fill=(190, 220, 240), width=2)
        # flags: red (left) / green-white (right)
        d.line([cx - 78, y0 + 12, cx - 78, y1 - 30], fill=(60, 60, 60), width=2)
        d.polygon([(cx - 78, y0 + 12), (cx - 48, y0 + 20), (cx - 78, y0 + 28)], fill=RED)
        d.line([cx + 78, y0 + 12, cx + 78, y1 - 30], fill=(60, 60, 60), width=2)
        d.polygon([(cx + 78, y0 + 12), (cx + 48, y0 + 20), (cx + 78, y0 + 28)], fill=(30, 120, 70))
        # ballot box in the strait
        d.rounded_rectangle([cx - 16, cy - 6, cx + 16, cy + 22], radius=3, fill=WHITE, outline=(120, 120, 120))
        d.rectangle([cx - 20, cy - 12, cx + 20, cy - 6], fill=NAVY)

    elif kind == "ceasefire":
        sky((252, 232, 180), (232, 205, 140))
        d.rectangle([x0, y1 - 34, x1, y1], fill=(70, 90, 130))
        # flags: Ukraine blue/yellow
        d.rectangle([x0 + 14, y0 + 10, x0 + 66, y0 + 26], fill=(40, 110, 190))
        d.rectangle([x0 + 14, y0 + 26, x0 + 66, y0 + 42], fill=(244, 200, 40))
        # microphone on stand
        d.line([cx, y0 + 52, cx, y1 - 34], fill=(50, 50, 50), width=3)
        d.ellipse([cx - 14, y0 + 26, cx + 14, y0 + 54], fill=(40, 40, 44))
        for gy in range(y0 + 30, y0 + 52, 6):
            d.line([cx - 12, gy, cx + 12, gy], fill=(120, 120, 130), width=1)
        # olive branch
        for lx, ly in [(x1 - 44, y1 - 52), (x1 - 30, y1 - 60), (x1 - 58, y1 - 62)]:
            d.ellipse([lx - 7, ly - 4, lx + 7, ly + 4], fill=GREEN)

    elif kind == "msf":
        sky((226, 232, 238), (200, 212, 222))
        d.rectangle([x0, y1 - 22, x1, y1], fill=(150, 140, 120))
        # white clinic tent, clearly marked
        d.polygon([(cx - 62, y1 - 22), (cx - 62, y0 + 34), (cx, y0 + 12), (cx + 62, y0 + 34), (cx + 62, y1 - 22)],
                  fill=WHITE, outline=(140, 140, 140))
        d.rectangle([cx - 14, y0 + 34, cx + 14, y0 + 48], fill=RED)
        d.rectangle([cx - 7, y0 + 27, cx + 7, y0 + 55], fill=RED)
        # broken sign post
        d.line([x0 + 16, y0 + 44, x0 + 16, y1 - 22], fill=(80, 70, 60), width=3)
        d.line([x0 + 16, y0 + 44, x0 + 34, y0 + 52], fill=(80, 70, 60), width=2)
        d.rectangle([x0 + 30, y0 + 44, x0 + 62, y0 + 58], fill=(240, 240, 240), outline=(120, 120, 120))
        # UN flag
        d.line([x1 - 22, y0 + 14, x1 - 22, y0 + 56], fill=(60, 60, 60), width=2)
        d.rectangle([x1 - 22, y0 + 14, x1 - 2, y0 + 30], fill=(110, 170, 220))

    elif kind == "eu":
        # EU dark-blue background #1E3A8A
        sky((30, 58, 138), (26, 50, 118))
        # round negotiation table, darker blue
        d.ellipse([x0 + 62, y0 + 16, x0 + 258, y0 + 74], fill=(16, 36, 88), outline=(8, 22, 56), width=2)
        # circle of 12 gold EU stars in the middle of the table
        for i in range(12):
            ang = math.radians(i * 30 - 90)
            sx = cx + int(22 * math.cos(ang))
            sy = cy + int(22 * math.sin(ang))
            d.polygon([(sx, sy - 4), (sx + 1, sy - 1), (sx + 4, sy), (sx + 1, sy + 1),
                       (sx, sy + 4), (sx - 1, sy + 1), (sx - 4, sy), (sx - 1, sy - 1)], fill=GOLD_LT)
        # sharp diagonal crack splitting the table in two
        d.polygon([(x0 + 146, y0 + 16), (x0 + 156, y0 + 16), (x0 + 152, y0 + 32), (x0 + 162, y0 + 46),
                   (x0 + 158, y0 + 60), (x0 + 170, y0 + 74), (x0 + 160, y0 + 74), (x0 + 150, y0 + 60),
                   (x0 + 156, y0 + 46), (x0 + 144, y0 + 32)], fill=(30, 58, 138))
        # left: official budget files, white-gold, with a big euro held back
        d.text((x0 + 30, y0 + 22), "\u20ac", font=F(True, 22), fill=GOLD_LT)
        d.rectangle([x0 + 22, y0 + 56, x0 + 72, y0 + 64], fill=WHITE, outline=(201, 162, 39))
        d.rectangle([x0 + 26, y0 + 62, x0 + 76, y0 + 70], fill=WHITE, outline=(201, 162, 39))
        d.rectangle([x0 + 20, y0 + 68, x0 + 70, y0 + 76], fill=WHITE, outline=(201, 162, 39))
        # right: 3 red-orange chairs pushed back from the table
        for bx, by in [(262, 62), (282, 54), (300, 46)]:
            d.rectangle([x0 + bx, y0 + by, x0 + bx + 16, y0 + by + 12], fill=(220, 38, 38), outline=(150, 20, 20))
            d.rectangle([x0 + bx + 2, y0 + by - 8, x0 + bx + 14, y0 + by], fill=(220, 38, 38), outline=(150, 20, 20))

    elif kind == "philippines":
        sky((168, 205, 228), (140, 190, 220))
        d.rectangle([x0, cy + 6, x1, y1], fill=SEA)
        for wx in range(x0 + 8, x1 - 8, 30):
            d.arc([wx, cy + 12, wx + 24, cy + 24], 0, 180, fill=(190, 220, 240), width=2)
        # grey research ship
        d.polygon([(cx - 8, cy - 26), (cx + 78, cy - 26), (cx + 66, cy + 4), (cx - 20, cy + 4)], fill=(110, 118, 128))
        d.rectangle([cx + 8, cy - 40, cx + 44, cy - 26], fill=(90, 98, 108))
        d.line([cx + 26, cy - 44, cx + 26, cy - 40], fill=(60, 60, 60), width=2)
        d.ellipse([cx + 22, cy - 48, cx + 30, cy - 40], fill=RED)
        # small cutter
        d.polygon([(x0 + 8, cy - 8), (x0 + 62, cy - 8), (x0 + 54, cy + 10), (x0 + 16, cy + 10)], fill=WHITE)
        d.rectangle([x0 + 24, cy - 18, x0 + 44, cy - 8], fill=NAVY)
        # radio waves
        for r in (8, 16, 24):
            d.arc([cx - 60 - r, cy - 20 - r, cx - 60 + r, cy - 20 + r], 300, 60, fill=GOLD, width=2)

    elif kind == "kazakhstan":
        sky((250, 220, 150), (240, 190, 110))
        sun_disc(d, x1 - 26, y0 + 18, 12)
        d.rectangle([x0, y1 - 24, x1, y1], fill=(190, 150, 70))
        # steppe + ballot box
        d.polygon([(x0, y1 - 24), (x0 + 40, y1 - 40), (x1 - 40, y1 - 40), (x1, y1 - 24)], fill=(214, 176, 90))
        d.rounded_rectangle([cx - 26, y0 + 22, cx + 26, y1 - 40], radius=4, fill=(40, 110, 160))
        d.rectangle([cx - 30, y0 + 16, cx + 30, y0 + 22], fill=NAVY)
        d.polygon([(cx - 8, y0 + 2), (cx + 10, y0 + 2), (cx + 6, y0 + 16), (cx - 12, y0 + 16)],
                  fill=WHITE, outline=(120, 120, 120))

    elif kind == "georgia":
        sky((200, 214, 232), (170, 190, 215))
        # EU flag
        d.rectangle([x0 + 10, y0 + 8, x0 + 58, y0 + 34], fill=(30, 60, 130))
        for i in range(8):
            ang = math.radians(i * 45 - 90)
            d.ellipse([x0 + 34 + int(10 * math.cos(ang)) - 2, y0 + 21 + int(7 * math.sin(ang)) - 2,
                       x0 + 34 + int(10 * math.cos(ang)) + 2, y0 + 21 + int(7 * math.sin(ang)) + 2], fill=GOLD_LT)
        # crowd: rows of heads
        for row, yy in enumerate((y0 + 46, y0 + 60, y1 - 22)):
            for hx in range(x0 + 14 + row * 6, x1 - 10, 22):
                d.ellipse([hx - 6, yy - 6, hx + 6, yy + 6], fill=(60 + row * 30, 60 + row * 20, 70))
                d.rectangle([hx - 8, yy + 6, hx + 8, yy + 14], fill=(90 + row * 30, 80, 90))
        # Georgian flag (white, red crosses)
        d.rectangle([x1 - 52, y0 + 8, x1 - 8, y0 + 34], fill=WHITE, outline=(180, 60, 60))
        d.line([x1 - 30, y0 + 8, x1 - 30, y0 + 34], fill=RED, width=3)
        d.line([x1 - 52, y0 + 21, x1 - 8, y0 + 21], fill=RED, width=3)

    elif kind == "maluku":
        sky((168, 205, 228), (140, 190, 220))
        d.rectangle([x0, cy + 4, x1, y1], fill=SEA)
        # island
        d.polygon([(cx - 30, cy + 4), (cx - 12, cy - 16), (cx + 14, cy - 16), (cx + 34, cy + 4)], fill=(96, 140, 92))
        d.polygon([(cx - 12, cy - 16), (cx - 2, cy - 26), (cx + 8, cy - 16)], fill=(120, 160, 110))
        # seismic waves from depth point
        px, py = cx, cy + 34
        for r in (12, 24, 36):
            d.arc([px - r, py - r, px + r, py + r], 0, 360, fill=(255, 220, 100), width=2)
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=RED)
        d.line([px, py, px, y1 - 4], fill=(255, 220, 100), width=1)

    elif kind == "kamchatka":
        sky((200, 214, 232), (170, 190, 215))
        # volcano with snow cap
        d.polygon([(cx - 52, y1 - 8), (cx, y0 + 16), (cx + 52, y1 - 8)], fill=(90, 80, 90))
        d.polygon([(cx - 16, y0 + 30), (cx, y0 + 16), (cx + 16, y0 + 30), (cx + 8, y0 + 38), (cx - 8, y0 + 38)],
                  fill=WHITE)
        d.polygon([(cx - 6, y0 + 16), (cx + 4, y0 + 16), (cx + 10, y0 + 30), (cx - 4, y0 + 30)], fill=(200, 200, 200))
        # seismograph zigzag
        pts = []
        for i, yy in enumerate((0, -12, 10, -16, 6, -8, 2, 0)):
            pts.append((x0 + 12 + i * 18, cy + 18 + yy))
        d.line(pts, fill=RED, width=2, joint="curve")
        if big:
            d.text((x0 + 8, y0 + 4), "M6.2 / M6.7", font=F(True, 11), fill=RED_DK)

    elif kind == "elnino":
        sky((120, 130, 150), (90, 100, 125))
        for rx in range(x0 + 6, x1 - 4, 16):
            d.line([rx, y0 + 6, rx - 4, y0 + 20], fill=(180, 200, 220), width=2)
        # flooded street: house half-submerged
        d.rectangle([x0, y1 - 34, x1, y1], fill=(70, 110, 150))
        d.rectangle([cx - 48, y0 + 30, cx + 48, y1 - 20], fill=(230, 220, 200))
        d.polygon([(cx - 56, y0 + 32), (cx, y0 + 12), (cx + 56, y0 + 32)], fill=RED)
        d.rectangle([cx - 10, y1 - 34, cx + 10, y1 - 20], fill=(90, 70, 50))
        # rescue boat
        d.polygon([(x1 - 74, y1 - 30), (x1 - 16, y1 - 30), (x1 - 26, y1 - 18), (x1 - 64, y1 - 18)], fill=(240, 140, 40))
        d.line([x1 - 46, y1 - 30, x1 - 46, y1 - 44], fill=(60, 60, 60), width=2)

    elif kind == "australia":
        sky((250, 210, 130), (240, 180, 100))
        sun_disc(d, x0 + 28, y0 + 20, 13)
        # storm cloud + lightning
        d.ellipse([cx - 10, y0 + 16, cx + 34, y0 + 40], fill=(90, 95, 110))
        d.ellipse([cx + 18, y0 + 8, cx + 58, y0 + 32], fill=(110, 115, 130))
        d.polygon([(cx + 22, y0 + 38), (cx + 12, y0 + 58), (cx + 22, y0 + 58), (cx + 14, y0 + 74),
                   (cx + 30, y0 + 52), (cx + 20, y0 + 52), (cx + 32, y0 + 38)], fill=GOLD_LT)
        # flame (fire warning)
        d.polygon([(x1 - 34, y1 - 10), (x1 - 26, y1 - 34), (x1 - 18, y1 - 18), (x1 - 12, y1 - 30), (x1 - 6, y1 - 10)],
                  fill=(220, 90, 30))
        d.rectangle([x0, y1 - 8, x1, y1], fill=(120, 90, 60))

    elif kind == "blackfriday":
        sky((250, 240, 210), (240, 220, 180))
        # shopping cart
        d.polygon([(x0 + 16, y0 + 34), (x1 - 30, y0 + 34), (x1 - 44, y1 - 26), (x0 + 30, y1 - 26)], fill=None,
                  outline=(50, 50, 60), width=3)
        for lx in range(x0 + 34, x1 - 40, 18):
            d.line([lx, y0 + 36, lx - 8, y1 - 28], fill=(50, 50, 60), width=2)
        d.ellipse([x0 + 44, y1 - 20, x0 + 56, y1 - 8], fill=(50, 50, 60))
        d.ellipse([x1 - 56, y1 - 20, x1 - 44, y1 - 8], fill=(50, 50, 60))
        # boxes in cart
        d.rectangle([cx - 30, y0 + 8, cx + 2, y0 + 32], fill=(180, 60, 50))
        d.rectangle([cx + 6, y0 + 14, cx + 34, y0 + 32], fill=(40, 110, 160))
        # rising arrow + tag
        d.line([(x1 - 66, y1 - 40), (x1 - 40, y1 - 62), (x1 - 18, y1 - 44)], fill=GREEN, width=4)
        d.polygon([(x1 - 40, y1 - 62), (x1 - 52, y1 - 56), (x1 - 30, y1 - 52)], fill=GREEN)
        if big:
            d.text((x0 + 8, y1 - 16), "$13.1BN  +11.1%", font=F(True, 12), fill=RED_DK)

    elif kind == "drones":
        sky((12, 18, 40), (30, 50, 95))
        for sx, sy, sr in [(24, 14, 1), (80, 8, 1), (140, 18, 2), (200, 10, 1), (260, 16, 1)]:
            d.ellipse([x0 + sx - sr, y0 + sy - sr, x0 + sx + sr, y0 + sy + sr], fill=WHITE)
        # drone silhouettes
        for dx, dy, s in [(40, 30, 10), (110, 52, 13), (180, 26, 9), (240, 58, 11)]:
            d.rectangle([x0 + dx - s, y0 + dy - 3, x0 + dx + s, y0 + dy + 3], fill=(200, 205, 215))
            d.rectangle([x0 + dx - 3, y0 + dy - s, x0 + dx + 3, y0 + dy + s], fill=(200, 205, 215))
            d.ellipse([x0 + dx - s - 4, y0 + dy - s - 4, x0 + dx - s + 4, y0 + dy - s + 4], fill=(160, 165, 175))
            d.ellipse([x0 + dx + s - 4, y0 + dy - s - 4, x0 + dx + s + 4, y0 + dy - s + 4], fill=(160, 165, 175))
        # ground flashes
        for fx in (x0 + 60, x0 + 190):
            d.ellipse([fx - 8, y1 - 22, fx + 8, y1 - 6], fill=(255, 180, 60))

    elif kind == "odesa":
        sky((210, 190, 170), (190, 165, 145))
        # apartment block, one window broken, smoke
        d.rectangle([cx - 44, y0 + 22, cx + 44, y1 - 8], fill=(150, 130, 110))
        for wy in (y0 + 30, y0 + 48):
            for wx in (cx - 34, cx - 8, cx + 18):
                d.rectangle([wx, wy, wx + 14, wy + 12], fill=(60, 70, 90))
        d.rectangle([cx + 18, y0 + 48, cx + 32, y0 + 60], fill=(30, 30, 34))
        d.ellipse([cx + 8, y0 + 2, cx + 26, y0 + 18], fill=(120, 120, 125))
        d.ellipse([cx + 20, y0 - 6, cx + 40, y0 + 10], fill=(140, 140, 145))
        d.rectangle([cx - 60, y1 - 8, cx + 60, y1], fill=(110, 95, 80))
        if big:
            d.text((x0 + 8, y0 + 4), "1 KILLED \u00b7 5 INJURED", font=F(True, 11), fill=RED_DK)

    else:  # fallback: simple globe
        sky((168, 205, 228), (120, 175, 210))
        d.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], fill=SEA)
        d.ellipse([cx - 18, cy - 18, cx + 6, cy + 2], fill=GREEN)
        d.ellipse([cx + 2, cy + 8, cx + 22, cy + 24], fill=GREEN)


# ---------------------------------------------------------------- layout
def section_header(d, x, y, w, text, color=NAVY):
    d.text((x, y), text, font=F(True, 13), fill=color)
    d.line([x, y + 19, x + w, y + 19], fill=RED, width=2)
    return y + 24


def build():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    M = 16  # outer margin

    # ---- masthead (0-76)
    d.rectangle([0, 0, W, 76], fill=NAVY)
    d.rectangle([0, 76, W, 79], fill=RED)
    d.text((M, 10), "THE WORLD IN ONE DAY", font=F(True, 38), fill=WHITE)
    d.text((M, 52), "The day's most consequential stories, across regions and fields",
           font=F(False, 13), fill=(200, 210, 228))
    date_txt = "SUNDAY 29 NOVEMBER 2026"
    dw = d.textlength(date_txt, font=F(True, 17))
    d.text((W - M - dw, 12), date_txt, font=F(True, 17), fill=GOLD_LT)
    sub2 = "38 STORIES  \u00b7  11 REGIONS  \u00b7  RESEARCH CUTOFF 09:10 UTC"
    dw2 = d.textlength(sub2, font=F(False, 11))
    d.text((W - M - dw2, 54), sub2, font=F(False, 11), fill=(200, 210, 228))

    # ---- stats strip (84-126)
    y0, y1 = 84, 126
    sw = (W - 2 * M - 5 * 6) // 6
    for i, (num, lab) in enumerate(STATS):
        x = M + i * (sw + 6)
        d.rounded_rectangle([x, y0, x + sw, y1], radius=4, fill=PAPER, outline=LINE)
        d.text((x + 8, y0 + 5), num, font=F(True, 15), fill=RED_DK)
        d.text((x + 8, y0 + 25), lab, font=F(False, 8), fill=MUTE)

    # ---- leads (132-360)
    ly = section_header(d, M, 132, W - 2 * M, "TOP STORIES")
    col_w = (W - 2 * M - 2 * 10) // 3
    lead_h = 202
    for i, (head, deck, tg, sc) in enumerate(LEADS):
        x = M + i * (col_w + 10)
        d.rounded_rectangle([x, ly, x + col_w, ly + lead_h], radius=5, fill=PAPER, outline=LINE)
        scene(img, (x + 6, ly + 6, x + col_w - 6, ly + 84), sc)
        tag(d, x + 10, ly + 92, tg, F(True, 8), bg=RED if i == 0 else NAVY)
        ty = ly + 112
        ty = text_block(d, x + 10, ty, head, F(True, 16), col_w - 20, fill=NAVY, lh=19, max_lines=3)
        text_block(d, x + 10, ty + 3, deck, F(False, 11), col_w - 20, fill=INK, lh=14, max_lines=4)

    # ---- tier 2 (366-522)
    ty2 = section_header(d, M, 366, W - 2 * M, "THE DAY IN DEPTH")
    col2_w = (W - 2 * M - 3 * 10) // 4
    t2_h = 128
    for i, (head, deck, tg, sc) in enumerate(TIER2):
        x = M + i * (col2_w + 10)
        d.rounded_rectangle([x, ty2, x + col2_w, ty2 + t2_h], radius=5, fill=PAPER, outline=LINE)
        scene(img, (x + 6, ty2 + 6, x + col2_w - 6, ty2 + 52), sc)
        d.text((x + 8, ty2 + 56), tg, font=F(True, 8), fill=RED_DK)
        hy = text_block(d, x + 8, ty2 + 68, head, F(True, 12), col2_w - 16, fill=NAVY, lh=14, max_lines=2)
        text_block(d, x + 8, hy + 2, deck, F(False, 10), col2_w - 16, fill=INK, lh=12, max_lines=3)

    # ---- grid (528-756)
    gy = section_header(d, M, 528, W - 2 * M, "AROUND THE WORLD")
    gcol_w = (W - 2 * M - 4 * 8) // 5
    grow_h = 102
    for i, (head, deck, tg, sc) in enumerate(GRID):
        r, c = divmod(i, 5)
        x = M + c * (gcol_w + 8)
        y = gy + r * (grow_h + 8)
        d.rounded_rectangle([x, y, x + gcol_w, y + grow_h], radius=4, fill=PAPER, outline=LINE)
        scene(img, (x + 5, y + 5, x + gcol_w - 5, y + 41), sc)
        hy = text_block(d, x + 7, y + 44, head, F(True, 10), gcol_w - 14, fill=NAVY, lh=12, max_lines=2)
        text_block(d, x + 7, hy + 1, deck, F(False, 9), gcol_w - 14, fill=INK, lh=11, max_lines=3)

    return img, d


def draw_wire(img, d):
    wy = section_header(d, M, 770, W - 2 * M, "THE WIRE \u2014 21 MORE STORIES")
    col_w = (W - 2 * M - 16) // 2
    fnt = F(False, 11)
    fntn = F(True, 11)
    lh = 13
    for idx, (num, line) in enumerate(WIRE):
        col, row = divmod(idx, 11)
        x = M + col * (col_w + 16)
        y = wy + row * lh
        d.text((x, y), str(num), font=fntn, fill=RED_DK)
        d.text((x + 26, y), line, font=fnt, fill=INK)
    d.line([W // 2, wy, W // 2, wy + 11 * lh], fill=LINE)
    return wy + 11 * lh


def draw_map(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(188, 216, 232))
    def px(lon, lat):
        return x0 + (lon + 180) / 360 * (x1 - x0), y0 + (75 - lat) / 135 * (y1 - y0)
    continents = [
        [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-76, 62), (-70, 58), (-60, 52),
         (-55, 47), (-65, 44), (-70, 42), (-75, 35), (-80, 32), (-81, 26), (-90, 21), (-97, 16),
         (-105, 20), (-110, 24), (-125, 40), (-125, 49), (-140, 60), (-155, 58)],
        [(-80, 10), (-75, 7), (-62, 9), (-52, 5), (-50, 0), (-35, -8), (-40, -20), (-48, -28),
         (-58, -38), (-65, -45), (-70, -52), (-73, -40), (-73, -20), (-80, -3)],
        [(-17, 15), (-10, 31), (0, 36), (10, 37), (20, 32), (32, 31), (35, 28), (40, 15),
         (43, 12), (51, 11), (48, 0), (40, -10), (35, -20), (32, -28), (20, -35), (15, -27),
         (12, -18), (9, -1), (9, 4), (-8, 5)],
        [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 58), (8, 57), (18, 56), (21, 55), (24, 59),
         (30, 60), (30, 70), (40, 68), (50, 69), (60, 70), (70, 73), (80, 73), (90, 75), (100, 77),
         (110, 74), (120, 73), (130, 72), (140, 72), (150, 70), (160, 70), (170, 67), (178, 65),
         (170, 60), (162, 56), (156, 51), (142, 50), (140, 40), (135, 35), (130, 33), (127, 35),
         (122, 38), (120, 32), (115, 23), (109, 18), (105, 10), (100, 8), (97, 16), (92, 21),
         (88, 22), (80, 13), (77, 8), (72, 20), (66, 25), (60, 25), (57, 26), (52, 26), (50, 29),
         (48, 30), (44, 29), (40, 31), (36, 36), (30, 36), (26, 38), (22, 37), (19, 42), (12, 44),
         (8, 44), (3, 43), (-2, 37), (-9, 37)],
        [(114, -22), (114, -30), (115, -35), (120, -34), (129, -32), (132, -32), (135, -35),
         (140, -38), (145, -38), (150, -37), (153, -27), (153, -22), (146, -19), (142, -11),
         (136, -12), (132, -12), (126, -14), (122, -17)],
        [(-55, 60), (-45, 60), (-40, 64), (-32, 68), (-22, 70), (-20, 74), (-30, 78), (-45, 80),
         (-58, 76), (-58, 70)],
        [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51)],
        [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37), (141, 39), (141, 42), (143, 44),
         (145, 44), (142, 42), (140, 38), (138, 35), (135, 33), (131, 31)],
        [(167, -45), (170, -43), (173, -41), (175, -38), (177, -38), (175, -40), (172, -43), (168, -46)],
        [(44, -16), (47, -15), (50, -16), (50, -22), (47, -25), (44, -22), (43, -18)],
    ]
    for poly in continents:
        d.polygon([px(lon, lat) for lon, lat in poly], fill=(222, 206, 164), outline=(180, 160, 130))
    # label nudges (AUDIT-2 L4): Kyiv label sits below its pin so the Moscow pin
    # no longer crosses the text; Taipei label sits above its pin.
    LAB_DY = {"Kyiv": 10, "Taipei": 0}
    for lon, lat, lab in PINS:
        x, y = px(lon, lat)
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=RED, outline=WHITE, width=1)
    # labels after all pins, so no pin can paint over a label (Kyiv's "K"
    # was covered by the Odesa pin drawn after it in the same loop).
    for lon, lat, lab in PINS:
        if lab:
            x, y = px(lon, lat)
            d.text((x + 4, y - 5 + LAB_DY.get(lab, 0)), lab, font=F(False, 8), fill=NAVY)
    tag(d, x0 + 4, y1 - 18, "WORLD MAP \u00b7 25 PINS", F(True, 8), bg=NAVY)


def draw_timeline(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=PAPER, outline=LINE)
    tag(d, x0 + 4, y0 + 4, "TIMELINE (UTC) \u00b7 EVENT & PUBLICATION TIMES", F(True, 8), bg=NAVY)
    mid = (y0 + y1) // 2 + 8
    d.line([x0 + 10, mid, x1 - 10, mid], fill=NAVY, width=2)
    n = len(TIMELINE)
    for i, (t, lab) in enumerate(TIMELINE):
        x = x0 + 44 + i * ((x1 - x0 - 88) // (n - 1))
        d.ellipse([x - 3, mid - 3, x + 3, mid + 3], fill=RED)
        tw = d.textlength(t, font=F(True, 9))
        d.text((x - tw / 2, mid - 18), t, font=F(True, 9), fill=RED_DK)
        lw = d.textlength(lab, font=F(False, 8))
        d.text((x - lw / 2, mid + 7), lab, font=F(False, 8), fill=INK)


def main():
    img, d = build()
    draw_wire(img, d)
    # footer: map left, timeline right (942-1004), sources line at bottom
    draw_map(d, M, 942, 512, 1004)
    draw_timeline(d, 524, 942, W - M, 1004)
    src = ("Sources: Reuters \u00b7 AP \u00b7 AFP \u00b7 Al Jazeera \u00b7 USGS \u00b7 MSF \u00b7 UN \u00b7 Adobe Analytics \u00b7 CEC Taiwan \u00b7 "
           "h.ua \u00b7 BytesEU \u00b7 EUReflect \u00b7 QOM News \u00b7 Crypto.news.  Claims labelled as such.  DATE CHECK: "
           "29 Nov events + 28 Nov events with a 29 Nov hook only.")
    d.text((M, 1010), src, font=F(False, 8), fill=MUTE)
    img.save("entry.png", optimize=True)
    print("saved entry.png", img.size)


if __name__ == "__main__":
    main()
