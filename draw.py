#!/usr/bin/env python3
"""Render the news-image-20261205 v3 front page (1024x1024 PNG).

Build-time renderer only; the entrypoint is main.py, which copies the
rendered image. All art is original flat vector-style drawing with PIL.
No network, no timestamps in the output: deterministic.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "entry.png")

PAPER = (246, 241, 229)
CARD = (255, 253, 246)
NAVY = (22, 35, 63)
NAVY2 = (30, 48, 84)
GOLD = (201, 162, 39)
RED = (179, 39, 30)
GREEN = (31, 122, 63)
ORANGE = (196, 94, 10)
INK = (24, 24, 22)
MUTED = (96, 90, 78)
LINE = (216, 207, 184)
SKY = (214, 228, 238)
SEA = (206, 224, 232)
LAND = (222, 205, 164)

F_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
F_SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
F_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, f, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if d.textlength(trial, font=f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def fit_lines(d, text, f, max_w, max_lines):
    """Wrap and truncate with an ellipsis if it overflows max_lines."""
    lines = wrap(d, text, f, max_w)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines and d.textlength(lines[-1] + "...", font=f) > max_w:
            lines[-1] = lines[-1][:-1]
        lines[-1] += "..."
    return lines


def badge_w(d, label):
    return d.textlength(label, font=font(F_SANS_B, 9)) + 10


def badge(d, x, y, label, fill):
    f = font(F_SANS_B, 9)
    tw = d.textlength(label, font=f)
    d.rounded_rectangle([x, y, x + tw + 10, y + 14], radius=3, fill=fill)
    d.text((x + 5, y + 2), label, font=f, fill=(255, 255, 255))
    return tw + 10


BADGE_FILL = {"TODAY": NAVY, "OFFICIAL": (38, 84, 160), "CONFIRMED": GREEN,
              "CLAIM": ORANGE}

# ---------------------------------------------------------------- data
STATS = [
    ("1.15M", "Gambia voters"),
    ("28th", "Zaporizhzhia blackout"),
    ("65 yrs", "since last US military execution"),
    ("6 days", "SpiceJet halt"),
    ("6,750", "Doha Forum delegates"),
    ("-17%", "Bitcoin in 24 hours"),
]

TIMELINE = [
    ("08:00", "Gambia polls open"),
    ("12:30", "Chelsea v Liverpool"),
    ("13:00 CT", "Fort Hood execution"),
    ("17:00", "Gambia polls close"),
    ("18:30", "England v Ukraine"),
]

# (num, kind, region, headline, body, why, sources, badge)
MAINS = [
    (1, "vote", "THE GAMBIA \u00b7 ELECTION",
     "Gambians vote as Barrow seeks a third term",
     "1.15m voters choose among seven candidates, led by President Adama Barrow, UDP veteran Ousainou Darboe and Talib Bensouda.",
     "Only the second vote since Yahya Jammeh's 2017 ouster, testing West African term-limit norms.",
     "IEC \u00b7 Reuters \u00b7 AP", "TODAY"),
    (2, "power", "UKRAINE \u00b7 ENERGY & WAR",
     "Ukraine enforces all-day power cuts after grid strikes",
     "Ukrenergo runs round-the-clock hourly outages across most regions; Zaporizhzhia NPP sits on diesel for a 28th blackout.",
     "Winter strain deepens as nuclear cooling safety relies on emergency diesel.",
     "Ukrenergo \u00b7 IAEA \u00b7 Reuters", "OFFICIAL"),
    (3, "court", "UNITED STATES \u00b7 JUSTICE",
     "Fort Hood set for first military execution since 1961",
     "After the Supreme Court denied a final stay, ex-Maj. Nidal Hasan faces a firing squad at 1 p.m. CST for the 2009 shooting that killed 13.",
     "First US court-martial execution in 65 years and first military firing squad since WWII.",
     "SCOTUS \u00b7 AP \u00b7 Reuters", "OFFICIAL"),
    (4, "summit", "INDIA \u00b7 DIPLOMACY",
     "Putin and Modi sign deals in Delhi",
     "The 23rd summit yields a dozen pacts and a $100bn trade target by 2030.",
     "Delhi keeps its Russian lifeline despite US pressure.",
     "Reuters \u00b7 ANI", "CONFIRMED"),
    (5, "plane", "INDIA \u00b7 AVIATION",
     "SpiceJet halts scheduled flights for six days",
     "Cash-strapped carrier suspends commercial schedules 5-10 Dec; charters keep flying.",
     "India's budget airline grounds itself to regroup.",
     "PTI \u00b7 The Hindu", "OFFICIAL"),
    (6, "forum", "QATAR \u00b7 DIPLOMACY",
     "24th Doha Forum opens on 'Global Trust'",
     "UN chief Guterres and 6,750 delegates from 126 nations open two days of talks.",
     "Gulf diplomacy takes centre stage as the US-Iran standoff rattles the region.",
     "QNA \u00b7 Gulf Times", "OFFICIAL"),
    (7, "bitcoin", "MARKETS \u00b7 CRYPTO",
     "Bitcoin crashes below $50,000",
     "The coin fell to about $41,500 overnight into Saturday, down 17% in a day.",
     "AI-quantum fears turn crypto's worst week into a rout.",
     "CoinGecko \u00b7 CoinGlass", "CONFIRMED"),
    (8, "rally", "VENEZUELA \u00b7 POLITICS",
     "Gonzalez & Machado rally at Coromoto",
     "Back from exile, Gonzalez joins Machado at Guanare's pilgrimage.",
     "The opposition's first big show of strength since his return.",
     "AP \u00b7 EFE", "TODAY"),
    (9, "rome", "ITALY \u00b7 EUROPE",
     "Meloni gives keynote at Rome Atreju rally",
     "The Italian PM opens her party's Atreju festival at the Circus Maximus.",
     "Europe's right shows unity before key ballots next year.",
     "Guardian \u00b7 Reuters", "TODAY"),
    (10, "heat", "AUSTRALIA \u00b7 WEATHER",
     "Sydney's 40\u00b0C heatwave breaks",
     "A cool change arrives Saturday after a 41.7\u00b0C peak; fire bans stay in place.",
     "The first big heatwave tests the fire season early.",
     "BoM \u00b7 RFS \u00b7 Guardian", "OFFICIAL"),
    (11, "football", "EUROPE \u00b7 FOOTBALL",
     "16 UEFA sides play 2027 WWC deciders",
     "Round 2 second legs settle Europe's final direct Brazil 2027 berths.",
     "Seven World Cup places ride on one Saturday.",
     "UEFA \u00b7 AFP", "TODAY"),
    (12, "strike", "BOLIVIA \u00b7 UNREST",
     "Diesel-subsidy strike hits day six",
     "Transport unions keep highway blockades in Santa Cruz and Potosi.",
     "Fuel prices test the new government's grip.",
     "Reuters \u00b7 AP", "CONFIRMED"),
]

# (region, text, sources, badge or "")
BRIEFS = [
    ("UKRAINE \u00b7 WAR", "Kyiv: plant hit in Stavropol", "Ukraine General Staff", "CLAIM"),
    ("MIDDLE EAST \u00b7 DIPLOMACY", "UAE hosts Greece's PM", "Reuters", "TODAY"),
    ("SWITZERLAND \u00b7 CHESS", "Sindarov leads Gukesh 5\u00bd-3\u00bd", "FIDE", "TODAY"),
    ("UK \u00b7 SPORT", "Chelsea host Liverpool, 12:30 GMT", "TNT Sports", "TODAY"),
    ("WORLD \u00b7 CHILDREN", "8 Ukrainian children due home", "WaPo", "TODAY"),
    ("UKRAINE \u00b7 DIPLOMACY", "Sybiha: \u201creal peace, not appeasement\u201d", "RSOE", ""),
    ("GERMANY \u00b7 DEFENCE", "Five Eurofighters, 150 troops to Poland", "RSOE", ""),
    ("PHILIPPINES \u00b7 POLITICS", "Duterte defence rests; verdict 17 Dec", "MCT", ""),
    ("ISRAEL \u00b7 POLITICS", "Eisenkot nears forming a government", "AFP", ""),
    ("WORLD \u00b7 OBSERVANCE", "Soil Day, Volunteer Day today", "UN", "TODAY"),
    ("FAITH", "Hanukkah: second candle lit at sundown", "Calendar", "TODAY"),
    ("US \u00b7 NBA", "NBA Cup QFs: Pistons-Celtics", "NBA", "TODAY"),
    ("JAPAN \u00b7 JUDO", "Keldiyorova beats Abe for Tokyo -52kg gold", "IJF", ""),
    ("UKRAINE \u00b7 WAR", "Army denies Dobropillia loss", "RSOE", "CLAIM"),
    ("RUSSIA \u00b7 WAR", "Moscow claims Ukraine strikes", "RSOE", "CLAIM"),
    ("SOMALIA \u00b7 DIPLOMACY", "Somalia's president flies to Doha Forum", "Horn Life", ""),
    ("US \u00b7 SPACE", "Falcon 9 NROL-132 launches 19:48 UTC", "SpaceX", "TODAY"),
    ("WORLD \u00b7 ECONOMY", "Banga joins Doha Forum talks", "Gulf Times", "TODAY"),
]

LEFT_OUT = ("Bolton jailed 6 months (4 Dec) \u00b7 US F-16 down off Iran (4 Dec) \u00b7 "
            "Kyiv hit again Friday evening, 2 killed (4 Dec) \u00b7 Papua toll 64 (4 Dec) \u00b7 "
            "Sarov blast, 5 dead (4 Dec) \u00b7 US payrolls -6,000 (released 4 Dec) \u00b7 "
            "RBI hikes repo to 6.00% (4 Dec) \u00b7 Chess Game 9 draw (4 Dec) \u00b7 "
            "Mauritania boat capsized, 100+ dead (1 Dec) \u00b7 Beirut grenade wounds soldiers (4 Dec) \u00b7 "
            "KZN gales topple lighthouse (4 Dec) \u00b7 Cuba leaflet plane (4 Dec)")

# (num, lat, lon) for the WHERE IT HAPPENED pins, matching MAINS order
PINS = [(1, 13.4, -16.6), (2, 49.0, 32.0), (3, 31.1, -97.8), (4, 28.6, 77.2),
        (5, 19.1, 72.9), (6, 25.3, 51.5), (7, 40.7, -74.0), (8, 9.0, -69.7),
        (9, 41.9, 12.5), (10, -33.9, 151.2), (11, 51.5, -0.3), (12, -17.8, -63.2)]

# ---------------------------------------------------------------- scenes
def scene(d, kind, x, y, w, h):
    """Flat editorial illustration for one card, drawn with primitives."""
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    cx, cy = x + w // 2, y + h // 2
    if kind == "vote":
        d.rectangle([x, y + h - 26, x + w, y + h], fill=(120, 150, 90))
        # ballot box: body bottom clamped so the box stays inside short boxes
        d.rectangle([x + w // 2 - 34, y + 22, x + w // 2 + 34, y + max(h - 26, 28)],
                    fill=(240, 236, 220), outline=NAVY, width=2)
        d.rectangle([x + w // 2 - 40, y + 16, x + w // 2 + 40, y + 26], fill=NAVY)
        d.rectangle([x + w // 2 - 8, y + 18, x + w // 2 + 8, y + 24], fill=(255, 255, 255))
        for i, c in enumerate([(179, 39, 30), (38, 84, 160), (31, 122, 63),
                               (201, 162, 39), (120, 60, 140)]):
            d.ellipse([x + 34 + i * 18, y + h - 20, x + 46 + i * 18, y + h - 8], fill=c)
    elif kind == "power":
        d.rectangle([x, y, x + w, y + h], fill=(38, 44, 66))
        for i in range(5):
            d.rectangle([x + 12 + i * 16, y + h - 34, x + 20 + i * 16, y + h - 14],
                        fill=(52, 58, 84))
        d.polygon([(cx + 26, y + 12), (cx + 6, y + h // 2 + 8), (cx + 18, y + h // 2 + 8),
                   (cx + 2, y + h - 16), (cx + 30, y + h // 2 - 2), (cx + 18, y + h // 2 - 2)],
                  fill=GOLD)
        d.line([x + 6, y + 18, x + w - 6, y + 18], fill=(120, 130, 160), width=2)
        d.line([x + 6, y + 18, cx - 30, y + min(44, h - 2)], fill=(120, 130, 160), width=2)
        d.line([x + w - 6, y + 18, cx + 30, y + min(44, h - 2)], fill=(120, 130, 160), width=2)
    elif kind == "court":
        d.rectangle([x, y, x + w, y + h], fill=(232, 200, 140))
        d.ellipse([x + w - 44, y + 8, x + w - 12, y + min(40, h - 4)], fill=(245, 170, 60))
        d.rectangle([x + 14, y + max(2, h - 46), x + w - 14, y + h - 14],
                    fill=(250, 246, 232))
        if h >= 68:
            d.polygon([(x + 8, y + h - 46), (x + w - 8, y + h - 46), (cx, y + h - 66)],
                      fill=(180, 60, 50))
        for i in range(4):
            px = x + 24 + i * (w - 48) // 3
            d.rectangle([px - 4, y + max(2, h - 44), px + 4, y + h - 16],
                        fill=(120, 100, 70))
        ft = min(40, h - 30)
        d.rectangle([x + w - 30, y + ft, x + w - 26, y + h - 8], fill=(90, 60, 40))
        d.rectangle([x + w - 44, y + ft, x + w - 12, y + min(ft + 14, h - 4)],
                    fill=(179, 39, 30))
        d.rectangle([x + w - 44, y + min(ft + 14, h - 4), x + w - 12,
                     y + min(ft + 28, h - 4)], fill=(255, 255, 255))
    elif kind == "summit":
        d.rectangle([x, y, x + w, y + h], fill=(240, 214, 160))
        d.ellipse([x + w - 40, y + 10, x + w - 10, y + min(40, h - 4)], fill=(245, 180, 70))
        d.rectangle([x + 16, y + h - 28, x + w - 16, y + h - 8], fill=(196, 120, 60))
        d.polygon([(x + 16, y + h - 28), (x + w - 16, y + h - 28), (cx, y + max(4, h - 40))],
                  fill=(150, 80, 40))
        d.rectangle([x + 22, y + 8, x + 26, y + max(10, h - 28)], fill=(80, 60, 40))
        d.polygon([(x + 26, y + 8), (x + 52, y + 14), (x + 26, y + 20)], fill=(255, 140, 40))
        d.rectangle([x + w - 30, y + 8, x + w - 26, y + max(10, h - 28)], fill=(80, 60, 40))
        d.polygon([(x + w - 26, y + 8), (x + w - 52, y + 14), (x + w - 26, y + 20)],
                  fill=(38, 84, 160))
    elif kind == "plane":
        d.rectangle([x, y, x + w, y + h], fill=(186, 214, 228))
        d.ellipse([x + 12, y + 12, x + 34, y + 34], fill=(255, 255, 255))
        d.polygon([(x + 18, cy - 4), (x + w - 30, cy - 12), (x + w - 14, cy),
                   (x + w - 30, cy + 12), (x + 18, cy + 4)], fill=(250, 250, 250))
        # wing span clamped to the box height so the wings never leave the box
        wt = min(30, h // 2 - 6)
        d.polygon([(cx - 6, cy - 4), (cx + 10, cy - wt), (cx + 20, cy - wt),
                   (cx + 12, cy - 2)], fill=(220, 220, 220))
        d.polygon([(cx - 6, cy + 4), (cx + 10, cy + wt), (cx + 20, cy + wt),
                   (cx + 12, cy + 2)], fill=(220, 220, 220))
        for i in range(4):
            d.rectangle([x + 34 + i * 12, cy - 2, x + 40 + i * 12, cy + 2], fill=NAVY)
        ct = max(2, h - 46)
        d.ellipse([x + w - 52, y + ct, x + w - 8, y + h - 6], fill=RED)
        d.line([x + w - 44, y + max(ct + 6, h - 38), x + w - 16, y + h - 14],
               fill=(255, 255, 255), width=4)
        d.line([x + w - 44, y + h - 14, x + w - 16, y + max(ct + 6, h - 38)],
               fill=(255, 255, 255), width=4)
    elif kind == "forum":
        d.rectangle([x, y, x + w, y + h], fill=(30, 48, 84))
        d.ellipse([x + w - 42, y + 6, x + w - 12, y + 30], fill=(240, 220, 160))
        for i, bh in enumerate([26, 36, 30, 42, 32]):
            bh = min(bh, h - 22)
            bx = x + 10 + i * (w - 20) // 5
            bw = (w - 20) // 5 - 6
            d.rectangle([bx, y + h - 14 - bh, bx + bw, y + h - 14], fill=(70, 92, 132))
            for wy in range(2):
                d.rectangle([bx + 3, y + h - 22 - wy * 10, bx + bw - 3, y + h - 17 - wy * 10],
                            fill=(240, 200, 90))
        d.rectangle([x, y + h - 14, x + w, y + h], fill=(201, 162, 39))
    elif kind == "bitcoin":
        d.rectangle([x, y, x + w, y + h], fill=(24, 24, 30))
        r = min(24, (h - 22) // 2)
        d.ellipse([cx - r, y + 8, cx + r, y + 8 + 2 * r], fill=(240, 170, 40))
        d.text((cx - 8, y + 8 + r - 13), "B", font=font(F_SANS_B, 22), fill=(24, 24, 30))
        base = y + h - 6
        # chart rise clamped so the first point never leaves the top of the box
        o1 = min(34, h - 12)
        o2 = min(20, h - 12)
        o3 = min(26, h - 12)
        pts = [(x + 10, base - o1), (x + w // 3, base - o2), (x + 2 * w // 3, base - o3),
               (x + w - 12, base - 8)]
        d.line(pts, fill=RED, width=4, joint="curve")
        d.polygon([(x + w - 12, base - 8), (x + w - 24, base - 10), (x + w - 14, base + 2)],
                  fill=RED)
    elif kind == "rally":
        d.rectangle([x, y, x + w, y + h], fill=(238, 226, 200))
        top = y + 6
        bot = y + h - 12
        d.rectangle([cx - 26, top, cx + 26, bot], fill=(250, 246, 232),
                    outline=(150, 110, 70), width=2)
        d.polygon([(cx - 30, top + 2), (cx + 30, top + 2), (cx, y + 1)], fill=(179, 39, 30))
        d.rectangle([cx - 3, y + 2, cx + 3, y + 9], fill=GOLD)
        d.rectangle([cx - 8, top + 14, cx + 8, bot], fill=(120, 90, 60))
        for i, c in enumerate([(179, 39, 30), (38, 84, 160), (31, 122, 63), (201, 162, 39),
                               (120, 60, 140), (220, 120, 40)]):
            px = x + 12 + i * 16
            d.ellipse([px, y + h - 11, px + 12, y + h - 3], fill=c)
    elif kind == "rome":
        d.rectangle([x, y, x + w, y + h], fill=(244, 214, 150))
        d.ellipse([x + 12, y + 10, x + 40, y + min(38, h - 2)], fill=(245, 180, 70))
        d.rectangle([x + 16, y + max(2, h - 44), x + w - 16, y + h - 14],
                    fill=(196, 140, 80))
        for i in range(4):
            ax = x + 24 + i * (w - 48) // 4
            d.ellipse([ax, y + max(2, h - 40), ax + 14, y + h - 26], fill=(120, 80, 40))
        # roof band only fits when the box is tall enough to hold it above
        # the building; on short boxes the building top already sits at y+2
        if h >= 54:
            d.rectangle([x + 16, y + h - 52, x + w - 16, y + h - 44], fill=(150, 100, 55))
        d.rectangle([x + w - 34, y + 12, x + w - 30, y + h - 20], fill=(90, 60, 40))
        d.polygon([(x + w - 30, y + 12), (x + w - 56, y + 19), (x + w - 30, y + 26)],
                  fill=(31, 122, 63))
    elif kind == "heat":
        d.rectangle([x, y, x + w, y + h], fill=(250, 200, 120))
        # sun centre + ray length clamped to the box height
        scy = min(23, h // 2)
        d.ellipse([x + 10, y + scy - 17, x + 44, y + scy + 17], fill=(240, 120, 30))
        rr = min(25, scy, h - scy)
        ri = min(20, rr - 2)
        for i in range(8):
            import math
            a = i * 3.14159 / 4
            d.line([x + 27 + ri * math.cos(a), y + scy + ri * math.sin(a),
                    x + 27 + rr * math.cos(a), y + scy + rr * math.sin(a)],
                   fill=(240, 120, 30), width=3)
        d.rounded_rectangle([x + w - 34, y + 8, x + w - 18, y + h - 10], radius=6,
                            fill=(255, 255, 255), outline=RED, width=2)
        d.rectangle([x + w - 30, y + 20, x + w - 22, y + h - 16], fill=RED)
        d.ellipse([x + w - 36, y + h - 24, x + w - 16, y + h - 6], fill=RED)
    elif kind == "football":
        d.rectangle([x, y, x + w, y + h], fill=(46, 140, 70))
        d.rectangle([x, y + h - 12, x + w, y + h], fill=(34, 110, 54))
        d.line([x, cy, x + w, cy], fill=(255, 255, 255), width=2)
        d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=None, outline=(255, 255, 255),
                  width=2)
        by = y + max(16, h // 3)
        d.ellipse([cx - 11, by - 11, cx + 11, by + 11], fill=(255, 255, 255),
                  outline=INK, width=2)
        d.polygon([(cx - 4, by - 7), (cx + 2, by - 9), (cx + 5, by - 3),
                   (cx - 1, by + 2)], fill=INK)
        d.rectangle([x + 8, y + 6, x + 24, y + 24], fill=None, outline=(255, 255, 255), width=2)
        d.rectangle([x + w - 24, y + 6, x + w - 8, y + 24], fill=None,
                    outline=(255, 255, 255), width=2)
    elif kind == "strike":
        d.rectangle([x, y, x + w, y + h], fill=(228, 220, 200))
        d.rectangle([x + 10, y + 12, x + w - 10, y + h - 16], fill=(38, 84, 160))
        for i in range(4):
            wx = x + 18 + i * (w - 36) // 4
            d.rectangle([wx, y + 18, wx + (w - 36) // 4 - 8, y + 30], fill=(180, 220, 240))
        d.ellipse([x + 24, y + h - 16, x + 40, y + h - 4], fill=INK)
        d.ellipse([x + w - 40, y + h - 16, x + w - 24, y + h - 4], fill=INK)
        for i in range(6):
            bx = x + 8 + i * 14
            d.polygon([(bx, y + h - 10), (bx + 7, y + h - 10), (bx + 14, y + h - 2),
                       (bx + 7, y + h - 2)], fill=(240, 200, 40) if i % 2 == 0 else INK)
    d.rectangle([x, y, x + w, y + h], outline=(180, 170, 150), width=1)


# ---------------------------------------------------------------- map
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-120, 71), (-95, 69), (-82, 66), (-76, 62), (-65, 60),
     (-60, 52), (-55, 47), (-70, 44), (-75, 38), (-80, 32), (-84, 30), (-90, 29),
     (-97, 26), (-105, 22), (-110, 24), (-117, 33), (-125, 40), (-124, 48),
     (-135, 58), (-155, 58), (-165, 60)],
    # South America
    [(-79, 9), (-72, 11), (-62, 10), (-52, 5), (-50, 0), (-44, -3), (-35, -8),
     (-40, -20), (-48, -28), (-58, -38), (-65, -45), (-68, -52), (-73, -50),
     (-73, -37), (-70, -20), (-77, -12), (-81, -6), (-80, 1)],
    # Africa
    [(-17, 15), (-16, 21), (-10, 30), (-6, 35), (10, 37), (20, 33), (32, 31),
     (35, 28), (39, 21), (43, 12), (51, 11), (46, 4), (41, -2), (40, -12),
     (36, -20), (32, -29), (26, -34), (19, -35), (15, -27), (12, -18), (9, -1),
     (9, 4), (-8, 5), (-13, 8)],
    # Europe
    [(-10, 37), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (-1, 50), (2, 51), (4, 53),
     (8, 55), (8, 57), (12, 56), (18, 56), (21, 55), (24, 59), (28, 60), (30, 62),
     (30, 70), (40, 68), (44, 68), (50, 69), (55, 68), (60, 69), (68, 73), (70, 72),
     (60, 69), (50, 60), (48, 55), (40, 48), (38, 46), (30, 46), (28, 44), (23, 40),
     (20, 40), (15, 38), (12, 44), (8, 44), (3, 42), (0, 39)],
    # Asia
    [(-10, 37), (10, 37), (20, 36), (26, 38), (30, 36), (36, 36), (36, 42), (40, 42),
     (42, 46), (46, 46), (50, 42), (50, 46), (55, 51), (60, 55), (65, 60), (70, 66),
     (70, 72), (80, 73), (90, 75), (100, 77), (110, 74), (120, 73), (130, 72),
     (140, 72), (150, 70), (160, 69), (170, 67), (178, 65), (170, 60), (162, 56),
     (156, 51), (142, 50), (140, 40), (135, 35), (130, 33), (127, 35), (122, 38),
     (120, 32), (122, 28), (118, 25), (110, 20), (108, 12), (105, 9), (100, 7),
     (98, 10), (95, 16), (92, 21), (89, 22), (86, 20), (80, 15), (77, 8), (73, 16),
     (70, 22), (66, 25), (61, 25), (57, 26), (52, 26), (50, 29), (48, 30), (44, 29),
     (42, 31), (39, 30), (36, 30), (32, 29), (30, 31), (26, 36)],
    # Australia
    [(114, -22), (114, -32), (118, -35), (124, -33), (130, -32), (136, -35),
     (140, -38), (146, -39), (150, -37), (153, -27), (153, -20), (146, -19),
     (142, -11), (136, -12), (132, -11), (126, -14), (122, -17), (118, -20)],
]


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SEA)
    def px(lon, lat):
        mx = x + (lon + 170) / 360.0 * w
        my = y + (75 - lat) / 135.0 * h
        return (mx, my)
    for poly in CONTINENTS:
        d.polygon([px(lon, lat) for lon, lat in poly], fill=LAND,
                  outline=(180, 160, 120))
    for num, lat, lon in PINS:
        px_, py_ = px(lon, lat)
        d.ellipse([px_ - 8, py_ - 8, px_ + 8, py_ + 8], fill=RED, outline=(255, 255, 255),
                  width=1)
        d.text((px_ - 2.5 if num < 10 else px_ - 5, py_ - 5.5), str(num),
               font=font(F_SANS_B, 9), fill=(255, 255, 255))

# ---------------------------------------------------------------- cards
def draw_card(d, x, y, w, h, num, kind, region, headline, body, why, sources, badge_label,
              hero=False):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=LINE, width=1)
    illo_h = 76 if hero else (46 if w > 200 else 36)
    scene(d, kind, x + 1, y + 1, w - 2, illo_h)
    # number disc overlapping the illustration
    d.ellipse([x + 6, y + illo_h - 12, x + 26, y + illo_h + 8], fill=RED,
              outline=(255, 255, 255), width=2)
    ns = str(num)
    f_num = font(F_SANS_B, 11)
    d.text((x + 16 - d.textlength(ns, font=f_num) / 2, y + illo_h - 9), ns,
           font=f_num, fill=(255, 255, 255))
    cy = y + illo_h + 4
    f_tag = font(F_SANS_B, 9 if w > 200 else 8)
    d.text((x + 30, cy), region, font=f_tag, fill=RED)
    cy += 13 if w > 200 else 12
    f_head = font(F_SERIF_B, 17 if hero else (14 if w > 200 else 12))
    head_lh = 19 if hero else (16 if w > 200 else 14)
    hl = fit_lines(d, headline, f_head, w - 12, 2)
    for ln in hl:
        d.text((x + 6, cy), ln, font=f_head, fill=INK)
        cy += head_lh
    # WHY IT MATTERS box pinned to the bottom; body fills the gap above it
    why_h = 22 if hero else 20
    wy = y + h - why_h - 15
    f_body = font(F_SANS, 11 if hero else (10 if w > 200 else 9))
    body_lh = 13 if hero else (12 if w > 200 else 11)
    avail = max(1, (wy - cy - 2) // body_lh)
    bl = fit_lines(d, body, f_body, w - 12, avail)
    for ln in bl:
        d.text((x + 6, cy), ln, font=f_body, fill=(52, 48, 42))
        cy += body_lh
    d.rectangle([x + 6, wy, x + w - 6, wy + why_h], fill=(250, 238, 226))
    d.rectangle([x + 6, wy, x + 9, wy + why_h], fill=RED)
    f_why = font(F_SANS, 9 if hero else 8)
    wl = fit_lines(d, "WHY IT MATTERS \u2014 " + why, f_why, w - 24, 2)
    wcy = wy + 2
    for ln in wl:
        d.text((x + 12, wcy), ln, font=f_why, fill=(90, 30, 20))
        wcy += 11 if hero else 10
    # source line + badge (badge width measured, right-aligned)
    f_src = font(F_SANS, 8)
    bw = badge_w(d, badge_label)
    d.text((x + 6, y + h - 13), sources, font=f_src, fill=MUTED)
    badge(d, x + w - 6 - bw, y + h - 15, badge_label, BADGE_FILL[badge_label])
    return


# ---------------------------------------------------------------- page
def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # --- top bar
    d.rectangle([0, 0, W, 24], fill=NAVY)
    d.text((12, 5), "THE WORLD IN ONE DAY", font=font(F_SANS_B, 11), fill=GOLD)
    right = "30 SOURCED STORIES \u00b7 6 CONTINENTS \u00b7 ALL 5 DEC 2026 \u00b7 UTC"
    d.text((W - 12 - d.textlength(right, font=font(F_SANS_B, 11)), 5), right,
           font=font(F_SANS_B, 11), fill=(230, 225, 205))
    # --- masthead
    title = "Saturday 5 December 2026"
    tf = font(F_SERIF_B, 46)
    d.text(((W - d.textlength(title, font=tf)) / 2, 28), title, font=tf, fill=NAVY)
    sub = ("Gambia votes \u00b7 Ukraine cuts power all day \u00b7 Fort Hood execution set \u00b7 "
           "Putin\u2013Modi sign deals in Delhi \u2014 all dated 5 Dec")
    sf = font(F_SANS, 13)
    d.text(((W - d.textlength(sub, font=sf)) / 2, 84), sub, font=sf, fill=(70, 60, 45))
    d.line([12, 104, W - 12, 104], fill=NAVY, width=2)
    # --- timeline strip
    d.rectangle([12, 108, W - 12, 130], fill=(232, 222, 198))
    tx = 18
    d.text((tx, 113), "THE DAY IN UTC", font=font(F_SANS_B, 10), fill=NAVY)
    tx += d.textlength("THE DAY IN UTC", font=font(F_SANS_B, 10)) + 14
    seg = (W - 12 - tx - 6) / len(TIMELINE)
    for i, (t, label) in enumerate(TIMELINE):
        sx = tx + i * seg
        d.text((sx, 113), t, font=font(F_SANS_B, 10), fill=RED)
        d.text((sx + d.textlength(t, font=font(F_SANS_B, 10)) + 4, 113), label,
               font=font(F_SANS, 10), fill=INK)
    # --- stat strip
    sy, sh = 134, 50
    segw = (W - 24) / len(STATS)
    for i, (num, label) in enumerate(STATS):
        sx = 12 + i * segw
        d.line([sx, sy + 6, sx, sy + sh - 6], fill=LINE, width=1)
        nf = font(F_SERIF_B, 22)
        d.text((sx + 10, sy + 2), num, font=nf, fill=RED)
        lf = font(F_SANS, 9)
        ll = fit_lines(d, label, lf, segw - 20, 2)
        ly = sy + 28
        for ln in ll:
            d.text((sx + 10, ly), ln, font=lf, fill=MUTED)
            ly += 10
    d.line([12, 188, W - 12, 188], fill=NAVY, width=1)
    # --- hero row (3)
    y0, hh = 192, 214
    cw = (W - 24 - 16) / 3
    for i, m in enumerate(MAINS[:3]):
        draw_card(d, 12 + i * (cw + 8), y0, cw, hh, *m, hero=True)
    # --- second row (4)
    y0, hh = 410, 156
    cw = (W - 24 - 24) / 4
    for i, m in enumerate(MAINS[3:7]):
        draw_card(d, 12 + i * (cw + 8), y0, cw, hh, *m)
    # --- third row (5)
    y0, hh = 570, 142
    cw = (W - 24 - 32) / 5
    for i, m in enumerate(MAINS[7:12]):
        draw_card(d, 12 + i * (cw + 8), y0, cw, hh, *m)
    # --- map + briefs
    y0, hh = 716, 178
    d.rectangle([12, y0, 312, y0 + hh], fill=CARD, outline=LINE, width=1)
    d.text((18, y0 + 4), "WHERE IT HAPPENED", font=font(F_SANS_B, 10), fill=RED)
    d.text((312 - 18 - d.textlength("PINS 1-12", font=font(F_SANS_B, 9)), y0 + 5),
           "PINS 1-12", font=font(F_SANS_B, 9), fill=MUTED)
    draw_map(d, 14, y0 + 20, 296, 136)
    d.text((18, y0 + hh - 14), "All 6 continents mapped \u00b7 Pins match stories 1-12",
           font=font(F_SANS, 8), fill=MUTED)
    bx = 320
    d.rectangle([bx, y0, W - 12, y0 + hh], fill=CARD, outline=LINE, width=1)
    d.text((bx + 6, y0 + 4), "ALSO ON SATURDAY 5 DECEMBER \u2014 18 MORE",
           font=font(F_SANS_B, 10), fill=RED)
    d.text((W - 12 - 6 - d.textlength("ALL DATED 5 DEC \u00b7 SOURCED", font=font(F_SANS_B, 9)),
            y0 + 5), "ALL DATED 5 DEC \u00b7 SOURCED", font=font(F_SANS_B, 9), fill=MUTED)
    col_w = (W - 12 - bx - 12) / 2
    f_b = font(F_SANS, 9)
    f_br = font(F_SANS_B, 8)
    for i, (region, text, src, bdg) in enumerate(BRIEFS):
        col = i // 9
        row = i % 9
        cx = bx + 6 + col * col_w
        cy = y0 + 20 + row * 17
        d.text((cx, cy), f"{13 + i}.", font=f_br, fill=RED)
        d.text((cx + 20, cy), region + " \u2014 ", font=f_br, fill=NAVY)
        tw = d.textlength(region + " \u2014 ", font=f_br)
        bwid = (badge_w(d, bdg) + 4) if bdg else 0
        maxw = col_w - 26 - tw - bwid
        tl = fit_lines(d, text, f_b, maxw, 1)
        d.text((cx + 20 + tw, cy), tl[0] if tl else "", font=f_b, fill=INK)
        if bdg:
            badge(d, cx + col_w - 6 - badge_w(d, bdg), cy, bdg, BADGE_FILL[bdg])
    # --- date check strip
    y0 = 898
    d.rectangle([12, y0, W - 12, y0 + 68], fill=NAVY)
    d.text((18, y0 + 5), "DATE CHECK \u2014 NOT 5 DECEMBER, SO LEFT OUT:",
           font=font(F_SANS_B, 11), fill=GOLD)
    f_lo = font(F_SANS, 10)
    ll = fit_lines(d, LEFT_OUT, f_lo, W - 48, 3)
    ly = y0 + 22
    for ln in ll:
        d.text((18, ly), ln, font=f_lo, fill=(235, 230, 215))
        ly += 13
    # --- footer legend
    y0 = 970
    d.text((12, y0 + 4),
           "CONFIRMED = 2+ outlets \u00b7 OFFICIAL = court / agency / data \u00b7 "
           "TODAY = set for 5 Dec \u00b7 CLAIM = unverified",
           font=font(F_SANS_B, 10), fill=NAVY)
    d.text((12, y0 + 20),
           "All 30 items happened or were first reported on Sat 5 Dec 2026 (any time zone). "
           "Scenes are original editorial vector art, not photos.",
           font=font(F_SANS, 9), fill=MUTED)
    d.text((12, y0 + 34),
           "Sources named on every main story. Times UTC unless marked CT / GMT / CET.",
           font=font(F_SANS, 9), fill=MUTED)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT, "PNG", optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    render()
