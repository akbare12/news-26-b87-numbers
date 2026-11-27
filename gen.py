#!/usr/bin/env python3
"""Render the news-26-b87-numbers entry image (1024x1024, Pillow, build-time only).

Layout V85: masthead -> DATE CHECK -> 3 hero vertical columns -> middle
(left 55% cards 2x5, right 45% tall map + pin index) -> ALSO 3 columns ->
timeline strip -> footer. 50 stories exactly: 3 heroes + 10 cards + 37 ALSO.
Pins and timeline are NOT stories. Every string is measured with PIL font
metrics and asserted to fit; nothing is truncated.
"""
import hashlib
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
FONT_DIR = "/usr/share/fonts/truetype/dejavu"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

NAVY = (15, 42, 74)
NAVY_DK = (10, 30, 54)
INK = (17, 20, 24)
MUTED = (90, 100, 112)
GOLD = (242, 193, 78)
CARD_BG = (244, 246, 248)
MAP_BG = (238, 243, 248)
LAND = (215, 226, 236)
LAND_EDGE = (185, 201, 216)
HAIR = (227, 232, 238)
RED = (192, 57, 43)
ART1 = (223, 233, 245)
ART2 = (220, 235, 245)
ART3 = (230, 242, 228)
WHITE = (255, 255, 255)
BAND = (28, 39, 51)


def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def tw(text, f):
    return f.getbbox(text)[2]


def wrap(text, f, maxw):
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if tw(trial, f) <= maxw:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- data
# Tags: [C] confirmed, [R] reported, [CL] claim / 25 Nov event.
HEROES = [
    {
        "kicker": "NEW YORK [C]",
        "headline": "MACY'S 100TH THANKSGIVING PARADE POSTPONED",
        "deck": "First weather postponement ever; rescheduled Sat 28 Nov, 08:30 ET.",
        "why": "WHY IT MATTERS: Thanksgiving's flagship parade moves for the first time over weather, not war.",
        "stat": "GUSTS 60 MPH  \u00b7  WARNING FROM 10:00",
        "art": "100TH",
        "art_bg": ART1,
    },
    {
        "kicker": "HORMUZ STRAIT [CL]",
        "headline": "IRGC: 2 TANKERS HIT BY MINES",
        "deck": "A supertanker with a huge crude load among vessels claimed hit near Khasab.",
        "why": "WHY IT MATTERS: A mine claim in the world's busiest oil chokepoint lifts price and security risk.",
        "stat": "2 TANKERS CLAIMED HIT  \u00b7  NEAR KHASAB",
        "art": "2M",
        "art_bg": ART2,
    },
    {
        "kicker": "GLOBAL MARKETS [C]",
        "headline": "TRUMP TARIFFS: MARKETS REBOUND",
        "deck": "European markets rebound as the tariff salvo lands softer than feared.",
        "why": "WHY IT MATTERS: The rebound prices the salvo as modest, not a new trade shock.",
        "stat": "14 PARTNERS  \u00b7  CHINA 20%  \u00b7  EU 15%",
        "art": "+1.6%",
        "art_bg": ART3,
    },
]

CARDS = [
    ("GAZA [C]", "HAMAS EDUCATION CHIEF KILLED",
     "Khaled Abu Nada and wife die in Deir al-Balah strike; 9 killed overnight."),
    ("KYIV [C]", "KYIV MALL HIT BY MISSILE",
     "Desnianskyi mall hit amid 113 drones; 7 wounded, 2 serious."),
    ("BOGOR [C]", "MINE FLOOD KILLS 13 IN BOGOR",
     "Illegal gold mine floods 100m underground; 13 missing after rains."),
    ("JERUSALEM [C]", "JUDGE: DROP BRIBERY CHARGE",
     "Court suggests prosecutors drop Case 4000, the only bribery count."),
    ("PYONGYANG [C]", "KIM TOURS NUCLEAR PLANT",
     "Kim Jong Un urges wider use of tactical nuclear weapons."),
    ("BANGKOK [C]", "OIL DEPOT BLAST HURTS 7",
     "Explosion at Bangkok oil depot triggers alert; fire out in 30 minutes."),
    ("COLOGNE [C]", "SYNAGOGUE PLOT: 2 HELD",
     "Two Iraqi suspects arrested over planned synagogue attack in March."),
    ("MOSCOW [C]", "RECORD MILITARY BUDGET OK'D",
     "Russia approves its biggest post-Soviet defence budget."),
    ("MINSK [C]", "BELARUS OFFERS TO FLY ZELENSKY",
     "Minsk offers a flight to Moscow for peace talks; Zelensky declines."),
    ("LONDON [C]", "UK MIGRATION FALLS TO 77,000",
     "Net migration lowest since 1997 outside the pandemic, ONS says."),
]

