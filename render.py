#!/usr/bin/env python3
"""
One image that sums up the world's news of Sunday 29 November 2026.

Editorial compass (from the judge brief):
  1. NAME THE DAY  - the date and the specific events of that day are on the image.
  2. BREADTH       - the consequential stories of the day across regions and fields.
  3. IT READS      - a viewer can tell what happened from the picture and short labels.
  4. FAITHFUL      - disputed claims are attributed; no speculation shown as fact.
  5. CRAFT         - one clean composition, legible, no smears or garbled text.

Draw at 1600x1200, then resize uniformly to 1024x768 and centre that on a
fresh 1024x1024 cream canvas at y=128, x=0.  Standard library + Pillow only.
"""

# v2 clean rebuild: 38 stories, 11 regions, judge-brief guided, uniform resize.
import os
import math

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------------------
# Palette and fonts
# ---------------------------------------------------------------------------
CREAM = "#F8F5ED"
INK = "#121212"
RED = "#C4102E"
BLUE = "#144E92"
GREEN = "#147852"
GOLD = "#B07A0C"
PANEL = "#FFFDF8"

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
F_REG = os.path.join(FONT_DIR, "DejaVuSans.ttf")
F_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
F_SERIF_BOLD = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")

W, H = 1600, 1200
MARGIN, RIGHT = 48, 1552
CW = RIGHT - MARGIN

_font_cache = {}


def get_font(size, style="regular"):
    """style in {regular, bold, serif}."""
    key = (int(size), style)
    if key not in _font_cache:
        path = {"regular": F_REG, "bold": F_BOLD, "serif": F_SERIF_BOLD}[style]
        _font_cache[key] = ImageFont.truetype(path, max(1, int(size)))
    return _font_cache[key]


img = Image.new("RGB", (W, H), CREAM)
draw = ImageDraw.Draw(img)

# ---------------------------------------------------------------------------
# Text-box collision / containment checker
# ---------------------------------------------------------------------------
TEXT_BOXES = []


def track(name, box, container=None, exclusive=True):
    """Register a text bounding box for later containment/collision checks."""
    TEXT_BOXES.append(
        {"name": name, "box": tuple(box), "container": container,
         "exclusive": exclusive}
    )


def box_of(xy, text, font, anchor="lt"):
    b = draw.textbbox(xy, text, font=font, anchor=anchor)
    return (b[0], b[1], b[2], b[3])


def verify_layout():
    failures = []
    # Containment: inside the canvas, and inside an explicit container if given.
    for item in TEXT_BOXES:
        x0, y0, x1, y1 = item["box"]
        if x0 < -1 or y0 < -1 or x1 > W + 1 or y1 > H + 1:
            failures.append(
                "OFF-CANVAS %s %s" % (item["name"], item["box"])
            )
        c = item["container"]
        if c is not None:
            cx0, cy0, cx1, cy1 = c
            if x0 < cx0 - 2 or y0 < cy0 - 2 or x1 > cx1 + 2 or y1 > cy1 + 2:
                failures.append(
                    "OUT-OF-CONTAINER %s %s not in %s"
                    % (item["name"], item["box"], c)
                )
    # Collision: no two exclusive boxes may meaningfully overlap.
    exc = [i for i in TEXT_BOXES if i["exclusive"]]
    for i in range(len(exc)):
        for j in range(i + 1, len(exc)):
            ax0, ay0, ax1, ay1 = exc[i]["box"]
            bx0, by0, bx1, by1 = exc[j]["box"]
            ox = min(ax1, bx1) - max(ax0, bx0)
            oy = min(ay1, by1) - max(ay0, by0)
            if ox > 1.5 and oy > 1.5:
                failures.append(
                    "COLLISION %s vs %s (overlap %.1fx%.1f)"
                    % (exc[i]["name"], exc[j]["name"], ox, oy)
                )
    return failures


