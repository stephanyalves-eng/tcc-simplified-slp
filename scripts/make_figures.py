"""Redraw the study's analysis as figures in SA Design System 2.0 (docs/figures/*.png).

    python scripts/make_figures.py

Every value comes from the transcribed tables in data/ (see scripts/slpdata.py). The layout
schematics use block positions traced from Figures 24 to 26 of the article; they show the
arrangement, not exact dimensions. Figures are 2272 x 1440 px (twice the video panel).

Needs Pillow and numpy, and the fonts IBM Plex Sans, IBM Plex Mono and Newsreader.
"""

from __future__ import annotations

import math
import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from slpdata import ROOT, STEPS_EN, Study, load  # noqa: E402

OUT = ROOT / "docs" / "figures"
FW, FH, U = 2272, 1440, 2  # U: scale from the 1136 x 720 design grid

FOREST, SAGE, IVORY, BRONZE = "#06402B", "#8FAF9E", "#F6F3E8", "#C97A3A"
TEXT, MUTED, GRID, APPBG = "#2B2F2E", "#4F615A", "#E2DCCB", "#FBF9F4"
SAGE_LT = "#D5E2DA"
CITE = "Rodrigues and Moreira (2023), Revista FT 27(119). CC BY 4.0. Redrawn from"

_FONT_DIRS = [
    Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "Windows" / "Fonts",
    Path("C:/Windows/Fonts"),
    Path.home() / ".fonts",
    Path("/usr/share/fonts"),
    Path("/Library/Fonts"),
]
_fc: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def font(file: str, size: float) -> ImageFont.FreeTypeFont:
    key = (file, round(size * U))
    if key not in _fc:
        for d in _FONT_DIRS:
            hits = list(d.rglob(file)) if d.is_dir() else []
            if hits:
                _fc[key] = ImageFont.truetype(str(hits[0]), key[1])
                break
        else:
            sys.exit(f"Font {file} not found; install IBM Plex Sans/Mono and Newsreader.")
    return _fc[key]


def serif(s):
    return font("Newsreader-Medium.ttf", s)


def sans(s):
    return font("IBMPlexSans-Regular.ttf", s)


def sans_m(s):
    return font("IBMPlexSans-Medium.ttf", s)


def sans_sb(s):
    return font("IBMPlexSans-SemiBold.ttf", s)


def mono(s):
    return font("IBMPlexMono-Regular.ttf", s)


def mono_m(s):
    return font("IBMPlexMono-Medium.ttf", s)


def p(*v: float) -> tuple[float, ...]:
    """Design-grid coordinates to pixels."""
    return tuple(x * U for x in v)


def tracked(d, x, y, text, f, fill, track=0.16):
    for c in text:
        d.text((x * U, y * U), c, font=f, fill=fill)
        x += (f.getlength(c) + track * f.size) / U


def base(title: str, subtitle: str, source: str) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (FW, FH), APPBG)
    d = ImageDraw.Draw(img)
    d.text(p(40, 30), title, font=serif(32), fill=FOREST)
    d.text(p(40, 76), subtitle, font=sans(17), fill=MUTED)
    tracked(d, 40, 690, f"{CITE} {source}.".upper(), mono(11), MUTED, 0.06)
    return img, d


