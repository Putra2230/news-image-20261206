#!/usr/bin/env python3
"""news-image-20261206 v3 — poster renderer (build-time).

Own broadsheet identity: deep teal + cream paper + coral + mustard.
Keeps the winning structure of the rank-1 poster (dense 60 stories,
numbered illustrated cards, big-numbers strip, UTC timeline, ALSO
list, world map, date-check footer, source + status pills) but with
a different palette, masthead, asymmetric 2/5/6 card grid, duotone
geometric art, and a flipped bottom band (list left, map right).

Draws one 1024x1024 PNG next to this file. Deterministic: Pillow
only, no network, no clock, no randomness — two runs write
identical bytes.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# --- palette: broadsheet teal + cream + coral + mustard (own identity,
# deliberately NOT the winner's dark navy + gold)
TEAL_D = (13, 74, 66)
TEAL = (23, 110, 96)
TEAL_LT = (178, 205, 196)
TEAL_PALE = (226, 238, 233)
SEA = (16, 58, 54)
CREAM = (250, 246, 236)
CREAM_LT = (235, 242, 238)
CARD_BG = (255, 253, 248)
CORAL = (214, 69, 55)
MUSTARD = (232, 178, 60)
INK = (28, 34, 32)
GREY = (110, 118, 112)
CARD_LINE = (205, 214, 208)
BLUE = (31, 93, 158)
OCHRE = (176, 110, 18)
PURPLE = (146, 84, 150)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def serif(s):
    return font("DejaVuSerif-Bold.ttf", s)


def serif_r(s):
    return font("DejaVuSerif.ttf", s)


def sans(s):
    return font("DejaVuSans.ttf", s)


def sansb(s):
    return font("DejaVuSans-Bold.ttf", s)


# ------------------------------------------------------------------- data
# (big number, caption line 1, caption line 2, story no)
NUMBERS = [
    ("8", "hostages dead at", "Reko Diq", 1),
    ("12", "killed in strikes", "on Ukraine", 4),
    ("62", "dead in Papua,", "Indonesia", 12),
    ("200", "dead at sea off", "Senegal", 8),
    ("1.5m", "accounts deleted", "in Australia", 30),
    ("$46,443", "Bitcoin", "+8.1%", 3),
]

TIMELINE = [
    ("08:00", "Gambia polls open"),
    ("13:00", "Abu Dhabi GP lights out"),
    ("17:00", "Gambia polls close"),
    ("19:17", "Hasan pronounced dead"),
]

# (num, art, badge, loc, cat, headline, deck, why, src, pill)
CARDS = [
    (1, "mine", "8 HOSTAGES DEAD", "REKO DIQ · BALOCHISTAN",
     "PAKISTAN · ATTACK",
     "Eight hostages killed in attack on Reko Diq mine",
     "One Australian, two South Africans, five Pakistanis dead. Barrick halts work.",
     "Pakistan's flagship mining project.", "AP · Reuters", "CONFIRMED"),
    (2, "tankers", "5 TANKERS ABLAZE", "STRAIT OF HORMUZ", "IRAN · HORMUZ",
     "Five tankers on fire in the Strait of Hormuz",
     "Tehran claims five tankers ablaze; the US says a jet downed Friday's F-16.",
     "Oil's chokepoint in the crosshairs.", "Reuters · AFP", "CLAIM"),
    (3, "chart", "+8.1%", "CRYPTO · MARKETS", "MARKETS · CRYPTO",
     "Bitcoin rebounds to $46,443 after $40,800 low",
     "Up 8.1% after Saturday's crash to its weakest since January 2024.",
     "", "CoinGecko · Bloomberg", "CONFIRMED"),
    (4, "dam", "12 KILLED", "KYIV · KANIV", "UKRAINE · WAR",
     "Russian strikes kill 12 across Ukraine",
     "Missiles hit Kyiv and the Kaniv dam; 25 shot down.",
     "", "Reuters · Al Jazeera · Kyiv Post", "CONFIRMED"),
    (5, "fort", "FIRST SINCE 1961", "FORT HOOD · TEXAS",
     "UNITED STATES · JUSTICE",
     "Fort Hood gunman executed",
     "Hasan, who killed 13 in 2009, died at 19:17 UTC.",
     "", "US Army · AP · Al Jazeera", "OFFICIAL"),
    (6, "capitol", "50 YEARS", "WASHINGTON · DC", "UNITED STATES · POLITICS",
     "Schumer to retire in 2028 after 50 years",
     "A Senate career spanning almost five decades ends.",
     "", "AP · NYT", "REPORTED"),
    (7, "ballot", "MARBLE VOTE", "BANJUL · THE GAMBIA",
     "THE GAMBIA · ELECTION",
     "Gambians vote with marbles",
     "Barrow seeks a third term; results due Sunday.",
     "", "Al Jazeera · AP", "CONFIRMED"),
    (8, "sea", "200 DEAD", "BARGNY · SENEGAL", "SENEGAL · TRAGEDY",
     "Bargny sea tragedy: about 200 dead",
     "President visits families after 200 die at sea.",
     "", "AP · AFP", "CONFIRMED"),
    (9, "city", "CHIEF KILLED", "GAZA", "ISRAEL · WAR",
     "Israel says it killed Hamas chief",
     "Sabih killed in Gaza, Israel says; talks go on.",
     "", "AP · Reuters", "REPORTED"),
    (10, "tower", "RIYADH THREAT", "RIYADH", "SAUDI ARABIA · YEMEN",
     "Houthis threaten Riyadh",
     "Al-Faisaliah tower and Aramco HQ threatened.",
     "", "Reuters · AFP", "CLAIM"),
    (11, "space", "2BN STARS", "SPACE · ESA", "SPACE · SCIENCE",
     "Gaia releases 2-billion-star map",
     "Final catalogue of two billion stars published.",
     "", "ESA · AP", "OFFICIAL"),
    (12, "papua", "62 DEAD", "PAPUA · INDONESIA", "INDONESIA · DISASTER",
     "Papua death toll rises to 62",
     "Rescue teams reach remote villages as toll climbs.",
     "", "AP · Reuters", "REPORTED"),
    (13, "f1", "POLE", "ABU DHABI · F1", "ABU DHABI · F1",
     "Hadjar takes his first F1 pole",
     "Red Bull driver beats Antonelli for the finale.",
     "", "RACER · RaceFans", "CONFIRMED"),
]

# The other 47 stories, one line each. (number, headline, source)
ALSO = [
    (14, "Eisenkot faces deadline to form Israel govt", "AP"),
    (15, "Hezbollah defends itself; Beirut road blocked", "Reuters"),
    (16, "Iran hints at nuclear doctrine shift", "Al Jazeera"),
    (17, "MI6 chief: wars merging; AI a 'catastrophic' risk", "Guardian"),
    (18, "Russian strikes hit Kyiv shopping centre; 3 killed", "Reuters"),
    (19, "France halves tourist visas for Russians in 2027", "AP"),
    (20, "UK weighs backing Poland on downing Russian missiles", "Reuters"),
    (21, "CIA chief: Russia won't end Ukraine war this winter", "AP"),
    (22, "Lavrov: Moscow will 'never' accept Ukraine in NATO", "Reuters"),
    (23, "Lecornu to hold press conference on 2027 budget", "AP"),
    (24, "French tugboat strike blocks major ports", "Reuters"),
    (25, "Mercosur concerned over EU trade measures", "AP"),
    (26, "UK heating oil near £485 for 500 litres", "BBC"),
    (27, "European automakers in 'existential crisis'", "Reuters"),
    (28, "Ex-police chief De Gennaro dies by suicide", "AP"),
    (29, "Surfer killed by shark in New South Wales", "AP"),
    (30, "1.5m accounts deleted in first year of under-16s ban", "AP"),
    (31, "45 degrees in South Australia; fire in Tungkillo", "AP"),
    (32, "Ecuador floods kill 1, leave 3 missing", "AP"),
    (33, "Market building collapse in East Java kills 3", "AP"),
    (34, "Sri Lanka police arrest 120 in online-scam sweep", "AP"),
    (35, "MH370 search operations resume, families say", "Reuters"),
    (36, "Electric cars pass 5% of new car sales in Japan", "Nikkei"),
    (37, "Honda to promote Mahito Shikama to president", "Nikkei"),
    (38, "South Korea exports to reach $1,400bn in 2027", "Reuters"),
    (39, "Indonesia pitches investors $194bn of projects", "Reuters"),
    (40, "China fires water cannon at Philippine vessel", "AP"),
    (41, "New Zealand Labour wins second recount", "AP"),
    (42, "Man arrested at Bondi Beach during tribute", "AP"),
    (43, "DRC fighting nears Uvira, a year after peace deal", "Reuters"),
    (44, "Madagascar warrant for ex-president Rajoelina", "Reuters"),
    (45, "Machado's convoy stoned during pilgrimage", "AP"),
    (46, "$1.1bn left Argentine banks in October", "Reuters"),
    (47, "Three migrants dead in English Channel in two days", "AP"),
    (48, "Nature study: ethical risks of GenAI in farming", "Nature"),
    (49, "ICC witness: Duterte controlled Davao police", "AP"),
    (50, "El Nino weakening a key defence against warming", "AP"),
    (51, "Trump pardons jazz icon Billie Holiday posthumously", "AP"),
    (52, "US launches audit of H-1B and PERM visa programs", "Reuters"),
    (53, "Republicans reckon with midterm losses", "AP"),
    (54, "US aviation, power recover after telecom failure", "AP"),
    (55, "Texas chemical plant spewing carcinogens", "AP"),
    (56, "Chef dies after NYC subway attack; boy, 12, charged", "AP"),
    (57, "Nvidia delays results filing amid Taiwan probe", "Reuters"),
    (58, "Ryan Cornelius, 72, freed after 18 years in Dubai", "AP"),
    (59, "Fitch sees 12% hydrocarbon growth in Oman in 2027", "Reuters"),
    (60, "Azores flash floods injure five, displace dozens", "Reuters"),
]

PILL = {"CONFIRMED": TEAL, "OFFICIAL": BLUE,
        "REPORTED": OCHRE, "CLAIM": PURPLE}

LEADS = ["Reko Diq hostages killed", "Five tankers on fire in Hormuz",
         "Bitcoin rebounds to $46,443", "Gambia votes"]

FOOT_DATE = ("not 6 Dec, so left out: Greek govt cyberattack (2 Dec) · "
             "Myanmar ICJ protests (4 Dec) · Gaza storm floods (from 3 Dec) · "
             "Fujian tunnel fire (began 4 Dec)")
FOOT_CARRY = ("Reko Diq (stormed Fri, siege ended Sat) · Ukraine (barrage "
              "from Fri evening) · Gambia vote (Sat) · Hasan execution "
              "(Sat 19:17 UTC)")

assert len(CARDS) + len(ALSO) == 60, len(CARDS) + len(ALSO)


# ------------------------------------------------------------------ helpers
def wrap(d, text, fnt, max_w, max_lines=None):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    if max_lines and len(lines) > max_lines:
        lines = lines[:max_lines]
        last = lines[-1]
        if d.textlength(last + "...", font=fnt) > max_w:
            # prefer dropping the last word over cutting it mid-word
            cut = last.rstrip()
            sp = cut.rfind(" ")
            if sp > 0 and d.textlength(cut[:sp] + "...", font=fnt) <= max_w:
                last = cut[:sp]
            else:
                while last and d.textlength(last + "...", font=fnt) > max_w:
                    last = last[:-1]
        lines[-1] = last + "..."
    return lines


def txt(d, xy, s, fnt, fill=INK, anchor="la"):
    d.text(xy, s, font=fnt, fill=fill, anchor=anchor)


def star(d, cx, cy, r_out, r_in, n, fill):
    pts = []
    for i in range(2 * n):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi * i / n - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=fill)


def pill(d, x_right, y, label, color, size=9):
    f = sansb(size)
    w = d.textlength(label, font=f) + 12
    d.rounded_rectangle([x_right - w, y, x_right, y + 15], radius=7,
                        fill=CARD_BG, outline=color, width=1)
    txt(d, (x_right - w / 2, y + 7.5), label, f, color, "mm")
    return w


def num_pin(d, cx, cy, n, r=11):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=TEAL,
              outline=CREAM, width=2)
    txt(d, (cx, cy), str(n), sansb(12), CREAM, "mm")


def badge(d, x, y, label, size=9):
    f = sansb(size)
    w = d.textlength(label, font=f) + 12
    d.rectangle([x, y, x + w, y + 16], fill=CORAL)
    txt(d, (x + 6, y + 8), label, f, (255, 255, 255), "lm")
    return w


# ------------------------------------------- illustrations: duotone geometric
def art_mine(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=TEAL_D)
    d.ellipse([x + w - 56, y + 10, x + w - 12, y + 54], fill=MUSTARD)
    d.polygon([(x, y + h), (x + w * 0.32, y + h * 0.34), (x + w * 0.6, y + h)],
              fill=CREAM)
    d.polygon([(x + w * 0.44, y + h), (x + w * 0.74, y + h * 0.16),
               (x + w, y + h)], fill=TEAL_LT)
    d.line([(x + 16, y + h - 6), (x + 32, y + 16)], fill=CORAL, width=5)
    d.line([(x + 48, y + h - 6), (x + 32, y + 16)], fill=CORAL, width=5)
    d.line([(x + 21, y + h - 28), (x + 43, y + h - 28)], fill=CORAL, width=4)


def art_tankers(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SEA)
    for yy in (y + h * 0.58, y + h * 0.72, y + h * 0.86):
        d.line([(x + 6, yy), (x + w - 6, yy)], fill=TEAL_LT, width=3)
    d.polygon([(x + 12, y + h * 0.5), (x + 52, y + h * 0.5),
               (x + 32, y + h * 0.26)], fill=CORAL)
    d.polygon([(x + w - 58, y + h * 0.62), (x + w - 14, y + h * 0.62),
               (x + w - 36, y + h * 0.4)], fill=MUSTARD)
    d.ellipse([x + w * 0.44, y + h * 0.14, x + w * 0.44 + 10, y + h * 0.14 + 10],
              fill=MUSTARD)


def art_chart(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CREAM)
    for i in range(1, 4):
        gy = y + i * h / 4
        d.line([(x + 4, gy), (x + w - 4, gy)], fill=TEAL_LT, width=1)
    bw = w / 7
    for i, v in enumerate((0.25, 0.18, 0.3, 0.22, 0.4, 0.35, 0.62)):
        bx = x + 6 + i * bw
        d.rectangle([bx, y + h - 8 - v * h * 0.5, bx + bw * 0.55, y + h - 8],
                    fill=TEAL_LT)
    pts = [(x + 8, y + h * 0.62), (x + w * 0.3, y + h * 0.55),
           (x + w * 0.5, y + h * 0.58), (x + w * 0.7, y + h * 0.38),
           (x + w - 10, y + h * 0.2)]
    d.line(pts, fill=CORAL, width=4, joint="curve")
    d.ellipse([x + w - 16, y + h * 0.2 - 5, x + w - 6, y + h * 0.2 + 5],
              fill=MUSTARD, outline=CORAL, width=2)


def art_dam(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=TEAL)
    for i in range(4):
        bx = x + 8 + i * (w - 16) / 4
        d.rectangle([bx, y + h * 0.45, bx + (w - 16) / 4 - 4, y + h - 6],
                    fill=CREAM)
    star(d, x + w - 24, y + 22, 16, 7, 8, CORAL)


def art_fort(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CREAM)
    d.rectangle([x + w * 0.18, y + h * 0.42, x + w * 0.82, y + h - 6],
                fill=TEAL)
    d.rectangle([x + w * 0.32, y + h * 0.24, x + w * 0.68, y + h * 0.42],
                fill=TEAL_D)
    d.line([(x + w * 0.5, y + h * 0.08), (x + w * 0.5, y + h * 0.24)],
           fill=INK, width=3)
    d.polygon([(x + w * 0.5, y + h * 0.08), (x + w * 0.5, y + h * 0.2),
               (x + w * 0.68, y + h * 0.14)], fill=CORAL)
    d.ellipse([x + w * 0.44, y + h * 0.66, x + w * 0.56, y + h * 0.82],
              fill=MUSTARD)


def art_capitol(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=TEAL_D)
    d.ellipse([x + w - 52, y + 10, x + w - 16, y + 46], fill=MUSTARD)
    d.pieslice([x + w * 0.28, y + h * 0.22, x + w * 0.72, y + h * 0.62],
               180, 360, fill=CREAM)
    for i in range(4):
        cx = x + w * (0.3 + i * 0.13)
        d.rectangle([cx - 4, y + h * 0.6, cx + 4, y + h - 6], fill=CREAM)
    d.rectangle([x + w * 0.2, y + h - 10, x + w * 0.8, y + h - 6], fill=CREAM)


def art_ballot(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CREAM)
    cols = [TEAL, CORAL, MUSTARD, PURPLE, BLUE]
    for i, c in enumerate(cols):
        cx = x + w * (0.14 + i * 0.18)
        cy = y + h * 0.3
        d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=c,
                  outline=INK, width=1)
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=CREAM)
    d.rectangle([x + w * 0.3, y + h * 0.58, x + w * 0.7, y + h - 8],
                fill=TEAL)
    d.rectangle([x + w * 0.4, y + h * 0.58, x + w * 0.6, y + h * 0.66],
                fill=CREAM)


def art_sea(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=TEAL_D)
    d.ellipse([x + w - 50, y + 8, x + w - 18, y + 40], fill=MUSTARD)
    for yy in (y + h * 0.55, y + h * 0.72, y + h * 0.88):
        d.arc([x - 10, yy - 12, x + w * 0.5, yy + 12], 0, 180, fill=CREAM,
              width=3)
        d.arc([x + w * 0.5, yy - 12, x + w + 10, yy + 12], 0, 180,
              fill=TEAL_LT, width=3)
    d.polygon([(x + w * 0.3, y + h * 0.5), (x + w * 0.62, y + h * 0.5),
               (x + w * 0.46, y + h * 0.3)], fill=CORAL)


def art_city(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SEA)
    d.ellipse([x + w - 46, y + 8, x + w - 18, y + 36], fill=MUSTARD)
    for bx, bw, bh in ((0.08, 0.2, 0.55), (0.32, 0.24, 0.75),
                       (0.6, 0.18, 0.5), (0.8, 0.16, 0.62)):
        d.rectangle([x + w * bx, y + h - h * bh, x + w * (bx + bw), y + h - 4],
                    fill=CREAM)
        d.rectangle([x + w * bx + 5, y + h - h * bh + 8,
                     x + w * bx + 12, y + h - h * bh + 15], fill=CORAL)
        d.rectangle([x + w * bx + 5, y + h - h * bh + 22,
                     x + w * bx + 12, y + h - h * bh + 29], fill=TEAL)


def art_tower(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CREAM)
    d.polygon([(x + w * 0.38, y + h - 6), (x + w * 0.62, y + h - 6),
               (x + w * 0.56, y + h * 0.18), (x + w * 0.44, y + h * 0.18)],
              fill=TEAL)
    d.rectangle([x + w * 0.46, y + h * 0.1, x + w * 0.54, y + h * 0.18],
                fill=TEAL_D)
    d.polygon([(x + w * 0.78, y + h * 0.42), (x + w * 0.96, y + h * 0.42),
               (x + w * 0.87, y + h * 0.2)], fill=CORAL)
    d.rectangle([x + w * 0.85, y + h * 0.27, x + w * 0.89, y + h * 0.34],
                fill=CREAM)
    d.ellipse([x + 10, y + h * 0.14, x + 26, y + h * 0.14 + 16], fill=MUSTARD)


def art_space(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=TEAL_D)
    for sx, sy in ((0.15, 0.2), (0.3, 0.12), (0.55, 0.18), (0.8, 0.12),
                   (0.9, 0.35), (0.12, 0.55), (0.85, 0.6), (0.2, 0.8)):
        d.ellipse([x + w * sx - 2, y + h * sy - 2, x + w * sx + 2,
                   y + h * sy + 2], fill=CREAM)
    cx, cy = x + w * 0.45, y + h * 0.52
    d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=CORAL)
    d.ellipse([cx - 34, cy - 8, cx + 34, cy + 8], outline=MUSTARD, width=3)
    star(d, x + w * 0.82, y + h * 0.78, 9, 4, 4, MUSTARD)


def art_papua(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=TEAL)
    d.ellipse([x + 12, y + 10, x + 44, y + 42], fill=MUSTARD)
    d.polygon([(x, y + h), (x + w * 0.3, y + h * 0.3), (x + w * 0.58, y + h)],
              fill=TEAL_D)
    d.polygon([(x + w * 0.42, y + h), (x + w * 0.68, y + h * 0.18),
               (x + w, y + h)], fill=CREAM)
    d.line([(x + w * 0.82, y + h * 0.5), (x + w * 0.82, y + h * 0.86)],
           fill=INK, width=3)
    d.polygon([(x + w * 0.82, y + h * 0.5), (x + w * 0.82, y + h * 0.64),
               (x + w * 0.97, y + h * 0.57)], fill=CORAL)


def art_f1(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CREAM)
    # diagonal track band, bottom-left to top-right
    d.line([(x + 4, y + h - 8), (x + w - 4, y + 12)], fill=CORAL, width=10)
    # car on the track
    cx, cy = x + w * 0.58, y + h * 0.42
    d.rectangle([cx - 16, cy - 6, cx + 16, cy + 6], fill=TEAL)
    d.rectangle([cx - 6, cy - 11, cx + 8, cy - 6], fill=TEAL_D)
    # chequered flag corner
    for i in range(2):
        for j in range(2):
            if (i + j) % 2 == 0:
                d.rectangle([x + w - 26 + i * 11, y + 8 + j * 11,
                             x + w - 15 + i * 11, y + 19 + j * 11], fill=INK)
            else:
                d.rectangle([x + w - 26 + i * 11, y + 8 + j * 11,
                             x + w - 15 + i * 11, y + 19 + j * 11],
                            outline=INK, width=1)


ART = {"mine": art_mine, "tankers": art_tankers, "chart": art_chart,
       "dam": art_dam, "fort": art_fort, "capitol": art_capitol,
       "ballot": art_ballot, "sea": art_sea, "city": art_city,
       "tower": art_tower, "space": art_space, "papua": art_papua,
       "f1": art_f1}


# ------------------------------------------------------------------ layout
def draw_header(d):
    # top rule + kicker
    d.rectangle([16, 8, 1008, 12], fill=TEAL_D)
    txt(d, (16, 20), "THE WORLD IN ONE DAY", sansb(13), TEAL)
    txt(d, (896, 20), "SUN 6 DEC 2026 · TIMES IN UTC", sansb(11),
        GREY, "ra")
    # title: ink serif with the date number in coral
    x = 16
    for part, fill in (("Sunday ", INK), ("6", CORAL), (" December 2026", INK)):
        f = serif(44)
        txt(d, (x, 36), part, f, fill)
        x += d.textlength(part, font=f)
    # lead strip: serif headlines joined by coral diamonds
    f = serif_r(14)
    x = 16
    y = 88
    for i, seg in enumerate(LEADS):
        txt(d, (x, y), seg, f, INK)
        x += d.textlength(seg, font=f)
        if i < len(LEADS) - 1:
            txt(d, (x + 4, y), "◆", f, CORAL)
            x += d.textlength("◆", font=f) + 8
    # coral circle stamp: "60 stories"
    cx, cy, r = 948, 62, 44
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=CORAL,
              outline=TEAL_D, width=3)
    txt(d, (cx, cy - 8), "60", sansb(30), CREAM, "mm")
    txt(d, (cx, cy + 18), "stories", sansb(11), CREAM, "mm")
    # double rule under the masthead
    d.rectangle([16, 108, 1008, 110], fill=TEAL_D)
    d.rectangle([16, 112, 1008, 113], fill=TEAL_D)


def draw_numbers(d):
    txt(d, (16, 120), "SUNDAY IN NUMBERS", sansb(11), TEAL)
    d.line([(158, 125), (1008, 125)], fill=TEAL_LT, width=1)
    y0, y1 = 134, 196
    d.rectangle([16, y0, 1008, y1], fill=TEAL_D)
    cw = 992 / 6
    for i, (big, c1, c2, n) in enumerate(NUMBERS):
        cx = 16 + i * cw
        if i:
            d.line([(cx, y0 + 8), (cx, y1 - 8)], fill=TEAL, width=1)
        txt(d, (cx + 10, y0 + 6), big, serif(26), CREAM)
        txt(d, (cx + 10, y0 + 36), c1, sans(10), CREAM_LT)
        txt(d, (cx + 10, y0 + 48), c2, sans(10), CREAM_LT)
        px, py = cx + cw - 16, y0 + 14
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=CORAL)
        txt(d, (px, py), str(n), sansb(9), (255, 255, 255), "mm")


def draw_timeline(d):
    txt(d, (16, 204), "DAY IN UTC", sansb(11), TEAL)
    x = 108
    for i, (t, what) in enumerate(TIMELINE):
        if i:
            txt(d, (x, 204), "→", sansb(12), TEAL)
            x += d.textlength("→", font=sansb(12)) + 10
        txt(d, (x, 204), t, sansb(12), CORAL)
        x += d.textlength(t, font=sansb(12)) + 6
        txt(d, (x, 204), what, sans(11), INK)
        x += d.textlength(what, font=sans(11)) + 14
    d.line([(16, 230), (1008, 230)], fill=TEAL_LT, width=1)


def card_frame(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=CARD_LINE,
                width=1)
    d.rectangle([x, y, x + w, y + 3], fill=TEAL)


def draw_hero(d, card, x, y, w, h):
    num, art, bdg, loc, cat, head, deck, why, src, pl = card
    card_frame(d, x, y, w, h)
    aw = 180
    ART[art](d, x, y + 3, aw, h - 3)
    num_pin(d, x + 14, y + 17, num, 11)
    badge(d, x + 8, y + h - 26, bdg, 9)
    tx = x + aw + 12
    tw = w - aw - 24
    txt(d, (tx, y + 10), loc, sansb(10), TEAL)
    txt(d, (tx, y + 24), cat, sansb(10), CORAL)
    lines = wrap(d, head, serif(17), tw, 2)
    cy = y + 38
    for ln in lines:
        txt(d, (tx, cy), ln, serif(17), INK)
        cy += 20
    dlines = wrap(d, deck, sans(11), tw, 3)
    cy += 2
    for ln in dlines:
        txt(d, (tx, cy), ln, sans(11), INK)
        cy += 14
    if why:
        wlines = wrap(d, why, serif_r(11), tw - 8, 2)
        wy = cy + 4
        d.rectangle([tx, wy + 1, tx + 3, wy + 13 * len(wlines)], fill=CORAL)
        for ln in wlines:
            txt(d, (tx + 8, wy), ln, serif_r(11), INK)
            wy += 13
    txt(d, (tx, y + h - 16), src, sans(9), GREY)
    pill(d, x + w - 8, y + h - 18, pl, PILL[pl], 9)


def draw_card(d, card, x, y, w, h, art_h, hsize, dsize):
    num, art, bdg, loc, cat, head, deck, why, src, pl = card
    card_frame(d, x, y, w, h)
    ART[art](d, x, y + 3, w, art_h)
    num_pin(d, x + 13, y + 16, num, 10)
    badge(d, x + 6, y + 3 + art_h - 19, bdg, 8)
    tx = x + 8
    tw = w - 16
    cy = y + 3 + art_h + 5
    txt(d, (tx, cy), cat, sansb(9), CORAL)
    cy += 12
    lines = wrap(d, head, serif(hsize), tw, 3)
    for ln in lines:
        txt(d, (tx, cy), ln, serif(hsize), INK)
        cy += hsize + 2
    cy += 1
    room = (y + h - 18) - cy
    max_deck = max(1, min(2, int(room // (dsize + 2))))
    dlines = wrap(d, deck, sans(dsize), tw, max_deck)
    for ln in dlines:
        txt(d, (tx, cy), ln, sans(dsize), INK)
        cy += dsize + 2
    txt(d, (tx, y + h - 14), src, sans(9), GREY)
    pill(d, x + w - 8, y + h - 16, pl, PILL[pl], 8)


# schematic world map (stylised blobs, not precise geography)
LAND = [
    [(726, 792), (742, 772), (772, 762), (798, 768), (812, 784), (802, 802),
     (786, 816), (766, 820), (744, 814), (730, 802)],
    [(798, 848), (818, 842), (834, 858), (830, 884), (814, 906), (800, 890),
     (794, 866)],
    [(858, 818), (878, 808), (898, 814), (904, 838), (894, 864), (880, 880),
     (864, 860), (854, 838)],
    [(858, 774), (874, 764), (890, 770), (884, 782), (868, 786), (856, 780)],
    [(900, 768), (938, 758), (974, 768), (990, 788), (972, 808), (940, 814),
     (916, 800), (902, 784)],
    [(950, 884), (974, 878), (986, 892), (972, 906), (950, 900)],
]
# (story no, x, y) — spread slightly so the Gulf cluster stays readable
PINS = [(4, 874, 772), (5, 772, 806), (6, 790, 794), (1, 912, 802),
        (2, 894, 828), (7, 840, 832), (8, 828, 844), (9, 866, 798),
        (10, 880, 812), (12, 962, 864), (13, 910, 840)]


def draw_bottom(d):
    # header bar across the whole bottom band
    d.rectangle([16, 710, 1008, 734], fill=TEAL_D)
    txt(d, (24, 722), "ALSO ON SUNDAY 6 DECEMBER · 47 MORE, ALL DATED 6 DEC",
        sansb(11), CREAM, "lm")
    txt(d, (1000, 722), "WHERE IT HAPPENED · PIN = STORY NUMBER",
        sansb(10), CREAM_LT, "rm")
    # --- ALSO list, 2 columns x 24 rows
    y0, lh = 740, 10.3
    for col in range(2):
        x = 16 + col * 344
        for row in range(24):
            idx = col * 24 + row
            if idx >= len(ALSO):
                continue
            item = ALSO[idx]
            n, head, src = item
            yy = y0 + row * lh
            fnum, fhead, fsrc = sansb(9), sans(9), sans(9)
            num_s = "%d " % n
            txt(d, (x, yy), num_s, fnum, CORAL)
            hx = x + d.textlength(num_s, font=fnum)
            maxw = 332 - d.textlength(num_s, font=fnum)
            htxt = head
            while (d.textlength(htxt + " " + src, font=fhead) > maxw
                   and len(htxt) > 4):
                htxt = htxt[:-1]
            if htxt != head:
                htxt = htxt.rstrip() + "…"
            txt(d, (hx, yy), htxt, fhead, INK)
            sx = hx + d.textlength(htxt, font=fhead) + 4
            txt(d, (sx, yy), src, fsrc, GREY)
    # --- map panel (right)
    d.rectangle([708, 740, 1008, 946], fill=TEAL_PALE, outline=CARD_LINE,
                width=1)
    for gx in range(744, 1008, 36):
        d.line([(gx, 740), (gx, 946)], fill=TEAL_LT, width=1)
    for gy in range(773, 946, 33):
        d.line([(708, gy), (1008, gy)], fill=TEAL_LT, width=1)
    for poly in LAND:
        d.polygon(poly, fill=TEAL)
    for n, px, py in PINS:
        col = CORAL if n in (1, 2, 3) else TEAL
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=col,
                  outline=CREAM, width=1)
        txt(d, (px, py), str(n), sansb(8), (255, 255, 255), "mm")
    # chips under the map: off-map stories
    def chip(x, label, col):
        f = sansb(9)
        w = d.textlength(label, font=f) + 14
        d.rounded_rectangle([x, 952, x + w, 972], radius=4, fill=col)
        txt(d, (x + w / 2, 962), label, f, (255, 255, 255), "mm")
        return w
    w1 = chip(708, "SPACE 11", TEAL)
    chip(708 + w1 + 8, "MARKETS 3", CORAL)


def draw_footer(d):
    d.rectangle([16, 994, 20, 1018], fill=CORAL)
    txt(d, (28, 994), "DATE CHECK · ", sansb(10), CORAL)
    x = 28 + d.textlength("DATE CHECK · ", font=sansb(10))
    txt(d, (x, 994), FOOT_DATE, sans(10), INK)
    txt(d, (28, 1007), "CARRIED OVER · ", sansb(10), CORAL)
    x = 28 + d.textlength("CARRIED OVER · ", font=sansb(10))
    txt(d, (x, 1007), FOOT_CARRY, sans(10), INK)
    txt(d, (1008, 1007), "make.fun · news-image-20261206", sans(9), GREY, "ra")


def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    draw_header(d)
    draw_numbers(d)
    draw_timeline(d)
    # row A: 2 hero cards
    for i, card in enumerate(CARDS[:2]):
        draw_hero(d, card, 16 + i * 502, 234, 490, 168)
    # row B: 5 cards
    for i, card in enumerate(CARDS[2:7]):
        draw_card(d, card, 16 + i * 200, 410, 192, 146, 50, 13, 10)
    # row C: 6 cards
    for i, card in enumerate(CARDS[7:13]):
        draw_card(d, card, 16 + i * 166, 564, 160, 138, 44, 12, 10)
    draw_bottom(d)
    draw_footer(d)
    img.save(OUT)
    print("wrote %s" % OUT)


if __name__ == "__main__":
    main()