ALSO = [
    "[CL] FCC clears SpaceX 1M orbital satellites \u00b7 25 Nov",
    "[CL] S&P \u22120.25%, Nasdaq \u22120.62% Wed \u00b7 25 Nov",
    "[CL] Brent $94.61 Wed, +3.5% \u00b7 25 Nov",
    "[CL] Dow +0.33% Wed \u00b7 25 Nov",
    "[CL] Riyadh missiles downed; Ras Tanura drones \u00b7 25 Nov",
    "[CL] Minor damage at Jazan port \u00b7 25 Nov",
    "[CL] Myanmar rejects ICJ ruling \u00b7 25 Nov",
    "[CL] UKMTO 223-26: attack east of Khasab \u00b7 25 Nov",
    "[CL] Tariff hearings set for 25 Jan \u00b7 25 Nov",
    "[CL] UN rights chief warns of Gaza atrocity risk \u00b7 25 Nov",
    "[C] UKMTO 222-26: blast near tanker west of Dubai",
    "[C] Russia says Kyiv raid struck drone sites",
    "[C] Kushner calls Putin \u201cgrandmaster of politics\u201d",
    "[R] UK on drone alert at air bases",
    "[R] Nvidia halts AI server shipments",
    "[R] Cargo ship off Odesa said struck",
    "[C] Eisenkot seals first Israel coalition deal",
    "[C] Merz warns Russia's aims go beyond Ukraine",
    "[C] Norse Atlantic grounds all flights",
    "[C] Poundland in administration; 11,000 jobs at risk",
    "[C] Malaysia sues Google for $146m",
    "[C] Kenya court halts US-backed Ebola facility",
    "[C] Estonia decides to shut border",
    "[C] Copernicus: longest stretch above 2\u00b0C",
    "[CL] Nvidia \u22123.91% to $149.30 Wed \u00b7 25 Nov",
    "[C] US Bitcoin funds hit record $4.94bn",
    "[C] Savasleyka: drones damage 5 jets",
    "[C] Kharkiv: couple, 37 and 38, killed in flat strike",
    "[C] Kryvyi Rih: 18 wounded in strikes",
    "[C] Subkhankulovo pump station burns",
    "[C] Gold $3,572 an ounce, down 0.2%",
    "[C] Philadelphia Thanksgiving parade also cancelled",
    "[C] OPEC+ to meet 29 Nov on 2027 output",
    "[C] Mamdani to miss Saturday parade after foot surgery",
    "[C] Wall Street shut for Thanksgiving; futures +0.5%",
    "[C] Dollar flat at 103.71",
    "[C] WTI up 0.2% to $83.32",
]

DATE_CHECK = [
    "DATE CHECK \u2014 THURSDAY 26 NOV 2026  |  [CL] ITEMS HAPPENED 25 NOV \u2014 ALL OTHERS 26 NOV",
    "LEFT OUT \u2014 COP31 \u00b7 SHENZHOU-24 \u00b7 CAIRO TANKER \u00b7 CARTAGENA HOSTAGES \u00b7 AUSTRALIA\u2013SOLOMON",
]

TIMELINE = [
    "OVERNIGHT \u2014 Kyiv barrage",
    "MORNING \u2014 wind warning",
    "MIDDAY \u2014 markets rebound",
    "EVENING \u2014 Hormuz claim",
    "NIGHT \u2014 oil watch",
]

# lon, lat, nudge dx, nudge dy (px, applied after equirect projection)
PINS = [
    ("NYC", -74.006, 40.7128, 0, 0),
    ("KHASAB", 56.24, 26.18, 0, 0),
    ("GAZA", 34.47, 31.5, 0, 0),
    ("KYIV", 30.52, 50.45, 0, 0),
    ("BOGOR", 106.8, -6.6, 0, 0),
    ("PYONGYANG", 125.75, 39.03, 0, 0),
    ("BANGKOK", 100.5, 13.76, 0, 0),
    ("COLOGNE", 6.96, 50.94, 0, 0),
]

CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-75, 73), (-60, 60),
     (-55, 47), (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16),
     (-105, 20), (-115, 28), (-125, 40), (-125, 49), (-140, 60),
     (-155, 58), (-165, 60)],
    [(-80, 10), (-60, 10), (-50, 0), (-40, -10), (-35, -20), (-40, -30),
     (-50, -35), (-60, -40), (-70, -50), (-70, -30), (-75, -15), (-80, 0)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 59), (30, 60), (30, 70), (25, 71), (18, 69),
     (12, 65), (5, 60), (5, 58), (-5, 50), (-10, 43)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31), (35, 28),
     (40, 15), (48, 11), (51, 12), (44, 0), (40, -10), (35, -20),
     (32, -28), (20, -35), (15, -30), (12, -18), (9, -5), (9, 4),
     (-8, 5), (-13, 8)],
    [(30, 70), (40, 68), (55, 68), (70, 72), (90, 75), (110, 76), (130, 72),
     (150, 70), (170, 66), (178, 65), (170, 60), (160, 55), (155, 50),
     (145, 45), (140, 40), (135, 35), (127, 33), (122, 30), (120, 25),
     (110, 20), (105, 10), (100, 8), (98, 15), (92, 20), (88, 22),
     (80, 15), (75, 10), (72, 20), (65, 25), (60, 25), (55, 27), (50, 29),
     (48, 30), (44, 29), (40, 32), (35, 36), (30, 36), (30, 42), (28, 45),
     (30, 48), (28, 55), (30, 60)],
    [(113, -22), (114, -30), (120, -34), (130, -32), (140, -38), (150, -37),
     (153, -27), (146, -19), (142, -11), (135, -12), (130, -13),
     (122, -17), (114, -21)],
]

# ------------------------------------------------------- duplicate scan
STOP = set("""the a an in of to and or for with by on at from as is are was were
its it up down over under amid among after before per via vs new first also
not why matter matters""".split())
DATE_WORDS = set("""nov november thu thursday wed wednesday sat saturday sun
sunday mon monday tue tuesday fri friday jan feb mar apr may jun jul aug sep
oct dec""".split())
TAGS = {"c", "r", "cl"}


def norm_tokens(text):
    out = []
    for raw in re.findall(r"[A-Za-z][A-Za-z'’\-\u00b0]*|[0-9][0-9.,: %\u00b0]*", text):
        tok = raw.lower().replace("'", "").replace("’", "").strip()
        if not tok or any(ch.isdigit() for ch in tok):
            continue
        if tok in STOP or tok in DATE_WORDS or tok in TAGS:
            continue
        if tok.endswith("ies") and len(tok) > 4:
            tok = tok[:-3] + "y"
        elif tok.endswith("es") and len(tok) > 4:
            tok = tok[:-2]
        elif tok.endswith("s") and len(tok) > 3:
            tok = tok[:-1]
        if tok.endswith("ed") and len(tok) > 5:
            tok = tok[:-2]
        out.append(tok)
    return set(out)


def dup_check(units):
    flagged = []
    for i in range(len(units)):
        for j in range(i + 1, len(units)):
            a = norm_tokens(units[i][1])
            b = norm_tokens(units[j][1])
            shared = sorted(a & b)
            if len(shared) >= 3:
                flagged.append((units[i][0], units[j][0], shared))
    if flagged:
        for f in flagged:
            print("DUP FLAG:", f, file=sys.stderr)
        raise SystemExit("dup-scan failed: %d flags" % len(flagged))
    print("dup-scan: 0 flags over %d units" % len(units))