def save(img: Image.Image, name: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    img.save(OUT / name, optimize=True)
    print(f"  docs/figures/{name}")


# --------------------------------------------------------------------------- figures
def fig_method(s: Study) -> None:
    img, d = base(
        "Simplified SLP in six steps",
        "Muther and Wheeler's procedure as applied in the study (Section 3.17 and Section 5).",
        "Sections 3.17 and 5",
    )
    steps = [
        ("01", "Relate", "From-To chart of 6 products, percentile ratings, relationship chart of 11 activities"),
        ("02", "Space", "Area and utilities per activity (12 spaces, 85.3 m² in Table 4)"),
        ("03", "Link", "Link diagram built in three passes: A and E, then I, then O and X"),
        ("04", "Alternatives", "Three block layouts, A, B and C, drawn to scale in AutoCAD"),
        ("05", "Evaluate", "Weighted factor scores (Quadro 7) and travel distance (Table 6)"),
        ("06", "Detail", "Layout C detailed with the process flow (Figure 27)"),
    ]
    cw, gap, y0 = (1056 - 5 * 16) / 6, 16, 190
    for i, (n, t, body) in enumerate(steps):
        x = 40 + i * (cw + gap)
        last = i in (3, 4)
        d.rectangle(p(x, y0, x + cw, 540), fill=IVORY, outline=BRONZE if last else GRID, width=U)
        tracked(d, x + 16, y0 + 20, n, mono_m(14), BRONZE, 0.2)
        d.text(p(x + 16, y0 + 48), t, font=serif(26), fill=FOREST)
        yy = y0 + 100
        for ln in wrap(body, sans(16), cw - 32):
            d.text(p(x + 16, yy), ln, font=sans(16), fill=MUTED)
            yy += 23
    save(img, "fig00_simplified_slp_steps.png")


def wrap(text: str, f, width: float) -> list[str]:
    lines, cur = [], ""
    for w in text.split():
        trial = f"{cur} {w}".strip()
        if f.getlength(trial) <= width * U or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    return [*lines, cur] if cur else lines


def fig_routings(s: Study) -> None:
    img, d = base(
        "Six products, one shared route",
        "Process steps of the six most-produced items (Table 1). Every item starts with sizing, "
        "the marble saw and the bench saw.",
        "Table 1 and Quadro 4",
    )
    abbr = {
        "Dim.": 0,
        "Serra mármore": 1,
        "Serra de bancada": 2,
        "Corte detalhado": 3,
        "Col.": 4,
        "Ac.": 5,
        "Pol.": 6,
        "Arm.": 7,
    }
    x0, x1, y0 = 250, 1080, 175
    cx = [x0 + (x1 - x0) * k / 7 for k in range(8)]
    for k, name in enumerate(STEPS_EN):
        for j, ln in enumerate(wrap(name, sans_m(15), 96)):
            d.text(p(cx[k], 120 + j * 20), ln, font=sans_m(15), fill=TEXT, anchor="ma")
        d.line(p(cx[k], 172, cx[k], 640), fill=GRID, width=U)
    rowh = 76
    for i, r in enumerate(s.routings):
        y = y0 + 40 + i * rowh
        d.text(p(40, y), r["product_en"], font=sans_sb(19), fill=FOREST, anchor="lm")
        d.text(p(40, y + 24), r["product_pt"], font=sans(13), fill=MUTED, anchor="lm")
        seq = [abbr[r[f"step_{k}"]] for k in range(1, 10) if r[f"step_{k}"]]
        pts = [(cx[k], y) for k in seq]
        # repeat visits (gluing after finishing) arc below the row
        for a, b in zip(pts, pts[1:]):
            if b[0] < a[0]:
                mid = (a[0] + b[0]) / 2
                d.arc(p(b[0], y - 20, a[0], y + 26), 0, 180, fill=BRONZE, width=3 * U)
                d.text(p(mid, y + 28), "back to gluing", font=mono(11), fill=BRONZE, anchor="ma")
            else:
                d.line(p(*a, *b), fill=SAGE, width=4 * U)
        for k in sorted(set(seq)):
            shared = k <= 2
            r_ = 11
            d.ellipse(p(cx[k] - r_, y - r_, cx[k] + r_, y + r_), fill=FOREST if shared else IVORY,
                      outline=FOREST, width=3 * U)
    save(img, "fig01_product_routings.png")


def fig_from_to(s: Study) -> None:
    img, d = base(
        "From-To chart: items moved between steps",
        "Sum of items that passed each move, 6 Jul to 22 Dec 2021 (Table 2). Rows: from. Columns: to.",
        "Table 2",
    )
    x0, y0, cw, ch = 230, 170, 104, 56
    vmax = max(v for r in s.from_to for v in r if v)
    for j, name in enumerate(STEPS_EN):
        for k, ln in enumerate(wrap(name, sans_m(14), cw - 8)):
            d.text(p(x0 + j * cw + cw / 2, y0 - 46 + k * 18), ln, font=sans_m(14), fill=TEXT, anchor="ma")
    for i, row in enumerate(s.from_to):
        y = y0 + i * ch
        d.text(p(x0 - 16, y + ch / 2), STEPS_EN[i], font=sans_m(15), fill=TEXT, anchor="rm")
        for j, v in enumerate(row):
            x = x0 + j * cw
            box = p(x + 2, y + 2, x + cw - 2, y + ch - 2)
            if v is None:
                d.rectangle(box, fill=APPBG, outline=GRID, width=1)
                continue
            if v == 0:
                d.rectangle(box, fill=IVORY, outline=GRID, width=1)
                d.text(p(x + cw / 2, y + ch / 2), "0", font=mono(14), fill=GRID, anchor="mm")
                continue
            a = 0.25 + 0.75 * v / vmax
            fill = blend(FOREST, SAGE_LT, a)
            d.rectangle(box, fill=fill)
            d.text(p(x + cw / 2, y + ch / 2), f"{v:g}", font=mono_m(19),
                   fill=IVORY if a > 0.5 else FOREST, anchor="mm")
    d.text(p(x0, y0 + 8 * ch + 22), "Blank cells: not applicable in the published table (\"-\").",
           font=sans(14), fill=MUTED)
    save(img, "fig02_from_to_chart.png")


def blend(c1: str, c2: str, a: float) -> tuple[int, int, int]:
    h = lambda c: tuple(int(c.lstrip("#")[i : i + 2], 16) for i in (0, 2, 4))  # noqa: E731
    x, y = h(c1), h(c2)
    return tuple(round(y[i] + (x[i] - y[i]) * a) for i in range(3))  # type: ignore[return-value]


RATING_FILL = {"A": BRONZE, "E": FOREST, "I": SAGE, "O": SAGE_LT, "U": IVORY, "X": TEXT}
RATING_INK = {"A": IVORY, "E": IVORY, "I": FOREST, "O": FOREST, "U": GRID, "X": IVORY}


def fig_percentiles(s: Study) -> None:
    img, d = base(
        "Percentiles turn flows into closeness ratings",
        "The nine non-zero flows of Table 2, cut at the 20th, 40th, 60th and 80th percentiles "
        "(Excel PERCENTIL). Each rating matches Table 3.",
        "Section 5.1 and Tables 2 and 3",
    )
    flows = []
    for i, row in enumerate(s.from_to):
        for j, v in enumerate(row):
            if v:
                flows.append((v, f"{STEPS_EN[i]} to {STEPS_EN[j].lower()}", s.rel_prod[i][j]))
    flows.sort(key=lambda f: -f[0])
    ax0, ax1, y0, rh = 360, 1000, 190, 46
    xs = lambda v: ax0 + (ax1 - ax0) * v / 300  # noqa: E731
    yb = y0 + len(flows) * rh
    bands = [(0, s.percentiles[0.2], "U"), (s.percentiles[0.2], s.percentiles[0.4], "O"),
             (s.percentiles[0.4], s.percentiles[0.6], "I"), (s.percentiles[0.6], s.percentiles[0.8], "E"),
             (s.percentiles[0.8], 300, "A")]
    for a, b, r in bands:
        d.rectangle(p(xs(a), yb + 8, xs(b), yb + 20), fill=RATING_FILL[r] if r != "U" else GRID)
    for a, b, r in bands:
        cx = (xs(a) + xs(b)) / 2 if r != "O" else xs(a) - 8
        d.text(p(cx, yb + 30), r, font=sans_sb(16), fill=FOREST, anchor="ma")
    for v in range(0, 301, 50):
        d.text(p(xs(v), yb + 58), str(v), font=mono(13), fill=MUTED, anchor="ma")
    for k, v in sorted(s.percentiles.items()):
        x = xs(v)
        for yy in range(int(y0 - 10), int(yb + 8), 10):
            d.line(p(x, yy, x, yy + 5), fill=MUTED, width=U)
        hi = k in (0.2, 0.6)
        d.text(p(x + (-6 if k == 0.2 else 6), y0 - (44 if hi else 24)), f"P{k:g} = {v:.2f}",
               font=mono_m(13), fill=TEXT, anchor="ra" if k == 0.2 else "la")
    for n, (v, lab, r) in enumerate(flows):
        y = y0 + n * rh + rh / 2
        d.line(p(ax0, y, xs(v), y), fill=GRID, width=U)
        d.text(p(ax0 - 16, y), lab, font=sans(15), fill=TEXT, anchor="rm")
        x = xs(v)
        d.ellipse(p(x - 10, y - 10, x + 10, y + 10), fill=RATING_FILL[r], outline=FOREST, width=U)
        d.text(p(x + 18, y), f"{v:g}  {r}", font=mono_m(14), fill=FOREST, anchor="lm")
    save(img, "fig03_percentile_ratings.png")


def fig_relationship(s: Study) -> None:
    img, d = base(
        "Relationship chart: 11 activities, 55 pairs",
        "Closeness rating and reason code for each pair, as drawn in Figure 20. Reasons: 2 materials, "
        "3 people, 4 supervision, 6 noise and dirt.",
        "Figure 20 and Quadro 6",
    )
    n = 11
    x0, y0, c = 300, 150, 46
    for i in range(1, n + 1):
        d.text(p(x0 - 14, y0 + (i - 1) * c + c / 2), f"{s.name(i)}  {i}", font=sans_m(15), fill=TEXT, anchor="rm")
        d.text(p(x0 + (i - 1) * c + c / 2, y0 - 12), str(i), font=mono_m(14), fill=MUTED, anchor="ms")
    for (a, b), (r, code) in s.chart.items():
        # lower triangle: row b, column a
        x, y = x0 + (a - 1) * c, y0 + (b - 1) * c
        d.rectangle(p(x + 2, y + 2, x + c - 2, y + c - 2), fill=RATING_FILL[r], outline=GRID, width=1)
        d.text(p(x + c / 2, y + c / 2 + (0 if not code else -4)), r, font=sans_sb(18), fill=RATING_INK[r], anchor="mm")
        if code:
            d.text(p(x + c - 6, y + c - 4), str(code), font=mono(11), fill=RATING_INK[r], anchor="rs")
    for i in range(1, n + 1):
        x, y = x0 + (i - 1) * c, y0 + (i - 1) * c
        d.rectangle(p(x + 2, y + 2, x + c - 2, y + c - 2), fill=APPBG, outline=GRID, width=1)
    # legend
    lx, ly = 860, 160
    names = {"A": "Absolutely necessary", "E": "Especially important", "I": "Important",
             "O": "Ordinary", "U": "Unimportant", "X": "Undesirable"}
    from collections import Counter

    cnt = Counter(r for r, _ in s.chart.values())
    d.text(p(lx, ly - 4), "Rating    pairs in chart", font=mono(12), fill=MUTED)
    for k, r in enumerate("AEIOUX"):
        y = ly + 26 + k * 46
        d.rectangle(p(lx, y, lx + 34, y + 34), fill=RATING_FILL[r], outline=GRID, width=1)
        d.text(p(lx + 17, y + 17), r, font=sans_sb(16), fill=RATING_INK[r], anchor="mm")
        d.text(p(lx + 46, y + 8), names[r], font=sans(14), fill=TEXT)
        d.text(p(lx + 250, y + 8), str(cnt.get(r, 0)), font=mono_m(14), fill=TEXT, anchor="ra")
    for k, ln in enumerate(wrap("Quadro 5 of the article prints O = 6, U = 39 and X = 4. The counts above are "
                                 "read from the chart itself.", sans(13), 250)):
        d.text(p(lx, ly + 26 + 6 * 46 + 10 + k * 19), ln, font=sans(13), fill=MUTED)
    save(img, "fig04_relationship_chart.png")


def fig_space(s: Study) -> None:
    img, d = base(
        "Space requirements per activity",
        "Area assigned to each activity in Table 4. The shop covers 205 m², of which 96 m² is production "
        "area (Section 4.3).",
        "Table 4 and Section 4.3",
    )
    acts = sorted(s.activities, key=lambda a: int(a["id"]))
    x0, x1, y0, rh = 330, 1000, 140, 41
    vmax = 20
    for v in range(0, 21, 5):
        x = x0 + (x1 - x0) * v / vmax
        d.line(p(x, y0 - 6, x, y0 + 12 * rh), fill=GRID, width=1)
        d.text(p(x, y0 + 12 * rh + 6), f"{v} m²", font=mono(13), fill=MUTED, anchor="ma")
    for k, a in enumerate(acts):
        i, v = int(a["id"]), float(a["area_m2"])
        y = y0 + k * rh + rh / 2
        prod = i <= 7
        d.text(p(x0 - 14, y), f"{a['activity_en']}  {i}", font=sans(15), fill=TEXT, anchor="rm")
        d.rectangle(p(x0, y - 13, x0 + (x1 - x0) * v / vmax, y + 13), fill=FOREST if prod else SAGE)
        d.text(p(x0 + (x1 - x0) * v / vmax + 10, y), f"{v:g}", font=mono_m(14), fill=TEXT, anchor="lm")
    d.rectangle(p(x0, 650, x0 + 16, 666), fill=FOREST)
    d.text(p(x0 + 24, 658), "production steps 1 to 7", font=sans(14), fill=TEXT, anchor="lm")
    d.rectangle(p(x0 + 230, 650, x0 + 246, 666), fill=SAGE)
    d.text(p(x0 + 254, 658), "storage and support", font=sans(14), fill=TEXT, anchor="lm")
    save(img, "fig05_space_requirements.png")


LINK = {"A": (BRONZE, 6), "E": (FOREST, 4), "I": (SAGE, 3), "O": (MUTED, 1.5)}


def draw_layout(d, s: Study, key: str, box, flow: bool = False, links: bool = True,
                label_size: float = 15, legs: dict | None = None) -> dict[int, tuple[float, float]]:
    """Schematic of one layout inside box (design units). Returns block centers."""
    bx0, by0, bx1, by1 = box
    bw, bh = bx1 - bx0, by1 - by0
    d.rectangle(p(bx0, by0, bx1, by1), fill=IVORY)
    cen = {}
    for i, (x, y, w, h) in s.positions[key].items():
        r = (bx0 + x * bw, by0 + y * bh, bx0 + (x + w) * bw, by0 + (y + h) * bh)
        prod = i <= 7
        d.rectangle(p(*r), fill=SAGE_LT if prod else APPBG, outline=SAGE if prod else GRID, width=U)
        cen[i] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    d.rectangle(p(bx0, by0, bx1, by1), outline=FOREST, width=2 * U)
    if links:
        for (a, b), (rt, _) in s.chart.items():
            if rt in LINK and a in cen and b in cen:
                col, wd = LINK[rt]
                d.line(p(*cen[a], *cen[b]), fill=col, width=round(wd * U))
    if flow:
        seq = [9, 1, 2, 3, 4, 5, 6, 7, 8]
        for a, b in zip(seq, seq[1:]):
            hot = legs and (a, b) in legs
            arrow(d, cen[a], cen[b], BRONZE if hot else FOREST, 5 if hot else 2.5)
            if hot:
                mx, my = (cen[a][0] + cen[b][0]) / 2, (cen[a][1] + cen[b][1]) / 2
                t = f"{legs[(a, b)]:.2f} m"
                tw = mono_m(13).getlength(t) / U
                d.rounded_rectangle(p(mx - tw / 2 - 7, my - 12, mx + tw / 2 + 7, my + 12), radius=8 * U,
                                    fill=APPBG, outline=BRONZE, width=U)
                d.text(p(mx, my), t, font=mono_m(13), fill=BRONZE, anchor="mm")
    for i, (x, y) in cen.items():
        r = label_size * 0.95
        d.ellipse(p(x - r, y - r, x + r, y + r), fill=APPBG, outline=FOREST, width=U)
        d.text(p(x, y), str(i), font=sans_sb(label_size), fill=FOREST, anchor="mm")
    return cen


def arrow(d, a, b, col, wd):
    ax, ay = a
    bx, by = b
    ang = math.atan2(by - ay, bx - ax)
    # stop short of the node circles
    ax, ay = ax + 16 * math.cos(ang), ay + 16 * math.sin(ang)
    bx, by = bx - 18 * math.cos(ang), by - 18 * math.sin(ang)
    d.line(p(ax, ay, bx, by), fill=col, width=round(wd * U))
    hl = 12
    pts = [(bx, by), (bx - hl * math.cos(ang - 0.45), by - hl * math.sin(ang - 0.45)),
           (bx - hl * math.cos(ang + 0.45), by - hl * math.sin(ang + 0.45))]
    d.polygon([p(*q) for q in pts], fill=col)


def fig_layouts(s: Study) -> None:
    img, d = base(
        "Three alternative block layouts",
        "Schematics traced from Figures 24 to 26, with the A, E, I and O links of the relationship chart "
        "(X links omitted). Not to scale.",
        "Figures 24 to 26, Quadro 7 and Table 6",
    )
    w, gap, top = 300, 46, 130
    hgt = w * 547 / 427
    for k, key in enumerate("ABC"):
        x = 40 + 30 + k * (w + gap)
        draw_layout(d, s, key, (x, top + 34, x + w, top + 34 + hgt), label_size=12)
        best = key == "C"
        d.text(p(x, top), f"Layout {key}", font=serif(24), fill=BRONZE if best else FOREST)
        d.text(p(x + w, top + 6), f"{s.total(key)} pts  ·  {s.distance(key):.2f} m", font=mono_m(14),
               fill=BRONZE if best else MUTED, anchor="ra")
    lx = 40 + 30
    for k, (r, (col, wd)) in enumerate(LINK.items()):
        x = lx + k * 150
        d.line(p(x, 651, x + 40, 651), fill=col, width=round(wd * U))
        d.text(p(x + 50, 651), {"A": "A link", "E": "E link", "I": "I link", "O": "O link"}[r],
               font=sans(13), fill=TEXT, anchor="lm")
    d.text(p(lx + 620, 640), "1 sizing  2 marble saw  3 bench saw  4 detailed cut  5 gluing  6 finishing",
           font=sans(12), fill=MUTED, anchor="lm")
    d.text(p(lx + 620, 662), "7 polishing  8 storage  9 office  10 break room  11 restroom",
           font=sans(12), fill=MUTED, anchor="lm")
    save(img, "fig06_layout_alternatives.png")


def fig_evaluation(s: Study) -> None:
    img, d = base(
        "Evaluation: weighted factors and travel distance",
        "Score = factor weight x rating value (A 4, E 3, I 2, O 1). Distances measured in AutoCAD "
        "between activity centers.",
        "Quadros 7 and 8, Table 6",
    )
    x0, y0, rh = 40, 150, 62
    cols = [x0 + 430, x0 + 520, x0 + 610]
    d.text(p(x0, y0 - 30), "Factor", font=mono_m(13), fill=MUTED)
    d.text(p(x0 + 370, y0 - 30), "Weight", font=mono_m(13), fill=MUTED, anchor="ma")
    for c, key in zip(cols, "ABC"):
        d.text(p(c + 30, y0 - 30), key, font=mono_m(14), fill=BRONZE if key == "C" else MUTED, anchor="ma")
    facs = [r for r in s.evaluation if r["factor_no"] != "total"]
    for i, r in enumerate(facs):
        y = y0 + i * rh
        d.line(p(x0, y - 8, x0 + 690, y - 8), fill=GRID, width=1)
        for k, ln in enumerate(wrap(r["factor_en"], sans(16), 320)):
            d.text(p(x0, y + k * 22), ln, font=sans(16), fill=TEXT)
        d.text(p(x0 + 370, y), r["weight"], font=mono_m(16), fill=TEXT, anchor="ma")
        for c, key in zip(cols, "ABC"):
            rt, sc = r[f"rating_{key}"], r[f"score_{key}"]
            d.rectangle(p(c, y - 2, c + 26, y + 24), fill=RATING_FILL[rt])
            d.text(p(c + 13, y + 11), rt, font=sans_sb(14), fill=RATING_INK[rt], anchor="mm")
            d.text(p(c + 64, y + 11), sc, font=mono_m(16), fill=TEXT, anchor="rm")
    y = y0 + 5 * rh
    d.line(p(x0, y - 8, x0 + 690, y - 8), fill=FOREST, width=2 * U)
    d.text(p(x0, y + 4), "Total", font=sans_sb(18), fill=FOREST)
    for c, key in zip(cols, "ABC"):
        d.text(p(c + 64, y + 14), str(s.total(key)), font=serif(28),
               fill=BRONZE if key == "C" else FOREST, anchor="rm")
    # distances
    dx0, dx1 = 790, 1090
    d.text(p(dx0, y0 - 30), "Travel distance, 4 legs (m)", font=mono_m(13), fill=MUTED)
    vmax = 40
    for k, key in enumerate("ABC"):
        yy = y0 + 20 + k * 90
        v = s.distance(key)
        d.text(p(dx0, yy), f"Layout {key}", font=sans_m(16), fill=TEXT)
        d.rectangle(p(dx0, yy + 30, dx0 + (dx1 - dx0) * v / vmax, yy + 58),
                    fill=BRONZE if key == "C" else SAGE)
        d.text(p(dx0 + (dx1 - dx0) * v / vmax - 8, yy + 44), f"{v:.2f}", font=mono_m(15),
               fill=IVORY if key == "C" else FOREST, anchor="rm")
    legs = [r for r in s.distances if r["leg"] != "total"]
    yy = y0 + 300
    d.text(p(dx0, yy), "Leg       A      B      C", font=mono_m(13), fill=MUTED)
    for k, r in enumerate(legs):
        d.text(p(dx0, yy + 26 + k * 24),
               f"{r['from_id']:>2} > {r['to_id']:<2}  {float(r['layout_A_m']):5.2f}  "
               f"{float(r['layout_B_m']):5.2f}  {float(r['layout_C_m']):5.2f}", font=mono(13), fill=TEXT)
    save(img, "fig07_layout_evaluation.png")


def fig_layout_c(s: Study) -> None:
    img, d = base(
        "Proposed: Layout C and its process flow",
        "Process sequence from the office (9) through steps 1 to 8 on the Layout C schematic. Bronze legs are the four distances "
        "measured in Table 6.",
        "Figures 26 and 27, Table 6",
    )
    w = 400
    hgt = w * 547 / 427
    x = 90
    legs = {(int(r["from_id"]), int(r["to_id"])): float(r["layout_C_m"]) for r in s.distances
            if r["leg"] != "total"}
    draw_layout(d, s, "C", (x, 130, x + w, 130 + hgt), flow=True, links=False, label_size=15, legs=legs)
    tx = 580
    rows_ = [
        ("Office 9 to sizing 1", "The service order starts every job (pull system)."),
        ("Steps 1, 2 and 3", "Sizing, marble saw and bench saw sit together: two A links and the "
                      "heaviest flow, 283 items each."),
        ("Steps 4 to 7", "Detailed cutting, gluing, finishing and polishing as separate stations, "
                          "a cell-like arrangement."),
        ("Step 7 to 8", "Finished pieces go to storage before delivery."),
        ("Away from 9 and 10", "Office and break room kept apart from dust and noise (X, reason 6)."),
    ]
    y = 140
    for h_, body in rows_:
        d.text(p(tx, y), h_, font=sans_sb(17), fill=FOREST)
        y += 28
        for ln in wrap(body, sans(15), 500):
            d.text(p(tx, y), ln, font=sans(15), fill=MUTED)
            y += 22
        y += 18
    d.text(p(tx, y + 6), f"{s.total('C')} points  ·  {s.distance('C'):.2f} m", font=serif(34), fill=BRONZE)
    d.text(p(tx, y + 54), "Proposed in the study; implementation is not reported.", font=sans_m(15),
           fill=TEXT)
    save(img, "fig08_layout_c_flow.png")


def main() -> None:
    s = load()
    for f in (fig_method, fig_routings, fig_from_to, fig_percentiles, fig_relationship, fig_space,
              fig_layouts, fig_evaluation, fig_layout_c):
        f(s)


if __name__ == "__main__":
    main()