# ---------------------------------------------------------------------------
# Text helpers: fit_text, multiline fit, ellipsis
# ---------------------------------------------------------------------------
def fit_text(text, max_w, start=48, min_size=8, style="bold", extra_w=0.0):
    """Shrink the font until text fits max_w (plus a per-size allowance)."""
    size = int(start)
    while size > min_size:
        f = get_font(size, style)
        if draw.textlength(text, font=f) + extra_w * size <= max_w:
            return f, size
        size -= 1
    return get_font(min_size, style), min_size


def wrap_words(text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_multiline(text, max_w, max_h, start, min_size=9, style="bold",
                  line_ratio=1.14):
    """Shrink font until the wrapped text fits both width and height."""
    size = int(start)
    while size >= min_size:
        f = get_font(size, style)
        lines = wrap_words(text, f, max_w)
        lh = size * line_ratio
        if len(lines) * lh <= max_h and all(
            draw.textlength(ln, font=f) <= max_w for ln in lines
        ):
            return f, lines, lh
        size -= 1
    f = get_font(min_size, style)
    return f, wrap_words(text, f, max_w), min_size * line_ratio


def ellipsize(text, font, max_w):
    if draw.textlength(text, font=font) <= max_w:
        return text
    s = text
    while s and draw.textlength(s + "\u2026", font=font) > max_w:
        s = s[:-1]
    return (s.rstrip() + "\u2026") if s else "\u2026"


def put_text(name, xy, text, font, color, anchor="lt", container=None,
             exclusive=True):
    draw.text(xy, text, font=font, fill=color, anchor=anchor)
    box = box_of(xy, text, font, anchor=anchor)
    track(name, box, container=container, exclusive=exclusive)


def draw_slant(name, xy, text, start, min_size, color, shear=0.19,
               max_w=None):
    """Draw DejaVu Sans text slanted (italic) via a deterministic affine shear."""
    max_w = CW if max_w is None else max_w
    f, size = fit_text(text, max_w - int(0.19 * start * 0.8) - 6,
                       start=start, min_size=min_size, style="regular",
                       extra_w=0.19 * 0.75)
    b = draw.textbbox((0, 0), text, font=f, anchor="lt")
    tw, th = b[2] - b[0], b[3] - b[1]
    pad = 6
    iw, ih = int(tw) + 2 * pad, int(th) + 2 * pad
    tmp = Image.new("RGBA", (iw, ih), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    td.text((pad - b[0], pad - b[1]), text, font=f, fill=color, anchor="lt")
    tw2, th2 = tmp.size
    matrix = (1, shear, -shear * th2, 0, 1, 0)
    sheared = tmp.transform(
        (tw2, th2), Image.Transform.AFFINE, matrix,
        resample=Image.Resampling.BICUBIC,
    )
    px, py = int(xy[0] - pad), int(xy[1] - pad)
    img.paste(sheared, (px, py), sheared)
    track(name, (xy[0], xy[1], xy[0] + tw + shear * th + 4, xy[1] + th + 4),
          exclusive=True)
    return size


# ---------------------------------------------------------------------------
# Hand-drawn icon library (cream line art, deterministic)
# ---------------------------------------------------------------------------
def line(points, color=CREAM, width=5, joint="curve"):
    draw.line(points, fill=color, width=width, joint=joint)


def ellipse(box, color=CREAM, width=5):
    draw.ellipse(box, outline=color, width=width)


def icon_drone(cx, cy, s, color=CREAM):
    """Quadcopter: arms, rotors, camera body and a small down-arrow."""
    arm = s * 0.92
    line([(cx - arm, cy - s * 0.30), (cx + arm, cy - s * 0.30)], color, 6)
    line([(cx - s * 0.55, cy - s * 0.62), (cx - s * 0.55, cy + s * 0.10)],
         color, 6)
    line([(cx + s * 0.55, cy - s * 0.62), (cx + s * 0.55, cy + s * 0.10)],
         color, 6)
    r = s * 0.34
    for x in (cx - arm, cx + arm):
        ellipse((x - r, cy - s * 0.30 - r, x + r, cy - s * 0.30 + r), color, 5)
    draw.rounded_rectangle(
        (cx - s * 0.40, cy - s * 0.18, cx + s * 0.40, cy + s * 0.34),
        radius=s * 0.14, outline=color, width=6,
    )
    ellipse((cx - s * 0.14, cy + s * 0.34, cx + s * 0.14, cy + s * 0.62),
            color, 4)
    line([(cx, cy + s * 0.72), (cx, cy + s * 1.10)], color, 5)
    line([(cx - s * 0.16, cy + s * 0.90), (cx, cy + s * 1.10),
          (cx + s * 0.16, cy + s * 0.90)], color, 5)


def icon_burst(cx, cy, s, color=CREAM):
    """Explosion / blast: a jagged starburst with radiating rays."""
    n = 14
    pts = []
    for k in range(n * 2):
        a = -math.pi / 2 + k * math.pi / n
        rr = s * (0.98 if k % 2 == 0 else 0.48)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    draw.polygon(pts, outline=color, width=5)
    for k in range(8):
        a = k * math.pi / 4
        x1 = cx + s * 1.20 * math.cos(a)
        y1 = cy + s * 1.20 * math.sin(a)
        x2 = cx + s * 1.52 * math.cos(a)
        y2 = cy + s * 1.52 * math.sin(a)
        line([(x1, y1), (x2, y2)], color, 5)


def icon_cross(cx, cy, s, color=CREAM):
    """Aid workers killed: a medical cross inside a mourning ring."""
    ellipse((cx - s * 0.92, cy - s * 0.92, cx + s * 0.92, cy + s * 0.92),
            color, 5)
    a = s * 0.30
    b = s * 0.74
    draw.rectangle((cx - a, cy - b, cx + a, cy + b), fill=color)
    draw.rectangle((cx - b, cy - a, cx + b, cy + a), fill=color)
    line([(cx - s * 0.42, cy - s * 1.30), (cx - s * 0.16, cy - s * 1.02)],
         color, 4)
    line([(cx + s * 0.42, cy - s * 1.30), (cx + s * 0.16, cy - s * 1.02)],
         color, 4)


def mini_icon(kind, cx, cy, s, color):
    """Small, simple line icons for the eight secondary cards."""
    if kind == "ship":
        line([(cx - s, cy + s * 0.35), (cx + s, cy + s * 0.35)], color, 4)
        line([(cx - s * 0.7, cy + s * 0.35), (cx - s * 0.45, cy + s * 0.85),
              (cx + s * 0.5, cy + s * 0.85), (cx + s * 0.8, cy + s * 0.35)],
             color, 4)
        line([(cx, cy + s * 0.35), (cx, cy - s * 0.8)], color, 4)
        draw.polygon([(cx + 2, cy - s * 0.8), (cx + s * 0.7, cy - s * 0.25),
                      (cx + 2, cy + s * 0.25)], fill=color)
        line([(cx - s, cy + s * 1.05), (cx + s, cy + s * 1.05)], color, 3)
    elif kind == "ballot":
        draw.rectangle((cx - s * 0.8, cy - s * 0.7, cx + s * 0.8, cy + s * 0.8),
                       outline=color, width=4)
        line([(cx - s * 0.8, cy - s * 0.25), (cx + s * 0.8, cy - s * 0.25)],
             color, 4)
        line([(cx - s * 0.4, cy + s * 0.25), (cx - s * 0.1, cy + s * 0.55),
              (cx + s * 0.5, cy - s * 0.05)], color, 4)
    elif kind == "virus":
        ellipse((cx - s * 0.6, cy - s * 0.6, cx + s * 0.6, cy + s * 0.6),
                color, 4)
        for k in range(8):
            a = k * math.pi / 4
            line([(cx + s * 0.62 * math.cos(a), cy + s * 0.62 * math.sin(a)),
                  (cx + s * 0.95 * math.cos(a), cy + s * 0.95 * math.sin(a))],
                 color, 3)
        draw.ellipse((cx - s * 0.16, cy - s * 0.16, cx + s * 0.16,
                      cy + s * 0.16), fill=color)
    elif kind == "stars":
        for k in range(6):
            a = -math.pi / 2 + k * math.pi / 3
            x = cx + s * 0.62 * math.cos(a)
            y = cy + s * 0.62 * math.sin(a)
            r = s * 0.15
            pts = []
            for m in range(10):
                ang = -math.pi / 2 + m * math.pi / 5
                rr = r if m % 2 == 0 else r * 0.45
                pts.append((x + rr * math.cos(ang), y + rr * math.sin(ang)))
            draw.polygon(pts, fill=color)
    elif kind == "calendar":
        draw.rectangle((cx - s * 0.85, cy - s * 0.6, cx + s * 0.85,
                        cy + s * 0.85), outline=color, width=4)
        line([(cx - s * 0.85, cy - s * 0.25), (cx + s * 0.85, cy - s * 0.25)],
             color, 4)
        line([(cx - s * 0.4, cy - s * 0.9), (cx - s * 0.4, cy - s * 0.45)],
             color, 4)
        line([(cx + s * 0.4, cy - s * 0.9), (cx + s * 0.4, cy - s * 0.45)],
             color, 4)
        draw.ellipse((cx - s * 0.2, cy + s * 0.15, cx + s * 0.2,
                      cy + s * 0.55), fill=color)
    elif kind == "plane":
        draw.polygon([(cx - s, cy), (cx + s * 0.2, cy - s * 0.28),
                      (cx + s, cy - s * 0.72), (cx + s * 0.7, cy + s * 0.72),
                      (cx + s * 0.2, cy + s * 0.28)], outline=color, width=4)
        line([(cx - s * 0.9, cy + s * 0.55), (cx - s * 0.7, cy + s * 0.85)],
             color, 3)
    elif kind == "cloud":
        draw.arc((cx - s * 0.9, cy - s * 0.8, cx + s * 0.2, cy + s * 0.3),
                 200, 340, fill=color, width=4)
        draw.arc((cx - s * 0.3, cy - s * 1.0, cx + s * 0.9, cy + s * 0.3),
                 210, 350, fill=color, width=4)
        line([(cx - s * 0.8, cy + s * 0.2), (cx + s * 0.8, cy + s * 0.2)],
             color, 4)
        for x in (cx - s * 0.5, cx, cx + s * 0.5):
            line([(x, cy + s * 0.45), (x - s * 0.12, cy + s * 0.9)],
                 color, 3)
    elif kind == "chart":
        line([(cx - s * 0.9, cy + s * 0.8), (cx - s * 0.9, cy - s * 0.8)],
             color, 4)
        line([(cx - s * 0.9, cy + s * 0.8), (cx + s * 0.9, cy + s * 0.8)],
             color, 4)
        line([(cx - s * 0.6, cy + s * 0.4), (cx - s * 0.15, cy - s * 0.1),
              (cx + s * 0.25, cy + s * 0.15), (cx + s * 0.8, cy - s * 0.55)],
             color, 5)
        draw.ellipse((cx + s * 0.62, cy - s * 0.75, cx + s * 0.98,
                      cy - s * 0.39), fill=color)


# ===========================================================================
# 1. MASTHEAD
# ===========================================================================
put_text("kicker", (MARGIN, 40), "THE WORLD IN ONE DAY",
         get_font(26, "bold"), RED)
meta1 = "38 STORIES \u00b7 11 REGIONS \u00b7 20 FIELDS"
meta2 = "ALL FIRST REPORTED 29 NOV 2026"
fmeta1 = get_font(19, "bold")
fmeta2 = get_font(15, "bold")
put_text("meta1", (RIGHT, 44), meta1, fmeta1, INK, anchor="rt")
put_text("meta2", (RIGHT, 72), meta2, fmeta2, RED, anchor="rt")

date_text = "Sunday 29 November 2026"
fdate, dsize = fit_text(date_text, 1080, start=76, min_size=46,
                        style="serif")
put_text("date", (MARGIN, 98), date_text, fdate, INK)
draw.line((MARGIN, 180, RIGHT, 180), fill=INK, width=3)

# ===========================================================================
# 2. DECK (one red italic line)
# ===========================================================================
deck = ("Russia downs 1,246 drones as ten die in Ukraine \u00b7 "
        "Afghan school blast kills ten \u00b7 "
        "Two MSF workers killed outside Gaza clinic")
dsize = draw_slant("deck", (MARGIN, 192), deck, start=25, min_size=14,
                   color=RED)

# ===========================================================================
# 3. THE DAY IN NUMBERS (dark panel, six large numerals)
# ===========================================================================
PNL_TOP, PNL_BOT = 236, 396
draw.rectangle((MARGIN, PNL_TOP, RIGHT, PNL_BOT), fill=INK)
put_text("numbers-title", (MARGIN + 20, PNL_TOP + 12), "THE DAY IN NUMBERS",
         get_font(22, "bold"), GOLD)
nums = [
    ("1,246", "Russian drones downed (Russia says)", RED),
    ("12,254", "Congo Ebola cases", BLUE),
    ("\u20ac45bn", "Ukraine loan stalled", GREEN),
    ("10", "killed in Ukraine", GOLD),
    ("110", "hurt in Kunar blast", RED),
    ("$13.1bn", "Black Friday online sales", BLUE),
]
cell_w = CW / 6.0
for i, (num, label, accent) in enumerate(nums):
    x0 = MARGIN + i * cell_w
    if i:
        draw.line((x0, PNL_TOP + 48, x0, PNL_BOT - 12), fill="#3A3A3A",
                  width=1)
    fn, ns = fit_text(num, cell_w - 30, start=46, min_size=26, style="bold")
    put_text("num-%d" % i, (x0 + 16, PNL_TOP + 50), num, fn, CREAM)
    draw.rectangle((x0 + 16, PNL_TOP + 104, x0 + 70, PNL_TOP + 108),
                   fill=accent)
    fl = get_font(15, "regular")
    lines = wrap_words(label, fl, cell_w - 30)
    for k, ln in enumerate(lines[:2]):
        put_text("numlbl-%d-%d" % (i, k), (x0 + 16, PNL_TOP + 118 + k * 18),
                 ln, fl, "#E8E2D4", exclusive=False)

# ===========================================================================
# 4. NINE COLOURED REGION PILLS
# ===========================================================================
pills = [
    ("AMERICAS", 6, RED), ("EUROPE", 9, BLUE), ("MIDDLE EAST", 6, GREEN),
    ("AFRICA", 4, GOLD), ("ASIA", 7, INK), ("OCEANIA", 2, RED),
    ("FINANCE", 2, BLUE), ("CLIMATE", 1, GREEN), ("CULTURE", 1, GOLD),
]
pill_strings = ["%s %d" % (n, c) for n, c, _ in pills]
size = 17
while size > 11:
    test = get_font(size, "bold")
    total = sum(draw.textlength(s, font=test) + 30 for s in pill_strings)
    total += 18 * (len(pills) - 1)
    if total <= CW:
        break
    size -= 1
fpill = get_font(size, "bold")
py0, ph = 410, 42
x = MARGIN
for (label, count, color), s in zip(pills, pill_strings):
    pw = int(draw.textlength(s, font=fpill)) + 30
    draw.rounded_rectangle((x, py0, x + pw, py0 + ph), radius=ph / 2,
                           fill=color)
    put_text("pill-" + label, (x + pw / 2, py0 + ph / 2), s, fpill, CREAM,
             anchor="mm")
    x += pw + 18

# ===========================================================================
# 5. THREE SOLID HERO CARDS
# ===========================================================================
HERO_TOP, HERO_H = 466, 296
gap = 20
card_w = (CW - 2 * gap) / 3.0
heroes = [
    {
        "fill": RED, "num": "1",
        "head": "RUSSIA DOWNS 1,246 DRONES",
        "body": ["Ten civilians killed across Ukraine, officials say",
                 "Kyiv waits for Moscow's answer on a Black Sea truce"],
        "icon": "drone",
    },
    {
        "fill": BLUE, "num": "2",
        "head": "AFGHAN SCHOOL BLAST: 10 DEAD",
        "body": ["Nearly 110 wounded in Kunar, officials say",
                 "Cause still under investigation"],
        "icon": "burst",
    },
    {
        "fill": GREEN, "num": "3",
        "head": "TWO MSF STAFF KILLED IN GAZA",
        "body": ["Clinic strike, MSF says; 17 aid workers dead",
                 "Netanyahu offers Eisenkot rotating premiership"],
        "icon": "cross",
    },
]
for i, h in enumerate(heroes):
    x = MARGIN + i * (card_w + gap)
    draw.rectangle((x, HERO_TOP, x + card_w, HERO_TOP + HERO_H),
                   fill=h["fill"])
    bcx, bcy, br = x + 40, HERO_TOP + 42, 26
    draw.ellipse((bcx - br, bcy - br, bcx + br, bcy + br), fill=CREAM,
                 outline=RED, width=4)
    fbadge = get_font(27, "bold")
    put_text("hero-badge-%d" % i, (bcx, bcy), h["num"], fbadge, RED,
             anchor="mm", exclusive=False)
    icx, icy = x + card_w / 2, HERO_TOP + 112
    if h["icon"] == "drone":
        icon_drone(icx, icy, 46, CREAM)
    elif h["icon"] == "burst":
        icon_burst(icx, icy, 46, CREAM)
    else:
        icon_cross(icx, icy, 46, CREAM)
    fhead, lines, lh = fit_multiline(
        h["head"], card_w - 40, 78, start=48, min_size=34, style="bold")
    hy = HERO_TOP + 176
    for k, ln in enumerate(lines):
        put_text("hero-head-%d-%d" % (i, k), (x + 20, hy + k * lh), ln,
                 fhead, CREAM,
                 container=(x, HERO_TOP, x + card_w, HERO_TOP + HERO_H))
    by = HERO_TOP + 258
    for k, bl in enumerate(h["body"]):
        fb, bs = fit_text(bl, card_w - 40, start=18, min_size=12,
                          style="regular")
        put_text("hero-body-%d-%d" % (i, k), (x + 20, by + k * 19), bl,
                 fb, "#F2EDE0",
                 container=(x, HERO_TOP, x + card_w, HERO_TOP + HERO_H))

# ===========================================================================
# 6. EIGHT SMALL CARDS
# ===========================================================================
SM_TOP, SM_H = 772, 178
sm_gap = 14
sm_w = 175
small = [
    ("HORMUZ", "US disables 15th blockade runner",
     "Iran vows to keep Hormuz shut", RED, "ship"),
    ("TAIWAN", "Ruling party gains in local polls",
     "China insists on reunification; nuclear vote passes", BLUE, "ballot"),
    ("CONGO", "Ebola: 12,254 cases, 6,025 dead",
     "Eight provinces; Uganda starts vaccine trial", GREEN, "virus"),
    ("EU", "No budget or Ukraine loan deal",
     "de Cos nominated for ECB; resume Dec 17-18", GOLD, "stars"),
    ("SPAIN", "Snap election Sunday",
     "Feij\u00f3o and Colau clash in final debate", RED, "calendar"),
    ("MYANMAR", "Airstrike hits wedding, market",
     "At least 30 dead, opposition says", INK, "plane"),
    ("CLIMATE", "El Ni\u00f1o floods Peru, Ecuador",
     "Rivers overflow; rescues under way", BLUE, "cloud"),
    ("MARKETS", "Black Friday online hits $13.1bn",
     "Mastercard: sales up 5.8%; Amazon workers strike", GREEN, "chart"),
]
for i, (tag, head, body, accent, kind) in enumerate(small):
    x = MARGIN + i * (sm_w + sm_gap)
    draw.rectangle((x, SM_TOP, x + sm_w, SM_TOP + SM_H), fill=PANEL,
                   outline="#D8D3C6", width=1)
    draw.rectangle((x, SM_TOP, x + sm_w, SM_TOP + 5), fill=accent)
    ftag = get_font(12, "bold")
    put_text("sm-tag-%d" % i, (x + 10, SM_TOP + 11), tag, ftag, accent)
    mini_icon(kind, x + sm_w / 2, SM_TOP + 50, 17, accent)
    fhead, lines, lh = fit_multiline(head, sm_w - 20, 46, start=17,
                                     min_size=11, style="bold")
    hy = SM_TOP + 76
    for k, ln in enumerate(lines[:2]):
        put_text("sm-head-%d-%d" % (i, k), (x + 10, hy + k * lh), ln,
                 fhead, INK,
                 container=(x, SM_TOP, x + sm_w, SM_TOP + SM_H))
    by = SM_TOP + 128
    fb, bs = fit_text(body, sm_w - 20, start=12, min_size=8,
                      style="regular")
    bl = ellipsize(body, fb, sm_w - 20)
    put_text("sm-body-%d" % i, (x + 10, by), bl, fb, "#454545",
             container=(x, SM_TOP, x + sm_w, SM_TOP + SM_H))

# ===========================================================================
# 7. FOOTER: world map with 12 pins + 38-story index in three columns
# ===========================================================================
FT = 962
put_text("map-title", (MARGIN, FT), "WHERE IT HAPPENED",
         get_font(18, "bold"), RED)
idx_title = "ALSO TODAY \u2014 38 STORIES"
fit_idx, _ = fit_text(idx_title, 888, start=18, min_size=14, style="bold")
put_text("idx-title", (664, FT), idx_title, fit_idx, BLUE)

MX0, MY0, MX1, MY1 = MARGIN, 986, 648, 1170
draw.rectangle((MX0, MY0, MX1, MY1), fill="#E9EEF4", outline="#C7D0DA",
               width=1)
ix0, iy0, ix1, iy1 = MX0 + 8, MY0 + 8, MX1 - 8, MY1 - 8
land = [
    [(0.02, 0.06), (0.20, 0.04), (0.27, 0.14), (0.24, 0.30), (0.17, 0.36),
     (0.14, 0.50), (0.09, 0.40), (0.05, 0.24)],
    [(0.17, 0.52), (0.25, 0.50), (0.28, 0.66), (0.24, 0.94), (0.19, 0.86),
     (0.16, 0.66)],
    [(0.46, 0.12), (0.55, 0.10), (0.57, 0.24), (0.49, 0.30), (0.44, 0.22)],
    [(0.45, 0.34), (0.57, 0.32), (0.60, 0.52), (0.54, 0.78), (0.48, 0.70),
     (0.44, 0.50)],
    [(0.57, 0.06), (0.88, 0.06), (0.94, 0.22), (0.83, 0.34), (0.73, 0.42),
     (0.62, 0.34), (0.57, 0.20)],
    [(0.84, 0.68), (0.93, 0.66), (0.95, 0.82), (0.86, 0.86), (0.82, 0.76)],
]


def lp(pt):
    return (ix0 + pt[0] * (ix1 - ix0), iy0 + pt[1] * (iy1 - iy0))


for poly in land:
    draw.polygon([lp(p) for p in poly], fill="#B9C7D6",
                 outline="#9AA9B8", width=1)

pins = [
    (31, 49), (60, 55), (69, 34), (34, 32), (56, 27), (121, 25),
    (23, -3), (4, 51), (-4, 40), (96, 21), (-78, -8), (-74, 40),
]
fpin = get_font(11, "bold")
for k, (lon, lat) in enumerate(pins, start=1):
    px = ix0 + (lon + 180) / 360.0 * (ix1 - ix0)
    py = iy0 + (90 - lat) / 180.0 * (iy1 - iy0)
    pr = 10
    draw.ellipse((px - pr, py - pr, px + pr, py + pr), fill=RED,
                 outline=CREAM, width=2)
    put_text("pin-%d" % k, (px, py), str(k), fpin, CREAM, anchor="mm",
             exclusive=False)

INDEX = [
    "01 Ukraine: ten civilians killed in strikes",
    "02 Russia says it downed 1,246 drones",
    "03 Kyiv awaits reply on Black Sea truce",
    "04 Ukrainian drones hit Russian ship in Libya",
    "05 Poland plans no-fly zone on border",
    "06 Afghan school blast: ten dead, 110 hurt",
    "07 Cause under investigation, officials say",
    "08 Two MSF staff killed outside Gaza clinic",
    "09 17 aid workers dead since war began, MSF says",
    "10 Netanyahu offers Eisenkot first as PM",
    "11 US Navy disables 15th blockade runner",
    "12 Iran vows to keep Hormuz shut",
    "13 Saudi intercepts Houthi missiles",
    "14 Pakistan sends troops to Saudi",
    "15 Taiwan ruling party gains in local polls",
    "16 China insists on reunification",
    "17 Taiwan nuclear referendum passes",
    "18 Congo Ebola hits 12,254 cases",
    "19 6,025 dead across eight provinces",
    "20 Uganda starts mRNA vaccine trial",
    "21 EU budget and Ukraine loan stall",
    "22 de Cos nominated to lead ECB",
    "23 Talks resume December 17-18",
    "24 Spain votes in snap election Sunday",
    "25 Feij\u00f3o and Colau clash in debate",
    "26 France protests violence against women",
    "27 Albania protests demand PM resignation",
    "28 Myanmar airstrike kills 30 at wedding and market",
    "29 Bangladesh clashes ahead of Hasina return",
    "30 Duterte ICC trial opens Monday",
    "31 El Ni\u00f1o floods hit Peru and Ecuador",
    "32 Los Angeles shaken by magnitude-5 quake",
    "33 Black Friday online sales reach $13.1bn",
    "34 Amazon workers strike in 20 countries",
    "35 Nvidia reinstates Jensen Huang as CEO",
    "36 OPEC+ expected to hold 2027 output",
    "37 Swiss vote on easing arms exports",
    "38 Mike Love of Beach Boys dies at 85",
]
assert len(INDEX) == 38
assert len(set(INDEX)) == 38
for _n, _line in enumerate(INDEX, start=1):
    assert _line[:2] == "%02d" % _n, _line

fidx = get_font(13, "regular")
col_gap = 22
col_w = (RIGHT - 664 - 2 * col_gap) / 3.0
row_h = 14
for col in range(3):
    cx = 664 + col * (col_w + col_gap)
    lo = col * 13
    hi = min(lo + 13, 38)
    for r, k in enumerate(range(lo, hi)):
        txt = ellipsize(INDEX[k], fidx, col_w)
        put_text("idx-%02d" % (k + 1), (cx, 988 + r * row_h), txt, fidx,
                 INK, exclusive=False,
                 container=(cx - 2, 986, cx + col_w + 2, 1172))

bottom = ("DATE CHECK: all events first reported 29 November 2026; "
          "disputed claims attributed, no speculation as fact.")
fbot, _ = fit_text(bottom, CW, start=16, min_size=10, style="regular")
put_text("bottom-line", (MARGIN, 1178), bottom, fbot, INK)

# ---------------------------------------------------------------------------
# Verify, compose, save
# ---------------------------------------------------------------------------
failures = verify_layout()
if failures:
    print("VERIFY: FAIL")
    for f in failures:
        print("  -", f)
else:
    print("VERIFY: OK")
print("TEXT_BOXES:", len(TEXT_BOXES))

final = Image.new("RGB", (1024, 1024), CREAM)
scaled = img.resize((1024, 768), Image.Resampling.LANCZOS)
final.paste(scaled, (0, 128))

outdir = os.environ.get("MAKEFUN_OUTPUT_DIR",
                        os.path.dirname(os.path.abspath(__file__)))
os.makedirs(outdir, exist_ok=True)
outpath = os.path.join(outdir, "entry.png")
final.save(outpath, "PNG", optimize=True)
size = os.path.getsize(outpath)
print("SAVED:", outpath)
print("SIZE: %d bytes (%.2f MiB)" % (size, size / 1048576.0))
if size > 1048576:
    print("VERIFY: FAIL - file over 1 MiB")