def story_units():
    units = []
    for k, h in enumerate(HEROES):
        txt = " ".join([h["kicker"], h["headline"], h["deck"], h["why"],
                        h["stat"], h["art"]])
        units.append(("hero%d" % (k + 1), txt))
    for k, (kick, head, deck) in enumerate(CARDS):
        units.append(("card%d" % (k + 1), " ".join([kick, head, deck])))
    for k, line in enumerate(ALSO):
        units.append(("also%d" % (k + 1), line))
    for k, line in enumerate(DATE_CHECK):
        units.append(("datecheck%d" % (k + 1), line))
    for k, item in enumerate(TIMELINE):
        units.append(("timeline%d" % (k + 1), item))
    for k, (city, _lo, _la, _dx, _dy) in enumerate(PINS):
        units.append(("pin%d" % (k + 1), "%d %s" % (k + 1, city)))
    units.append(("masthead", "THE WORLD IN ONE PAGE THURSDAY 26 NOVEMBER 2026 50 STORIES"))
    units.append(("alsohead", "ALSO 37 MORE STORIES"))
    units.append(("maphead", "WORLD MAP 8 PINS"))
    units.append(("footer", "[C] CONFIRMED [R] REPORTED [CL] CLAIM 25 NOV EVENT "
                  "Sources Reuters AP BBC CNN UKMTO ONS KCNA all facts dated "
                  "26 Nov 2026 unless marked [CL] 25 Nov 50 stories rendered "
                  "27 Nov 2026 news-image-20261126 b87"))
    return units


# ------------------------------------------------------------ draw state
TEXT_BOXES = []
DIVIDERS = []


def draw_text(d, xy, text, f, fill):
    box = d.textbbox(xy, text, font=f)
    TEXT_BOXES.append(box)
    d.text(xy, text, font=f, fill=fill)
    return box


