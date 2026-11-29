"""Build-time renderer (Pillow). Writes entry.png, 1024x1024, deterministic.

Re-derived in a fresh post-opening session from the research package
(RESEARCH.md / sources.json) and the approved image, with fresh code.
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

# ---- palette (sampled from the approved image) ----
CREAM = (246, 241, 227)
CARD = (252, 249, 240)
INK = (22, 35, 63)
RED = (179, 39, 30)
RED_DK = (150, 20, 20)
GOLD = (232, 190, 80)
GOLD_LT = (255, 214, 90)
GOLD_DK = (251, 191, 36)
BORDER = (214, 204, 182)
DECK = (58, 64, 78)
MUTE = (105, 110, 125)
SRC = (120, 118, 110)
OCEAN = (198, 222, 238)
LAND = (222, 206, 164)

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"


def F(bold, size):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(FONT_DIR + name, size)


def wrap(d, text, font, maxw):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(d, x, y, text, font, maxw, fill, lh, max_lines=None):
    """Draw wrapped paragraph; return number of lines used."""
    lines = wrap(d, text, font, maxw)
    if max_lines is not None:
        assert len(lines) <= max_lines, "overflow: %r -> %d lines" % (text[:40], len(lines))
    for i, ln in enumerate(lines):
        d.text((x, y + i * lh), ln, font=font, fill=fill)
    return len(lines)


# ---- content (final 38 stories; wording follows the approved image) ----
# (headline, deck, kicker, scene)
LEADS = [
    ("SPAIN VOTES \u2014 FAR RIGHT AT THE GATES",
     "Election for 350 seats; ~38.6M voters. Polls put PP ~31%, PSOE ~30%, Vox ~18% \u2014 a PP+Vox coalition (~190 seats) is the likeliest. Polls close 19:00 UTC.",
     "ELECTION \u00b7 WESTERN EUROPE", "spain"),
    ("THREE HOUTHI MISSILES DOWNED OVER SAUDI ARABIA",
     "Coalition intercepts 3 ballistic missiles \u2014 1 at Riyadh, 2 at Eastern Province \u2014 in the early hours. No civilian casualties, coalition says.",
     "CONFLICT \u00b7 MIDDLE EAST", "houthi"),
    ("MYANMAR STRIKES KILL \u226530 \u2014 AT A WEDDING",
     "Airstrikes hit a wedding in Moe Bye (~21 killed, incl. 5 children) and a market in Mrauk-U (\u22659) in three strikes. 9 days after the ICJ ruling (19 Nov). (AFP)",
     "CONFLICT \u00b7 SE ASIA", "myanmar"),
]

DEPTH = [
    ("CHINA: \u2018REUNIFICATION CANNOT BE STOPPED\u2019",
     "Beijing after Taiwan\u2019s vote (DPP 10, KMT 11, +1 independent): \u2018cannot be stopped\u2019.",
     "POLITICS \u00b7 EAST ASIA", "china"),
    ("ZELENSKYY: CEASEFIRE OFFER",
     "Kyiv offers a stop \u2018where we stay\u2019, then diplomacy; rejects a US deal making Ukraine pay. (Interview published 29 Nov.)",
     "DIPLOMACY \u00b7 EASTERN EUROPE", "zelenskyy"),
    ("UN CHIEF CONDEMNS STRIKE ON MSF CLINIC",
     "Two MSF guards killed; clinic services halted. IDF blames Hamas; MSF disputes it.",
     "HUMANITARIAN \u00b7 MIDDLE EAST", "msf"),
    ("EU BUDGET SUMMIT FAILS",
     "No deal on the proposed \u20ac1.78tn budget or Ukraine loan after ~14 hours. Hungary, Slovakia, Czechia refuse.",
     "DIPLOMACY \u00b7 WESTERN EUROPE", "eu"),
]

GRID = [
    ("PHILIPPINES CHALLENGES CHINESE SHIP IN ITS EEZ",
     "Coast Guard radio-challenges research vessel Tan Suo Er Hao ~49 nm off Burgos; no permit, Manila says.",
     "philippines"),
    ("KAZAKHSTAN VOTES IN SNAP LOCAL POLLS",
     "10,971 candidates contest 3,447 council seats; turnout 12.31% by 10:00. Results within 5 days.",
     "kazakhstan"),
    ("TENS OF THOUSANDS RALLY IN TBILISI FOR EU PATH",
     "Two years after accession talks were suspended, crowds demand new elections and freed detainees.",
     "tbilisi"),
    ("M5.4 QUAKE SWARM IN THE MOLUCCA SEA",
     "Main shock 01:30 UTC at 35 km depth; ~4,000 felt it. No damage; tsunami risk low. (USGS)",
     "molucca"),
    ("KAMCHATKA QUAKE \u2014 MAGNITUDE DISPUTED",
     "Russia says M6.2, USGS says M6.7. Deep quake (~189 km) woke Petropavlovsk; no damage reported.",
     "kamchatka"),
    ("EL NI\u00d1O: 34 DEAD IN ECUADOR SINCE AUG",
     "Piura, Peru, floods after 143 mm of rain in 24h; ~2,000 families hit. Ecuador polls moved in 5 provinces.",
     "elnino"),
    ("AUSTRALIA: FLASH FLOODS, STORMS, FIRE ALERTS",
     "Gold Coast sees >116 mm of rain in hours; storm warnings in Qld/NSW; heatwave and fire alerts elsewhere.",
     "australia"),
    ("BLACK FRIDAY: RECORD $13.1BN ONLINE",
     "US online sales +11.1% on last year, beating Adobe\u2019s $12.9bn forecast. Cyber Monday forecast: $15.1bn.",
     "blackfriday"),
    ("RUSSIA CLAIMS 1,017 DRONES DOWNED",
     "Moscow says >500 headed for the capital region \u2014 the second straight night of four-figure claims. Unverified.",
     "drones"),
    ("ODESA STRIKE KILLS 1, INJURES 5",
     "Overnight strike damages homes and a warehouse; fires in a residential block and a farm building.",
     "odesa"),
]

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

# (name, lat, lon) — 25 pins; label offsets (dx, dy) for the 8 labelled ones
PINS = [
    ("Madrid", 40.4168, -3.7038),
    ("Riyadh", 24.71, 46.68),
    ("Mrauk-U", 20.60, 93.19),
    ("Moscow", 55.76, 37.62),
    ("Odesa", 46.48, 30.73),
    ("Taipei", 25.03, 121.56),
    ("Kyiv", 50.45, 30.52),
    ("Gaza City", 31.50, 34.47),
    ("Brussels", 50.8503, 4.3517),
    ("Burgos", 18.51, 120.65),
    ("Seoul", 37.57, 126.98),
    ("Astana", 51.1694, 71.4491),
    ("Wellington", -41.2865, 174.7762),
    ("Tbilisi", 41.7151, 44.8271),
    ("Tirana", 41.3275, 19.8187),
    ("Molucca", 2.734, 126.851),
    ("Petropavlovsk", 53.02, 158.65),
    ("Piura", -5.19, -80.63),
    ("Gold Coast", -28.02, 153.43),
    ("Gulf of Aden", 13.5, 47.5),
    ("Karachi", 24.86, 67.01),
    ("Jakarta", -6.19, 106.82),
    ("Los Angeles", 34.05, -118.25),
    ("Eugene", 44.05, -123.09),
    ("Paris", 48.8566, 2.3522),
]
LABELS = {
    "Los Angeles": ("LA", 5, -4),
    "Piura": ("Piura", 5, 1),
    "Riyadh": ("Riyadh", 5, 3),
    "Karachi": ("Karachi", 5, -4),
    "Seoul": ("Seoul", 4, -9),
    "Taipei": ("Taipei", 4, 3),
    "Jakarta": ("Jakarta", -36, 2),
    "Kyiv": ("Kyiv", -30, -4),
}

SOURCES = ("Sources: Reuters \u00b7 AP \u00b7 AFP \u00b7 Al Jazeera \u00b7 USGS \u00b7 MSF \u00b7 UN \u00b7 "
           "Adobe Analytics \u00b7 CEC Taiwan \u00b7 h.ua \u00b7 BytesEU \u00b7 EUReflect \u00b7 QOM News \u00b7 "
           "Crypto.news. Claims labelled as such. DATE CHECK: 29 Nov events + 28 Nov events with a 29 Nov hook only.")


# ---- illustration scenes (flat pictogram style, fresh code) ----
def _star4(d, cx, cy, r, fill):
    d.polygon([(cx, cy - r), (cx + r * 0.35, cy - r * 0.35), (cx + r, cy),
               (cx + r * 0.35, cy + r * 0.35), (cx, cy + r),
               (cx - r * 0.35, cy + r * 0.35), (cx - r, cy),
               (cx - r * 0.35, cy - r * 0.35)], fill=fill)


def scene_spain(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(248, 222, 138))
    d.ellipse([x + 14, y + 6, x + 34, y + 26], fill=(240, 205, 110))
    d.ellipse([x + 20, y + 12, x + 28, y + 20], fill=(232, 183, 62))
    # brown skyline along the bottom
    for bx, bh in [(0, 16), (28, 26), (58, 12), (88, 22), (252, 20), (278, 28)]:
        d.rectangle([x + bx, y + h - 8 - bh, x + bx + 24, y + h - 8], fill=(122, 88, 52))
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(139, 100, 58))
    # ballot box: red top, yellow body, red base; white ballot on top
    d.rectangle([x + 150, y + 30, x + 232, y + 40], fill=(198, 48, 38))
    d.rectangle([x + 150, y + 40, x + 232, y + 62], fill=(240, 196, 64))
    d.rectangle([x + 150, y + 62, x + 232, y + 72], fill=(198, 48, 38))
    d.rectangle([x + 170, y + 26, x + 212, y + 31], fill=(90, 60, 40))
    d.rectangle([x + 178, y + 10, x + 204, y + 27], fill=(255, 255, 255))
    d.line([x + 182, y + 15, x + 200, y + 15], fill=(198, 48, 38), width=2)
    d.line([x + 182, y + 20, x + 200, y + 20], fill=(198, 48, 38), width=2)


def scene_houthi(d, x, y, w, h):
    # night sky gradient (13,22,48) -> (22,36,71)
    for i in range(h):
        t = i / max(h - 1, 1)
        d.line([x, y + i, x + w, y + i],
               fill=(round(13 + 9 * t), round(22 + 14 * t), round(48 + 23 * t)))
    # 3 gold missile arcs from the lower right, curving up to the bursts
    bursts = [(92, 18), (166, 12), (238, 20)]
    for (bx, by) in bursts:
        pts = []
        for s in range(11):
            t = s / 10.0
            px = x + (w - 8) + (bx - (w - 8)) * t
            py = y + (h - 2) + (by - (h - 2)) * t - 14 * t * (1 - t) * 4
            pts.append((px, py))
        d.line(pts, fill=(255, 205, 100), width=1)
    # 3 white-orange interceptor lines rising from the ground
    for (bx, by) in bursts:
        d.line([x + bx - 14, y + h, x + bx, y + by + 6], fill=(255, 240, 210), width=2)
    # 3 starbursts
    for (bx, by) in bursts:
        cx, cy = x + bx, y + by
        d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], outline=(255, 214, 90), width=2)
        for ang in range(0, 360, 45):
            import math
            r1, r2 = 12, 19
            a = math.radians(ang)
            d.line([cx + r1 * math.cos(a), cy + r1 * math.sin(a),
                    cx + r2 * math.cos(a), cy + r2 * math.sin(a)],
                   fill=GOLD_DK, width=2)
        d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(255, 255, 255))
        for sx, sy in [(-16, 8), (15, -6), (6, 14)]:
            d.ellipse([cx + sx - 1, cy + sy - 1, cx + sx + 1, cy + sy + 1], fill=GOLD_LT)
    # Riyadh skyline silhouette drawn LAST so trails rise from behind it
    sky = (11, 19, 43)
    for bx, bw, bh in [(0, 34, 18), (36, 26, 26), (64, 30, 14), (96, 24, 22),
                       (196, 28, 16), (226, 30, 24), (258, 26, 14), (286, 27, 20)]:
        d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=sky)
    # Kingdom Centre tower with arch opening
    tx0, tx1, top = 148, 172, 30
    d.polygon([(x + tx0, y + h), (x + tx0, y + top + 8), (x + 160, y + top),
               (x + tx1, y + top + 8), (x + tx1, y + h)], fill=sky)
    d.polygon([(x + 156, y + top + 16), (x + 160, y + top + 8), (x + 164, y + top + 16),
               (x + 164, y + top + 24), (x + 156, y + top + 24)], fill=(16, 27, 56))
    # lit gold windows
    for wx, wy in [(10, 62), (44, 56), (72, 66), (104, 60), (158, 52), (206, 64),
                   (234, 58), (264, 66), (292, 60), (158, 64), (44, 68)]:
        d.rectangle([x + wx, y + wy, x + wx + 2, y + wy + 2], fill=(255, 210, 90))


def scene_myanmar(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(64, 48, 86))
    d.ellipse([x + 278, y + 8, x + 296, y + 26], fill=(238, 228, 200))
    # white wedding canopy (tent roof) + posts
    d.polygon([(x + 80, y + 56), (x + 156, y + 14), (x + 232, y + 56)], fill=(250, 246, 235))
    d.rectangle([x + 108, y + 56, x + 111, y + 72], fill=(250, 246, 235))
    d.rectangle([x + 200, y + 56, x + 203, y + 72], fill=(250, 246, 235))
    d.rectangle([x + 154, y + 40, x + 157, y + 72], fill=(250, 246, 235))
    d.ellipse([x + 152, y + 36, x + 160, y + 44], fill=(240, 200, 90))
    for cx, cy, col in [(100, 66, (230, 140, 160)), (124, 70, (240, 200, 90)),
                        (146, 66, (250, 246, 235)), (172, 70, (230, 140, 160)),
                        (196, 66, (240, 200, 90)), (214, 70, (250, 246, 235))]:
        d.ellipse([x + cx - 3, y + cy - 3, x + cx + 3, y + cy + 3], fill=col)


def scene_china(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(168, 208, 232))
    d.rectangle([x, y + 18, x + w // 3, y + h], fill=(96, 164, 96))
    d.rectangle([x + w // 3, y + 18, x + 2 * w // 3, y + h], fill=(88, 148, 198))
    d.rectangle([x + 2 * w // 3, y + 18, x + w, y + h], fill=(172, 110, 70))
    for wy in (24, 32, 40):
        for wx in range(6, w - 10, 22):
            d.arc([x + wx, y + wy, x + wx + 12, y + wy + 6], 180, 360, fill=(255, 255, 255))
    # red flag (left) and green flag (right)
    d.line([x + 30, y + 6, x + 30, y + 20], fill=(60, 60, 60), width=2)
    d.polygon([(x + 30, y + 6), (x + 48, y + 10), (x + 30, y + 14)], fill=(200, 50, 40))
    d.line([x + 198, y + 6, x + 198, y + 20], fill=(60, 60, 60), width=2)
    d.polygon([(x + 198, y + 6), (x + 216, y + 10), (x + 198, y + 14)], fill=(40, 140, 80))
    # white boat in the middle
    d.polygon([(x + 100, y + 26), (x + 140, y + 26), (x + 132, y + 36), (x + 108, y + 36)],
              fill=(255, 255, 255))
    d.rectangle([x + 112, y + 18, x + 128, y + 26], fill=(60, 60, 70))


def scene_zelenskyy(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h // 2], fill=(242, 212, 84))
    d.rectangle([x, y + h // 2, x + w, y + h], fill=(62, 92, 172))
    d.rectangle([x + 10, y + 6, x + 34, y + 12], fill=(62, 92, 172))
    d.rectangle([x + 10, y + 12, x + 34, y + 18], fill=(242, 212, 84))
    d.ellipse([x + 102, y + 14, x + 134, y + 32], fill=(35, 35, 45))
    for sx, sy in [(100, 10), (136, 10), (118, 8)]:
        d.line([x + sx, y + sy, x + sx + 4, y + sy - 4], fill=(35, 35, 45), width=1)
    for cx, cy in [(176, 12), (192, 18), (206, 10)]:
        d.ellipse([x + cx - 5, y + cy - 3, x + cx + 5, y + cy + 3], fill=(90, 160, 90))


def scene_msf(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(198, 220, 236))
    d.rectangle([x, y + 34, x + w, y + h], fill=(172, 152, 126))
    # sign board on a pole (left)
    d.line([x + 26, y + 12, x + 26, y + 36], fill=(80, 70, 60), width=2)
    d.rectangle([x + 14, y + 10, x + 40, y + 20], fill=(255, 255, 255), outline=(150, 145, 135))
    # white clinic building with red cross
    d.polygon([(x + 82, y + 18), (x + 150, y + 18), (x + 116, y + 6)], fill=(250, 246, 235))
    d.rectangle([x + 82, y + 18, x + 150, y + 36], fill=(250, 246, 235))
    d.rectangle([x + 112, y + 20, x + 120, y + 32], fill=(200, 40, 35))
    d.rectangle([x + 108, y + 24, x + 124, y + 28], fill=(200, 40, 35))
    # light-blue flag (right)
    d.line([x + 204, y + 8, x + 204, y + 36], fill=(80, 70, 60), width=2)
    d.rectangle([x + 204, y + 8, x + 220, y + 15], fill=(140, 190, 230))


def scene_eu(d, x, y, w, h):
    # background gradient #1E3A8A -> (26,50,118)
    for i in range(h):
        t = i / max(h - 1, 1)
        d.line([x, y + i, x + w, y + i],
               fill=(round(30 - 4 * t), round(58 - 8 * t), round(138 - 20 * t)))
    # round negotiation table
    cx, cy = x + 135, y + 24
    d.ellipse([x + 67, y + 5, x + 203, y + 43], fill=(16, 36, 88), outline=(8, 22, 56), width=1)
    # 12 gold stars in a circle r=11
    import math
    for k in range(12):
        a = math.radians(k * 30 - 90)
        _star4(d, cx + 11 * math.cos(a), cy + 11 * math.sin(a), 4, GOLD_LT)
    # sharp diagonal crack splitting the table
    d.polygon([(x + 108, y + 3), (x + 115, y + 3), (x + 168, y + 44), (x + 161, y + 44)],
              fill=(30, 58, 138))
    # big gold euro + stacked white files (left)
    d.text((x + 8, y + 4), "\u20ac", font=F(True, 16), fill=GOLD)
    for fy in (26, 32, 38):
        d.rectangle([x + 8, y + fy, x + 36, y + fy + 5], fill=(255, 255, 255), outline=GOLD)
    # 3 red chair blocks stepping back/away (right)
    for bx, by in [(200, 32), (209, 28), (218, 24)]:
        d.rectangle([x + bx, y + by, x + bx + 11, y + by + 9], fill=(220, 38, 38),
                    outline=RED_DK)


def scene_philippines(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + 14], fill=(170, 210, 235))
    d.rectangle([x, y + 14, x + w, y + h], fill=(60, 120, 180))
    for wy in (20, 28):
        for wx in range(4, w - 8, 18):
            d.arc([x + wx, y + wy, x + wx + 10, y + wy + 5], 180, 360, fill=(255, 255, 255))
    d.polygon([(x + 8, y + 18), (x + 44, y + 18), (x + 38, y + 28), (x + 14, y + 28)],
              fill=(255, 255, 255))
    d.rectangle([x + 20, y + 12, x + 30, y + 18], fill=(230, 230, 230))
    d.polygon([(x + 122, y + 16), (x + 176, y + 16), (x + 168, y + 28), (x + 130, y + 28)],
              fill=(120, 125, 135))
    d.rectangle([x + 138, y + 8, x + 158, y + 16], fill=(100, 105, 115))
    for r in (4, 8, 12):
        d.arc([x + 72 - r, y + 18 - r, x + 72 + r, y + 18 + r], -60, 60, fill=(255, 210, 90))


def scene_kazakhstan(d, x, y, w, h):
    for i in range(h):
        t = i / max(h - 1, 1)
        d.line([x, y + i, x + w, y + i],
               fill=(round(245 - 5 * t), round(220 - 20 * t), round(150 - 30 * t)))
    d.ellipse([x + 158, y + 6, x + 170, y + 18], fill=(232, 183, 62))
    d.rectangle([x, y + 24, x + w, y + h], fill=(210, 180, 120))
    d.rectangle([x + 80, y + 14, x + 110, y + 30], fill=(50, 90, 160))
    d.rectangle([x + 88, y + 8, x + 102, y + 14], fill=(255, 255, 255))


def scene_tbilisi(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(210, 220, 235))
    d.rectangle([x + 8, y + 4, x + 30, y + 14], fill=(40, 70, 160))
    for sx, sy in [(12, 7), (20, 7), (16, 10), (24, 10)]:
        _star4(d, x + sx, y + sy, 2, GOLD_LT)
    d.rectangle([x + 155, y + 4, x + 177, y + 14], fill=(255, 255, 255))
    d.line([x + 166, y + 4, x + 166, y + 14], fill=(200, 50, 40), width=2)
    d.line([x + 155, y + 9, x + 177, y + 9], fill=(200, 50, 40), width=2)
    for i, cx in enumerate(range(45, 150, 11)):
        col = (180, 60, 60) if i % 4 == 1 else (60, 60, 75)
        d.ellipse([x + cx - 3, y + 16, x + cx + 3, y + 22], fill=col)
        d.rectangle([x + cx - 5, y + 22, x + cx + 5, y + 32], fill=col)


def scene_molucca(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + 12], fill=(180, 215, 235))
    d.rectangle([x, y + 12, x + w, y + h], fill=(70, 130, 190))
    d.polygon([(x + 75, y + 14), (x + 110, y + 2), (x + 145, y + 14)], fill=(90, 160, 90))
    for r, col in [(14, (255, 255, 255)), (10, (255, 210, 90)), (6, (255, 255, 255))]:
        d.ellipse([x + 110 - r, y + 20 - r, x + 110 + r, y + 20 + r], outline=col, width=1)
    d.ellipse([x + 107, y + 17, x + 113, y + 23], fill=(200, 50, 40))


def scene_kamchatka(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(185, 215, 235))
    d.polygon([(x + 100, y + 32), (x + 135, y + 6), (x + 170, y + 32)], fill=(70, 60, 80))
    d.polygon([(x + 128, y + 12), (x + 135, y + 6), (x + 142, y + 12), (x + 138, y + 14),
               (x + 132, y + 14)], fill=(255, 255, 255))
    pts = [(x + 8, y + 22), (x + 20, y + 12), (x + 32, y + 26), (x + 44, y + 14),
           (x + 56, y + 24), (x + 68, y + 16), (x + 82, y + 22)]
    d.line(pts, fill=(200, 50, 40), width=2)


def scene_elnino(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + 14], fill=(120, 140, 165))
    for rx in range(10, w, 16):
        d.line([x + rx, y + 2, x + rx - 4, y + 12], fill=(200, 210, 225), width=1)
    d.rectangle([x, y + 14, x + w, y + h], fill=(90, 140, 180))
    d.polygon([(x + 55, y + 12), (x + 105, y + 12), (x + 80, y + 2)], fill=(180, 50, 40))
    d.rectangle([x + 60, y + 12, x + 100, y + 28], fill=(240, 230, 210))
    d.rectangle([x + 76, y + 18, x + 84, y + 28], fill=(120, 90, 60))
    d.polygon([(x + 130, y + 24), (x + 165, y + 24), (x + 158, y + 30), (x + 137, y + 30)],
              fill=(230, 130, 50))


def scene_australia(d, x, y, w, h):
    for i in range(h):
        t = i / max(h - 1, 1)
        d.line([x, y + i, x + w, y + i],
               fill=(round(245 - 5 * t), round(200 - 30 * t), round(120 - 30 * t)))
    d.ellipse([x + 14, y + 6, x + 26, y + 18], fill=(232, 183, 62))
    d.ellipse([x + 95, y + 4, x + 125, y + 14], fill=(120, 125, 135))
    d.ellipse([x + 118, y + 8, x + 148, y + 18], fill=(105, 110, 120))
    d.polygon([(x + 128, y + 16), (x + 124, y + 24), (x + 130, y + 22), (x + 126, y + 30)],
              fill=(255, 220, 90))
    d.polygon([(x + 158, y + 32), (x + 172, y + 18), (x + 185, y + 32)], fill=(180, 70, 60))
    d.rectangle([x, y + 30, x + w, y + h], fill=(215, 185, 130))


def scene_blackfriday(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 246, 235))
    d.line([x + 150, y + 10, x + 168, y + 4], fill=(60, 140, 80), width=3)
    d.line([x + 30, y + 8, x + 150, y + 8], fill=(70, 70, 80), width=2)
    d.line([x + 30, y + 8, x + 44, y + 28], fill=(70, 70, 80), width=2)
    d.line([x + 150, y + 8, x + 138, y + 28], fill=(70, 70, 80), width=2)
    d.line([x + 44, y + 28, x + 138, y + 28], fill=(70, 70, 80), width=2)
    for lx in (66, 88, 110, 128):
        d.line([x + lx, y + 8, x + lx - 4, y + 28], fill=(70, 70, 80), width=1)
    d.rectangle([x + 58, y + 12, x + 84, y + 24], fill=(200, 50, 40))
    d.rectangle([x + 90, y + 14, x + 116, y + 24], fill=(60, 90, 170))
    d.ellipse([x + 42, y + 29, x + 50, y + 35], fill=(70, 70, 80))
    d.ellipse([x + 130, y + 29, x + 138, y + 35], fill=(70, 70, 80))


def scene_drones(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(22, 36, 71))
    for cx, cy in [(30, 12), (72, 20), (120, 10), (160, 18)]:
        d.rectangle([x + cx - 6, y + cy - 1, x + cx + 6, y + cy + 1], fill=(255, 255, 255))
        d.rectangle([x + cx - 1, y + cy - 6, x + cx + 1, y + cy + 6], fill=(255, 255, 255))
    for cx, cy in [(50, 28), (142, 28)]:
        d.ellipse([x + cx - 3, y + cy - 3, x + cx + 3, y + cy + 3], fill=(255, 170, 60))


def scene_odesa(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(220, 205, 175))
    d.rectangle([x + 70, y + 8, x + 130, y + 32], fill=(150, 145, 135))
    for wx in (78, 94, 110):
        for wy in (14, 22):
            d.rectangle([x + wx, y + wy, x + wx + 8, y + wy + 5], fill=(70, 68, 64))
    d.ellipse([x + 148, y + 2, x + 158, y + 12], fill=(180, 175, 168))
    d.ellipse([x + 158, y + 0, x + 166, y + 8], fill=(190, 185, 178))


SCENES = {
    "spain": scene_spain, "houthi": scene_houthi, "myanmar": scene_myanmar,
    "china": scene_china, "zelenskyy": scene_zelenskyy, "msf": scene_msf,
    "eu": scene_eu, "philippines": scene_philippines, "kazakhstan": scene_kazakhstan,
    "tbilisi": scene_tbilisi, "molucca": scene_molucca, "kamchatka": scene_kamchatka,
    "elnino": scene_elnino, "australia": scene_australia,
    "blackfriday": scene_blackfriday, "drones": scene_drones, "odesa": scene_odesa,
}


# ---- layout ----
def _card(d, x, y, w, h):
    d.rounded_rectangle([x, y, x + w, y + h], radius=4, fill=CARD, outline=BORDER, width=1)


def _section(d, y, text):
    d.text((16, y), text, font=F(True, 14), fill=INK)
    d.rectangle([16, y + 17, 1008, y + 19], fill=RED)


def build():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    # masthead
    d.rectangle([0, 0, W, 76], fill=INK)
    d.text((16, 8), "THE WORLD IN ONE DAY", font=F(True, 38), fill=(255, 255, 255))
    dt = "SUNDAY 29 NOVEMBER 2026"
    d.text((1008 - d.textlength(dt, font=F(True, 15)), 14), dt, font=F(True, 15), fill=GOLD)
    d.text((16, 54), "The day's most consequential stories, across regions and fields",
           font=F(False, 11), fill=(255, 255, 255))
    meta = "38 STORIES \u00b7 11 REGIONS \u00b7 RESEARCH CUTOFF 09:10 UTC"
    d.text((1008 - d.textlength(meta, font=F(True, 10)), 54), meta,
           font=F(True, 10), fill=GOLD)
    d.rectangle([0, 76, W, 79], fill=RED)

    # stats strip
    for i, (val, lab) in enumerate(STATS):
        bx = 16 + i * 166
        d.rounded_rectangle([bx, 82, bx + 158, 128], radius=4, fill=CARD, outline=BORDER, width=1)
        d.text((bx + 10, 88), val, font=F(True, 20), fill=RED)
        lab_font = F(True, 8)
        if d.textlength(lab, font=lab_font) > 140:
            lab_font = F(True, 7)
        d.text((bx + 10, 112), lab, font=lab_font, fill=MUTE)

    # ---- TOP STORIES (3 lead cards) ----
    _section(d, 133, "TOP STORIES")
    for i, (head, deck, kick, scene) in enumerate(LEADS):
        cx = 16 + i * 334
        cw = 324
        _card(d, cx, 157, cw, 179)
        SCENES[scene](d, cx + 6, 162, cw - 12, 78)
        chip = F(True, 9)
        tw = d.textlength(kick, font=chip)
        chipcol = RED if i == 0 else INK
        d.rounded_rectangle([cx + 8, 242, cx + 8 + tw + 12, 255], radius=3, fill=chipcol)
        d.text((cx + 14, 244), kick, font=chip, fill=(255, 255, 255))
        para(d, cx + 8, 259, head, F(True, 14), cw - 16, INK, 16, max_lines=2)
        para(d, cx + 8, 299, deck, F(False, 10), cw - 16, DECK, 12, max_lines=3)

    # ---- THE DAY IN DEPTH (4 cards) ----
    _section(d, 367, "THE DAY IN DEPTH")
    for i, (head, deck, kick, scene) in enumerate(DEPTH):
        cx = 16 + i * 250
        cw = 240
        _card(d, cx, 391, cw, 140)
        SCENES[scene](d, cx + 5, 396, cw - 10, 46)
        d.text((cx + 8, 447), kick, font=F(True, 9), fill=RED)
        para(d, cx + 8, 461, head, F(True, 12), cw - 16, INK, 13, max_lines=2)
        para(d, cx + 8, 492, deck, F(False, 9), cw - 16, DECK, 11, max_lines=3)

    # ---- AROUND THE WORLD (10 cards, 2 x 5) ----
    _section(d, 529, "AROUND THE WORLD")
    for i, (head, deck, scene) in enumerate(GRID):
        row, col = divmod(i, 5)
        cx = 16 + col * 200
        cy = 553 + row * 114
        cw = 192
        _card(d, cx, cy, cw, 113)
        SCENES[scene](d, cx + 4, cy + 4, cw - 8, 36)
        para(d, cx + 6, cy + 44, head, F(True, 11), cw - 12, INK, 12, max_lines=2)
        para(d, cx + 6, cy + 70, deck, F(False, 9), cw - 12, DECK, 11, max_lines=3)

    # ---- THE WIRE (21 items, 2 columns) ----
    _section(d, 763, "THE WIRE \u2014 21 MORE STORIES")
    for j, (num, text) in enumerate(WIRE):
        col, k = (0, j) if j < 11 else (1, j - 11)
        wx = 16 + col * 500
        wy = 798 + k * 12
        d.text((wx, wy), str(num), font=F(True, 11), fill=RED)
        d.text((wx + 34, wy), text, font=F(False, 11), fill=INK)

    # ---- footer: map + timeline ----
    # map drawn on its own layer (ocean + rough continents in lon/lat),
    # pasted with a rounded-rect mask so land is clipped to the box
    mapbox = Image.new("RGB", (496, 64), OCEAN)
    md = ImageDraw.Draw(mapbox)

    def _mp(lon, lat):
        return ((lon + 168) * 496 / 348, 18 + (34.05 - lat) * 0.51)

    continents = [
        [(-168, 62), (-140, 70), (-110, 70), (-80, 68), (-65, 60), (-55, 48),
         (-60, 40), (-70, 35), (-80, 26), (-85, 20), (-92, 15), (-100, 18),
         (-108, 22), (-118, 32), (-125, 48), (-135, 58), (-155, 60)],
        [(-55, 60), (-45, 60), (-30, 68), (-25, 74), (-40, 78), (-58, 76), (-65, 70)],
        [(-78, 8), (-62, 10), (-52, 4), (-40, -5), (-35, -10), (-40, -22),
         (-48, -28), (-58, -38), (-68, -50), (-72, -40), (-75, -25), (-80, -12), (-82, 0)],
        [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28),
         (43, 12), (51, 10), (48, 0), (40, -10), (35, -20), (30, -30), (20, -35),
         (15, -27), (12, -18), (9, -2), (8, 4), (-5, 5), (-12, 8)],
        [(-10, 36), (0, 38), (5, 44), (12, 44), (18, 40), (25, 36), (28, 41),
         (35, 42), (40, 48), (35, 55), (30, 62), (25, 70), (35, 68), (50, 69),
         (65, 70), (80, 73), (100, 75), (120, 73), (140, 72), (160, 70),
         (175, 66), (180, 64), (170, 60), (160, 60), (150, 59), (140, 50),
         (135, 43), (130, 38), (127, 35), (122, 32), (120, 25), (110, 20),
         (105, 10), (100, 8), (97, 12), (92, 16), (88, 22), (80, 15), (75, 10),
         (70, 20), (65, 25), (60, 25), (55, 27), (50, 29), (48, 30), (44, 32),
         (40, 36), (35, 36), (30, 36), (25, 38), (20, 38), (15, 38), (10, 37), (0, 36)],
        [(113, -22), (122, -14), (132, -11), (142, -11), (146, -19), (150, -22),
         (153, -27), (150, -37), (140, -38), (132, -32), (124, -33), (115, -35), (113, -30)],
        [(130, 31), (133, 34), (137, 35), (140, 38), (141, 41), (142, 44),
         (140, 45), (138, 40), (135, 37), (131, 33)],
        [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (-1, 51)],
    ]
    for poly in continents:
        md.polygon([_mp(lon, lat) for lon, lat in poly], fill=LAND)
    _mask = Image.new("L", (496, 64), 0)
    ImageDraw.Draw(_mask).rounded_rectangle([0, 0, 495, 63], radius=4, fill=255)
    img.paste(mapbox, (16, 940), _mask)
    d.rounded_rectangle([16, 940, 512, 1004], radius=4, outline=BORDER, width=1)
    # pins first, then labels (two loops, so labels are never hidden)
    pts = []
    for name, lat, lon in PINS:
        px = 16 + (lon + 168) * 496 / 348
        py = 958 + (34.05 - lat) * 0.51
        px = min(max(px, 20), 508)
        py = min(max(py, 944), 1000)
        pts.append((name, px, py))
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=RED)
    for name, px, py in pts:
        if name in LABELS:
            txt, dx, dy = LABELS[name]
            d.text((px + dx, py + dy), txt, font=F(True, 8), fill=INK)
    d.rounded_rectangle([24, 983, 148, 999], radius=3, fill=INK)
    d.text((30, 986), "WORLD MAP \u00b7 25 PINS", font=F(True, 9), fill=(255, 255, 255))

    # timeline
    d.rounded_rectangle([524, 940, 1008, 1004], radius=4, fill=CARD, outline=BORDER, width=1)
    tl = "TIMELINE (UTC) \u00b7 EVENT & PUBLICATION TIMES"
    tw = d.textlength(tl, font=F(True, 9))
    d.rounded_rectangle([532, 943, 532 + tw + 16, 958], radius=3, fill=INK)
    d.text((540, 946), tl, font=F(True, 9), fill=(255, 255, 255))
    xs = [540 + i * 88 for i in range(6)]
    d.line([xs[0], 981, xs[-1], 981], fill=INK, width=2)
    for (t, lab), tx in zip(TIMELINE, xs):
        d.text((tx - d.textlength(t, font=F(True, 11)) / 2, 963), t,
               font=F(True, 11), fill=RED)
        d.ellipse([tx - 3, 978, tx + 3, 984], fill=RED)
        d.text((tx - d.textlength(lab, font=F(False, 8)) / 2, 990), lab,
               font=F(False, 8), fill=INK)

    # sources line
    d.text((16, 1012), SOURCES, font=F(False, 8), fill=SRC)

    return img


def main():
    img = build()
    img.save("entry.png", format="PNG")
    print("saved entry.png", img.size)


if __name__ == "__main__":
    main()