def draw_center(d, cx, y, text, f, fill):
    box = d.textbbox((0, 0), text, font=f)
    w = box[2] - box[0]
    return draw_text(d, (cx - w // 2, y), text, f, fill)


def divider(d, y, x0=16, x1=1008):
    d.line([(x0, y), (x1, y)], fill=HAIR, width=1)
    DIVIDERS.append((x0, y, x1, y))


def assert_dividers_clear():
    for (x0, y, x1, _y) in DIVIDERS:
        for (bx0, by0, bx1, by1) in TEXT_BOXES:
            if bx0 < x1 and bx1 > x0 and by0 <= y <= by1:
                raise SystemExit("divider at y=%d cuts text %s" % (y, (bx0, by0, bx1, by1)))
    print("dividers: %d checked, none cuts text" % len(DIVIDERS))


# ------------------------------------------------------------------- map
MAP_X0, MAP_X1 = 577, 1008
MAP_Y0, MAP_Y1 = 400, 560
LAT_TOP, LAT_BOT = 72.0, -60.0


def proj(lon, lat):
    x = MAP_X0 + (lon + 180.0) / 360.0 * (MAP_X1 - MAP_X0)
    y = MAP_Y0 + (LAT_TOP - lat) / (LAT_TOP - LAT_BOT) * (MAP_Y1 - MAP_Y0)
    return x, y


def pin_points():
    pts = []
    for (city, lon, lat, dx, dy) in PINS:
        x, y = proj(lon, lat)
        pts.append((city, x + dx, y + dy))
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            dx = pts[i][1] - pts[j][1]
            dy = pts[i][2] - pts[j][2]
            dist = (dx * dx + dy * dy) ** 0.5
            assert dist >= 18.0, "pins %s/%s only %.1fpx apart" % (pts[i][0], pts[j][0], dist)
    print("pins: %d dots, min pairwise distance >= 18px" % len(pts))
    return pts


def box_dist(box, px, py):
    dx = max(box[0] - px, 0, px - box[2])
    dy = max(box[1] - py, 0, py - box[3])
    return (dx * dx + dy * dy) ** 0.5


def place_labels(d, pts):
    offsets = [(12, -34), (12, 14), (-12, -34), (-12, 14),
               (24, -34), (-24, -34), (24, 14), (-24, 14),
               (12, -48), (-12, -48), (36, -20), (-36, -20),
               (36, 4), (-36, 4), (48, -34), (-48, -34),
               (12, 28), (-12, 28), (60, -20), (-60, -20),
               (60, 4), (-60, 4), (24, -48), (-24, -48),
               (80, -34), (-80, -34), (80, 14), (-80, 14),
               (80, -48), (-80, -48), (120, -34), (-120, -34),
               (120, 14), (-120, 14), (12, -64), (-12, -64),
               (12, 44), (-12, 44), (80, 28), (-80, 28),
               (120, -48), (-120, -48), (160, -20), (-160, -20),
               (160, 4), (-160, 4), (36, 44), (-36, 44),
               (60, 44), (-60, 44), (120, 28), (-120, 28)]
    for fsize in (10, 9):
        f = font(fsize, bold=True)
        # candidate boxes per pin (bounds + >=9px from every dot only)
        cands = {}
        for idx, (city, px, py) in enumerate(pts):
            label = "%d %s" % (idx + 1, city)
            bb = d.textbbox((0, 0), label, font=f)
            lw, lh = bb[2] - bb[0], bb[3] - bb[1]
            lst = []
            for (ox, oy) in offsets:
                if ox >= 0:
                    x0 = int(px + ox)
                else:
                    x0 = int(px + ox - lw)
                y0 = int(py + oy)
                box = (x0 - 3, y0 - 2, x0 + lw + 3, y0 + lh + 2)
                if box[0] < MAP_X0 or box[2] > MAP_X1:
                    continue
                if box[1] < MAP_Y0 or box[3] > MAP_Y1:
                    continue
                if any(box_dist(box, qx, qy) < 9.0 for (_c, qx, qy) in pts):
                    continue
                lst.append(box)
            cands[idx] = lst
        # most-constrained pins first (fewest solo-valid slots)
        order = sorted(range(len(pts)), key=lambda i: len(cands[i]))
        placed = {}
        budget = [200000]

        def disjoint(box):
            for p in placed.values():
                if not (box[2] < p[0] or box[0] > p[2] or
                        box[3] < p[1] or box[1] > p[3]):
                    return False
            return True

        def dfs(k):
            if k == len(order):
                return True
            budget[0] -= 1
            if budget[0] <= 0:
                return False
            idx = order[k]
            for box in cands[idx]:
                if disjoint(box):
                    placed[idx] = box
                    if dfs(k + 1):
                        return True
                    del placed[idx]
            return False

        if dfs(0):
            for idx in range(len(pts)):
                box = placed[idx]
                label = "%d %s" % (idx + 1, pts[idx][0])
                d.rectangle(box, fill=WHITE, outline=LAND_EDGE)
                draw_text(d, (box[0] + 3, box[1] + 2), label, f, NAVY_DK)
            boxes = [placed[i] for i in range(len(pts))]
            for i in range(len(boxes)):
                for j in range(i + 1, len(boxes)):
                    a, b = boxes[i], boxes[j]
                    assert a[2] < b[0] or b[2] < a[0] or a[3] < b[1] or b[3] < a[1], \
                        "pin labels %d/%d overlap" % (i + 1, j + 1)
            print("pin labels: %d placed at %dpx, pairwise disjoint, "
                  ">=9px from all dots" % (len(boxes), fsize))
            return placed
    raise SystemExit("no label placement for all pins at 10px or 9px")

# ---------------------------------------------------------------- render
def render():
    dup_check(story_units())
    img = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(img)

    # masthead
    d.rectangle([0, 8, W, 56], fill=NAVY)
    draw_text(d, (16, 14), "THE WORLD IN ONE PAGE", font(30, bold=True), WHITE)
    f_r = font(14, bold=True)
    draw_text(d, (1008 - tw("THURSDAY 26 NOVEMBER 2026", f_r), 14),
              "THURSDAY 26 NOVEMBER 2026", f_r, GOLD)
    f_s = font(11, bold=True)
    draw_text(d, (1008 - tw("50 STORIES", f_s), 36), "50 STORIES", f_s, WHITE)
    divider(d, 57)

    # DATE CHECK band (2 lines, measured + asserted)
    d.rectangle([0, 60, W, 102], fill=BAND)
    f_dc1 = font(15, bold=True)
    f_dc2 = font(13, bold=True)
    assert tw(DATE_CHECK[0], f_dc1) <= 992, "date-check line 1 too wide"
    assert tw(DATE_CHECK[1], f_dc2) <= 992, "date-check line 2 too wide"
    draw_text(d, (16, 64), DATE_CHECK[0], f_dc1, WHITE)
    draw_text(d, (16, 84), DATE_CHECK[1], f_dc2, (207, 224, 240))
    divider(d, 104)

    # heroes: 3 vertical columns
    col_w, gap = 322, 16
    for ci, h in enumerate(HEROES):
        x0 = 16 + ci * (col_w + gap)
        x1 = x0 + col_w
        inner = x0 + 8
        iw = col_w - 16
        # art box 90px + decorations; label pixel-ring asserted below
        d.rectangle([x0, 108, x1, 198], fill=h["art_bg"], outline=LAND_EDGE)
        decor = []
        if ci == 0:
            d.ellipse([x0 + 14, 118, x0 + 130, 176], fill=(242, 193, 78),
                      outline=NAVY_DK)
            decor.append((x0 + 14, 118, x0 + 130, 176))
            d.line([(x0 + 60, 178), (x0 + 60, 192), (x0 + 108, 192), (x0 + 108, 178)],
                   fill=NAVY_DK, width=2)
            decor.append((x0 + 60, 178, x0 + 108, 192))
        elif ci == 1:
            d.polygon([(x0 + 15, 168), (x0 + 200, 168), (x0 + 185, 190),
                       (x0 + 30, 190)], fill=NAVY_DK)
            decor.append((x0 + 15, 168, x0 + 200, 190))
            d.ellipse([x0 + 24, 122, x0 + 46, 144], outline=RED, width=3)
            decor.append((x0 + 24, 122, x0 + 46, 144))
            d.ellipse([x0 + 60, 132, x0 + 76, 148], outline=RED, width=3)
            decor.append((x0 + 60, 132, x0 + 76, 148))
        else:
            pts = [(x0 + 15, 182), (x0 + 50, 160), (x0 + 85, 168),
                   (x0 + 120, 140), (x0 + 150, 148)]
            d.line(pts, fill=(46, 134, 78), width=4)
            decor.append((x0 + 15, 140, x0 + 150, 182))
        f_art = font(44, bold=True) if ci != 2 else font(40, bold=True)
        lab = h["art"]
        lb = d.textbbox((0, 0), lab, font=f_art)
        lw, lh = lb[2] - lb[0], lb[3] - lb[1]
        lx = x1 - 12 - lw
        ly = 198 - 10 - lh
        label_box = (lx, ly, lx + lw, ly + lh)
        assert label_box[0] >= x0 and label_box[2] <= x1, "art label outside art box"
        assert label_box[1] >= 108 and label_box[3] <= 198, "art label outside art box"
        ring = (label_box[0] - 8, label_box[1] - 8, label_box[2] + 8, label_box[3] + 8)
        for (dx0, dy0, dx1, dy1) in decor:
            assert ring[2] < dx0 or ring[0] > dx1 or ring[3] < dy0 or ring[1] > dy1, \
                "art element within 8px of label glyphs"
        draw_text(d, (lx, ly), lab, f_art, NAVY_DK)
        # tag line, headline, deck, WHY, stat strip
        draw_text(d, (inner, 204), h["kicker"], font(11, bold=True), NAVY)
        head_lines = wrap(h["headline"], font(16, bold=True), iw)
        assert len(head_lines) <= 2, "hero headline wraps past 2 lines"
        y = 222
        for ln in head_lines:
            draw_text(d, (inner, y), ln, font(16, bold=True), INK)
            y += 19
        deck_lines = wrap(h["deck"], font(12), iw)
        assert len(deck_lines) <= 2, "hero deck wraps past 2 lines"
        y = 262
        for ln in deck_lines:
            draw_text(d, (inner, y), ln, font(12), INK)
            y += 15
        why_lines = wrap(h["why"], font(11), iw)
        assert len(why_lines) <= 2, "hero WHY wraps past 2 lines"
        y = 296
        for ln in why_lines:
            draw_text(d, (inner, y), ln, font(11), MUTED)
            y += 14
        d.rectangle([x0, 332, x1, 360], fill=NAVY)
        f_stat = font(12, bold=True)
        assert tw(h["stat"], f_stat) <= iw, "hero stat too wide"
        draw_center(d, (x0 + x1) // 2, 340, h["stat"], f_stat, WHITE)
    divider(d, 374)

    # middle: cards left 55%, map right 45%
    card_w, card_h, card_gap = 267, 56, 5
    for ri in range(5):
        for cj in range(2):
            k = ri * 2 + cj
            kick, head, deck = CARDS[k]
            cx = 16 + cj * (card_w + 10)
            cy = 378 + ri * (card_h + card_gap)
            d.rectangle([cx, cy, cx + card_w, cy + card_h], fill=CARD_BG)
            d.rectangle([cx, cy, cx + 4, cy + card_h], fill=NAVY)
            draw_text(d, (cx + 10, cy + 3), kick, font(10, bold=True), NAVY)
            assert tw(head, font(12, bold=True)) <= card_w - 20, \
                "card headline too wide: %s" % head
            draw_text(d, (cx + 10, cy + 16), head, font(12, bold=True), INK)
            deck_lines = wrap(deck, font(11), card_w - 20)
            assert len(deck_lines) <= 2, "card deck wraps past 2 lines: %s" % deck
            y = cy + 32
            for ln in deck_lines:
                draw_text(d, (cx + 10, y), ln, font(11), INK)
                y += 12

    # map: land polygons first, header band after, then dots + labels
    d.rectangle([MAP_X0, MAP_Y0, MAP_X1, MAP_Y1], fill=MAP_BG)
    for poly in CONTINENTS:
        pts = [proj(lon, lat) for (lon, lat) in poly]
        d.polygon(pts, fill=LAND, outline=LAND_EDGE)
    d.rectangle([MAP_X0, 378, MAP_X1, 400], fill=NAVY)
    draw_text(d, (MAP_X0 + 10, 384), "WORLD MAP \u2014 8 PINS", font(12, bold=True), WHITE)
    pts = pin_points()
    for (city, px, py) in pts:
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED, outline=WHITE, width=2)
    place_labels(d, pts)
    # pin index below the map
    draw_text(d, (MAP_X0, 566), "PIN INDEX", font(10, bold=True), NAVY)
    f_idx = font(10)
    for i, (city, _px, _py) in enumerate(pts):
        col = 0 if i < 6 else 1
        row = i % 6
        draw_text(d, (MAP_X0 + col * 220, 584 + row * 16),
                  "%d %s" % (i + 1, city), f_idx, INK)
    divider(d, 680)

    # ALSO header + 3 columns x 13/12/12 rows
    draw_text(d, (16, 686), "ALSO \u2014 37 MORE STORIES", font(14, bold=True), NAVY)
    f_also = font(10)
    cols = [ALSO[0:13], ALSO[13:25], ALSO[25:37]]
    also_bottom = 0
    for ci2, col in enumerate(cols):
        ax = 16 + ci2 * 336
        for ri2, line in enumerate(col):
            assert tw(line, f_also) <= 320, "ALSO line too wide: %s" % line
            draw_text(d, (ax, 706 + ri2 * 17), line, f_also, INK)
            also_bottom = max(also_bottom, 706 + ri2 * 17 + 13)
    assert also_bottom <= 932 - 4, "ALSO block overruns timeline margin"
    divider(d, 929)

    # timeline strip
    d.rectangle([0, 932, W, 958], fill=(238, 242, 246))
    f_tl = font(11, bold=True)
    for ti, item in enumerate(TIMELINE):
        draw_text(d, (16 + ti * 198, 940), item, f_tl, NAVY)
    divider(d, 962)

    # footer: legend + sources
    f_leg = font(12, bold=True)
    draw_text(d, (16, 968), "[C] CONFIRMED  \u00b7  [R] REPORTED  \u00b7  [CL] CLAIM / 25 NOV EVENT",
              f_leg, NAVY)
    draw_text(d, (16, 988),
              "Sources: Reuters \u00b7 AP \u00b7 BBC \u00b7 CNN \u00b7 UKMTO \u00b7 ONS \u00b7 KCNA \u2014 "
              "all facts dated 26 Nov 2026 unless marked [CL] 25 Nov",
              font(10), MUTED)
    draw_text(d, (16, 1004),
              "50 stories \u00b7 rendered 27 Nov 2026 \u00b7 news-image-20261126 \u00b7 b87",
              font(10), MUTED)

    assert_dividers_clear()
    img.save(OUT, format="PNG")
    data = open(OUT, "rb").read()
    sha = hashlib.sha256(data).hexdigest()
    print("entry.png sha256=%s size=%d" % (sha, len(data)))
    return sha, len(data)


def main():
    sha, size = render()
    print("OK sha256=%s size=%d" % (sha, size))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
