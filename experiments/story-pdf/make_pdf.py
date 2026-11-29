"""The fun story PDF of the two tournaments (where + when). Totals and maps only: NO find spots anywhere.
Out: reports/Shroomy-Tournaments-Story.pdf
Run: site/pipeline/.venv/bin/python experiments/story-pdf/make_pdf.py
"""
import sys, textwrap
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Rectangle, Wedge

LAB = Path(__file__).resolve().parents[2]
OUT = LAB / "reports/Shroomy-Tournaments-Story.pdf"
VIS1, VIS2 = LAB / "experiments/tournament/visuals", LAB / "experiments/weather-tournament/visuals"

for f in ("/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf", "/System/Library/Fonts/Supplemental/Verdana.ttf",
          "/System/Library/Fonts/Supplemental/Verdana Bold.ttf"):
    fm.fontManager.addfont(f)
HEAD, BODY = ["Arial Rounded MT Bold", "DejaVu Sans"], ["Verdana", "DejaVu Sans"]
plt.rcParams.update({"font.family": BODY, "font.size": 12})

CREAM, INK, INK2, GRID = "#fbf7ee", "#1d2a22", "#56615a", "#e6e0d2"
FOREST, MOSS, RAIN, SUN, CAP, GREY, RED = "#2f6b4f", "#8fb069", "#2a78d6", "#eda100", "#d9643a", "#a3a29c", "#b23a3a"
W, H = 11.69, 8.27
BANNER = "Conditions only. Never eat a wild mushroom based on this map, an app or an AI.  ·  Emergency 112  ·  Poison Centre 1401"
PAGE = [0]


def page(title, kicker="", bg=CREAM):
    fig = plt.figure(figsize=(W, H)); fig.patch.set_facecolor(bg)
    PAGE[0] += 1
    if kicker: fig.text(0.05, 0.93, kicker.upper(), fontsize=11, color=CAP, family=HEAD)
    if title: fig.text(0.05, 0.865, title, fontsize=28, color=INK, family=HEAD)
    fig.text(0.5, 0.022, BANNER, ha="center", fontsize=8.5, color="white", fontweight="bold",
             bbox=dict(boxstyle="round,pad=0.45", fc=RED, ec=RED))
    fig.text(0.965, 0.022, str(PAGE[0]), ha="right", fontsize=9, color=INK2)
    return fig


def canvas(fig):
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off"); ax.set_zorder(-1)
    ax.patch.set_alpha(0)
    return ax


def para(fig, x, y, text, width=60, size=12.5, color=INK, family=BODY, ls=1.45, **kw):
    t = "\n".join(textwrap.fill(p, width) for p in text.split("\n"))
    fig.text(x, y, t, fontsize=size, color=color, va="top", family=family, linespacing=ls, **kw)


def box(ax, x, y, w, h, fc, ec=None, r=0.18, lw=0):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec or fc, lw=lw))


def tile(ax, x, y, w, h, big, small, fc, big_size=34, fg="white"):
    box(ax, x, y, w, h, fc)
    ax.text(x + w / 2, y + h * 0.6, big, ha="center", va="center", fontsize=big_size, color=fg, family=HEAD)
    ax.text(x + w / 2, y + h * 0.22, "\n".join(textwrap.wrap(small, 22)), ha="center", va="center", fontsize=10.5, color=fg)


def mushroom(ax, x, y, s=1.0, cap=CAP, dots=True):
    ax.add_patch(Rectangle((x - 0.13 * s, y), 0.26 * s, 0.42 * s, fc="#f3e6cc", ec=INK, lw=1.2, zorder=3))
    ax.add_patch(Wedge((x, y + 0.38 * s), 0.55 * s, 0, 180, fc=cap, ec=INK, lw=1.2, zorder=4))
    if dots:
        for dx, dy, r in ((-0.25, 0.55, 0.07), (0.05, 0.72, 0.08), (0.28, 0.5, 0.06)):
            ax.add_patch(Circle((x + dx * s, y + dy * s), r * s, fc="white", ec="none", zorder=5))


def tree(ax, x, y, s=1.0, c=FOREST, pine=True):
    ax.add_patch(Rectangle((x - 0.05 * s, y), 0.1 * s, 0.25 * s, fc="#7a5a3a", zorder=2))
    if pine:
        for i, w in enumerate((0.42, 0.34, 0.24)):
            ax.add_patch(plt.Polygon([(x - w * s, y + (0.2 + 0.22 * i) * s), (x + w * s, y + (0.2 + 0.22 * i) * s),
                                      (x, y + (0.55 + 0.22 * i) * s)], fc=c, zorder=3))
    else:
        ax.add_patch(Circle((x, y + 0.55 * s), 0.36 * s, fc=c, zorder=3))


def cloud(ax, x, y, s=1.0, rain=True):
    for dx, dy, r in ((0, 0, 0.32), (0.32, 0.1, 0.38), (0.68, 0, 0.3)):
        ax.add_patch(Circle((x + dx * s, y + dy * s), r * s, fc="#c9d6e3", ec="none", zorder=3))
    if rain:
        for dx in (0.05, 0.3, 0.55, 0.8):
            ax.plot([x + dx * s, x + (dx - 0.06) * s], [y - 0.35 * s, y - 0.6 * s], color=RAIN, lw=2.5, solid_capstyle="round", zorder=2)


def arrow(ax, x0, y0, x1, y1, c=INK2, lw=2.5):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=22, color=c, lw=lw))


def hbars(fig, rect, labels, vals, colors, xmax=85, title=None, unit="%", ref=50, ref_label="coin toss", fs=12):
    ax = fig.add_axes(rect); ax.set_facecolor("none")
    y = range(len(labels))[::-1]
    ax.barh(list(y), [v for v in vals], color=colors, height=0.62, edgecolor=CREAM, linewidth=2)
    for yi, v in zip(y, vals): ax.text(v + 0.8, yi, f"{v:.0f}{unit}", va="center", fontsize=fs, color=INK, family=HEAD)
    ax.set_yticks(list(y), labels, fontsize=fs, color=INK); ax.set_xlim(0, xmax)
    if ref is not None:
        ax.axvline(ref, color=INK2, lw=1.2, ls=(0, (4, 3))); ax.text(ref, len(labels) - 0.35, ref_label, ha="center", fontsize=9.5, color=INK2)
    for s in ax.spines.values(): s.set_visible(False)
    ax.tick_params(length=0, colors=INK2); ax.set_xticks([])
    if title: ax.set_title(title, loc="left", fontsize=14, family=HEAD, color=INK)
    return ax


def image(fig, rect, path, crop=None):
    im = plt.imread(path)
    if crop: im = im[crop[0]:crop[1], crop[2]:crop[3]]
    ax = fig.add_axes(rect); ax.imshow(im); ax.axis("off")


# ====================================================================================================== pages
def p_cover(pdf):
    fig = page("", bg=FOREST); ax = canvas(fig)
    for x, s, pine in ((0.7, 1.6, True), (1.6, 1.2, False), (9.6, 1.5, True), (10.6, 1.9, True), (8.7, 1.1, False)):
        tree(ax, x, 0.55, s, "#24563f" if pine else MOSS, pine)
    for x, s, c in ((3.0, 0.9, CAP), (3.9, 0.6, SUN), (7.5, 0.75, CAP)):
        mushroom(ax, x, 0.6, s, c)
    cloud(ax, 8.6, 6.6, 1.1)
    fig.text(0.07, 0.72, "SHROOMY R&D LAB  ·  CYPRUS  ·  NOVEMBER 2026", fontsize=13, color=SUN, family=HEAD)
    fig.text(0.07, 0.6, "The Tournament\nof Maps", fontsize=54, color="white", family=HEAD, va="center", linespacing=1.05)
    fig.text(0.07, 0.4, "103 versions of our mushroom-conditions map competed.\nHere is who won, and what it taught us about\n"
             "WHERE and WHEN mushrooms show up in Cyprus.", fontsize=15, color="#e8efe5", linespacing=1.5)
    pdf.savefig(fig, facecolor=fig.get_facecolor()); plt.close(fig)


def p_why(pdf):
    fig = page("Why we did this", "the starting point"); ax = canvas(fig)
    para(fig, 0.05, 0.79, "Shroomy is a weather app for mushrooms. It shows where and when the CONDITIONS are good: "
         "forest, rain, temperature. It never says what is safe to eat.", 52, 14)
    para(fig, 0.05, 0.6, "Who it is for: walkers, nature photographers and mushroom lovers in Cyprus who want to know "
         "which forest to visit, and which week, without guessing.", 52, 13, INK2)
    tile(ax, 0.6, 1.0, 2.5, 2.0, "50%", "live map inside the forest = a coin toss", RED)
    tile(ax, 3.3, 1.0, 2.5, 2.0, "2", "big questions: WHERE in the forest? WHEN?", RAIN)
    box(ax, 6.4, 1.0, 4.7, 5.6, "white")
    ax.text(8.75, 6.1, "Our plan", ha="center", fontsize=18, family=HEAD, color=INK)
    steps = ["Make many versions of the map", "Test them all on real finds,\nthe same fair way", "Keep the winners, learn from the losers",
             "Let each round's lessons\ndesign the next round"]
    for i, s in enumerate(steps):
        yy = 5.2 - i * 1.15
        ax.add_patch(Circle((7.0, yy), 0.3, fc=CAP)); ax.text(7.0, yy, str(i + 1), ha="center", va="center", color="white", fontsize=15, family=HEAD)
        ax.text(7.5, yy, s, va="center", fontsize=12.5, color=INK)
    mushroom(ax, 6.12, 1.05, 0.42)
    pdf.savefig(fig, facecolor=CREAM); plt.close(fig)


def p_test(pdf):
    fig = page("How we judge a map: a fair game", "the test"); ax = canvas(fig)
    xs = [0.6, 3.35, 6.1, 8.85]
    heads = ["1  A real find", "2  A small circle", "3  4,000 random spots", "4  The score"]
    texts = ["A mushroom someone photographed in the forest, with GPS.",
             "25 m around the find. What does the map say there, that month?",
             "Random spots in the same forest, same month, measured the same way.",
             "How often the find beats a random spot. 50% = coin toss. 100% = perfect."]
    for x, h, t in zip(xs, heads, texts):
        box(ax, x, 3.3, 2.4, 3.0, "white")
        ax.text(x + 0.2, 5.95, h, fontsize=13, family=HEAD, color=FOREST)
        ax.text(x + 0.2, 5.55, "\n".join(textwrap.wrap(t, 22)), fontsize=11, color=INK, va="top", linespacing=1.45)
    for x in xs[:-1]: arrow(ax, x + 2.45, 4.8, x + 2.75, 4.8)
    mushroom(ax, 1.8, 3.55, 0.55)
    ax.add_patch(Circle((4.55, 3.95), 0.38, fc="none", ec=CAP, lw=2.5, ls="--")); mushroom(ax, 4.55, 3.7, 0.3)
    for i in range(28):
        ax.add_patch(Circle((6.4 + (i % 7) * 0.28, 3.55 + (i // 7) * 0.22), 0.06, fc=GREY))
    ax.text(10.05, 3.9, "72%", ha="center", fontsize=34, family=HEAD, color=CAP)
    box(ax, 0.6, 0.65, 10.65, 2.2, "#efe8d6")
    ax.text(0.85, 2.45, "Fair-play rules", fontsize=15, family=HEAD, color=INK)
    rules = ["Settings are picked on finds from 2025 and earlier. 2026 stays secret until the end.",
             "Extra checks: same height · same area · same distance from paths · leave one year / area out.",
             "Bonus exam: 185 old museum, DNA and paper records that no map ever saw.",
             "Simpler wins ties. When something is probably luck, we say so."]
    for i, r in enumerate(rules): ax.text(0.95, 2.0 - i * 0.37, "•  " + r, fontsize=11.5, color=INK)
    pdf.savefig(fig, facecolor=CREAM); plt.close(fig)


def p_loop(pdf):
    fig = page("A tournament that learns", "how the rounds worked"); ax = canvas(fig)
    cx, cy, R = 3.0, 4.35, 1.65
    labels = [("PLAN", 90, CAP), ("TEST", 0, RAIN), ("LEARN", 270, FOREST), ("NEXT", 180, SUN)]
    import math
    for name, ang, c in labels:
        x, y = cx + R * math.cos(math.radians(ang)), cy + R * math.sin(math.radians(ang))
        ax.add_patch(Circle((x, y), 0.62, fc=c)); ax.text(x, y, name, ha="center", va="center", color="white", fontsize=13, family=HEAD)
    for a0 in (70, -20, -110, 160):
        a1 = a0 - 50
        ax.add_patch(FancyArrowPatch((cx + R * math.cos(math.radians(a0)), cy + R * math.sin(math.radians(a0))),
                                     (cx + R * math.cos(math.radians(a1)), cy + R * math.sin(math.radians(a1))),
                                     connectionstyle="arc3,rad=-0.35", arrowstyle="-|>", mutation_scale=20, color=INK2, lw=2))
    mushroom(ax, cx, cy - 0.35, 0.7)
    tiles = [("9", "rounds of tests", FOREST), ("103", "map versions", CAP), ("104", "GPS finds in the forest", RAIN),
             ("318", "dated find spots, real weather", SUN), ("185", "old village-level records (bonus exam)", MOSS), ("€0", "spent", INK2)]
    for i, (b, s, c) in enumerate(tiles):
        tile(ax, 5.9 + (i % 3) * 1.85, 4.0 - (i // 3) * 2.05, 1.7, 1.85, b, s, c, big_size=28)
    para(fig, 0.05, 0.2, "Two tournaments: first WHERE (which part of the forest), then WHEN (which weeks).", 90, 12.5, INK2)
    pdf.savefig(fig, facecolor=CREAM); plt.close(fig)


def p_round1(pdf):
    fig = page("Round 1: what does each layer know about WHERE?", "tournament 1 · where"); ax = canvas(fig)
    labels = ["Tree cover", "Temperature (the right height)", "Soil moisture", "Shade", "Rain burst", "Rain, last 30 days", "Season × altitude"]
    vals = [62, 61, 56, 53, 50, 49, 48]
    cols = [FOREST, SUN, MOSS, MOSS, RAIN, RAIN, GREY]
    hbars(fig, [0.31, 0.16, 0.36, 0.6], labels, vals, cols, xmax=75, title="Each layer on its own")
    box(ax, 8.2, 4.3, 3.0, 2.2, "white"); cloud(ax, 8.6, 5.95, 0.6)
    ax.text(9.7, 5.2, "Rain = coin toss\nfor WHERE", ha="center", fontsize=14, family=HEAD, color=RAIN)
    ax.text(9.7, 4.6, "It rains about the same\nall over the forest", ha="center", fontsize=10, color=INK2)
    box(ax, 8.2, 1.4, 3.0, 2.5, "white"); tree(ax, 8.65, 2.5, 0.9); tree(ax, 9.05, 2.5, 0.8, MOSS, False)
    ax.text(10.15, 3.2, "Trees =\nnew signal", ha="center", fontsize=14, family=HEAD, color=FOREST)
    ax.text(9.7, 1.75, "Finds: 46% tree cover\nrandom spots: 32%", ha="center", fontsize=10.5, color=INK2)
    pdf.savefig(fig, facecolor=CREAM); plt.close(fig)


def p_mixed(pdf):
    fig = page("The big WHERE discovery: mixed forest", "tournament 1 · rounds 2-4"); ax = canvas(fig)
    ax2 = fig.add_axes([0.07, 0.17, 0.52, 0.58]); ax2.set_facecolor("none")
    steps = [("Tuned\n(lab today)", 59, GREY), ("+ tree\ncover", 64, MOSS), ("+ mixed\nforest", 67, FOREST), ("weights\npicked fairly", 70, FOREST),
             ("not Calabrian\npine", 72, CAP)]
    ax2.bar(range(5), [v - 40 for _, v, _ in steps], bottom=40, color=[c for *_, c in steps], width=0.66, edgecolor=CREAM, lw=2)
    for i, (_, v, _) in enumerate(steps): ax2.text(i, v + 0.7, f"{v}%", ha="center", fontsize=15, family=HEAD, color=INK)
    ax2.set_xticks(range(5), [s for s, *_ in steps], fontsize=10.5); ax2.set_ylim(40, 78); ax2.set_yticks([])
    ax2.axhline(50, color=INK2, ls=(0, (4, 3)), lw=1.2); ax2.text(-0.4, 50.6, "coin toss", fontsize=9.5, color=INK2)
    for s in ax2.spines.values(): s.set_visible(False)
    ax2.tick_params(length=0, colors=INK)
    box(ax, 7.5, 1.2, 3.75, 5.4, "white")
    for i, (pine, c) in enumerate(((True, "#24563f"), (True, "#24563f"), (True, "#24563f"))): tree(ax, 8.0 + i * 0.45, 5.35, 0.6, c, pine)
    ax.text(9.4, 5.55, "pure\nCalabrian pine", fontsize=10, color=INK2, va="center")
    for i, (pine, c) in enumerate(((True, "#24563f"), (False, MOSS), (True, "#3d7f5f"))): tree(ax, 8.0 + i * 0.45, 4.25, 0.6, c, pine)
    mushroom(ax, 9.15, 4.25, 0.28)
    ax.text(9.55, 4.5, "mixed\nforest", fontsize=11, color=FOREST, va="center", family=HEAD)
    para(fig, 0.665, 0.42, "Finds sit where pine is mixed with oak, other broadleaf trees, or black pine high up. "
         "Not one magic tree: anything that isn't pure lowland pine helps.", 30, 11)
    pdf.savefig(fig, facecolor=CREAM); plt.close(fig)


def p_checks(pdf):
    fig = page("Is it real? We tried hard to break it", "tournament 1 · checks"); ax = canvas(fig)
    checks = [("Same height only", 67, 55, "not just 'go higher'"), ("Same area only", 71, 59, "not just popular areas"),
              ("Same distance from paths", 71, 59, "not just where people walk"), ("2026 finds (kept secret)", 77, 66, "small: 20 finds"),
              ("185 old records, never seen", 70, 57, "museum, DNA, papers")]
    for i, (name, new, old, note) in enumerate(checks):
        y = 5.6 - i * 1.0
        ax.text(0.6, y + 0.15, name, fontsize=13, family=HEAD, color=INK); ax.text(0.6, y - 0.2, note, fontsize=10, color=INK2)
        for v, c, dy in ((old, GREY, 0.18), (new, CAP, -0.18)):
            ax.add_patch(Rectangle((4.4, y + dy - 0.13), (v - 40) / 40 * 5.6, 0.26, fc=c))
            ax.text(4.4 + (v - 40) / 40 * 5.6 + 0.1, y + dy, f"{v}%", va="center", fontsize=11, family=HEAD, color=INK)
    ax.plot([4.4 + 10 / 40 * 5.6] * 2, [1.0, 6.2], color=INK2, ls=(0, (4, 3)), lw=1.2); ax.text(4.4 + 10 / 40 * 5.6, 6.3, "coin toss", ha="center", fontsize=9, color=INK2)
    ax.add_patch(Rectangle((8.2, 6.65), 0.3, 0.2, fc=CAP)); ax.text(8.6, 6.75, "new forest map", va="center", fontsize=10.5)
    ax.add_patch(Rectangle((8.2, 6.35), 0.3, 0.2, fc=GREY)); ax.text(8.6, 6.45, "tuned (lab today)", va="center", fontsize=10.5)
    para(fig, 0.05, 0.12, "It wins in all 5 years and 4 of 5 areas. Finds DO hug paths (87% within 100 m), but the forest map still wins "
         "when we compare only with spots just as close to a path.", 110, 11.5, INK2)
    pdf.savefig(fig, facecolor=CREAM); plt.close(fig)


def p_maps(pdf):
    fig = page("January: what the maps think", "tournament 1 · maps"); canvas(fig)
    image(fig, [0.03, 0.08, 0.5, 0.76], VIS1 / "maps_january_top.png", crop=(110, 1260, 220, 860))
    para(fig, 0.56, 0.76, "Live map: likes the low west, misses the middle of Troodos.", 40, 13)
    para(fig, 0.56, 0.6, "Tuned: better, but still mostly 'which height'.", 40, 13)
    para(fig, 0.56, 0.46, "Forest map: lights up the mixed, dense forest of central Troodos, where January finds really are.", 40, 13, FOREST)
    para(fig, 0.56, 0.24, "January used to be a coin toss (45%). Now: 69%.", 40, 15, CAP, HEAD)
    pdf.savefig(fig, facecolor=CREAM); plt.close(fig)


def p_when(pdf):
    fig = page("Tournament 2: WHEN do mushrooms come?", "tournament 2 · when"); ax = canvas(fig)
    para(fig, 0.05, 0.79, "Real dates, Sep 2022 – Nov 2026, in two-week windows. Weather from a 9 km grid, so each area gets "
         "its own rain. We also count when people were out at all, so 'people went out' isn't mistaken for 'mushrooms came'.", 50, 12)
    labels = ["Forest × weather (new)", "Temp + season + first rain", "Tuned (lab today)", "First autumn rain only", "Temperature only",
              "Live map", "Calendar (no weather)", "Rain, last 30 days", "Rain, last 14 days", "Rain burst"]
    vals = [80, 80, 75, 72, 72, 70, 69, 68, 66, 62]
    cols = [CAP, FOREST, GREY, RAIN, SUN, GREY, GREY, RAIN, RAIN, RAIN]
    hbars(fig, [0.62, 0.12, 0.33, 0.68], labels, vals, cols, xmax=92, fs=10.5)
    box(ax, 0.6, 1.1, 5.4, 2.6, "white"); cloud(ax, 0.95, 3.0, 0.55)
    ax.text(2.0, 3.15, "The DATE of the first soaking\nrain beats any rain AMOUNT", fontsize=13.5, family=HEAD, color=RAIN, va="center")
    ax.text(0.9, 1.95, "Rain over 14, 30 or 60 days alone: weaker than\njust knowing the calendar.", fontsize=11, color=INK2, va="center")
    pdf.savefig(fig, facecolor=CREAM); plt.close(fig)


def p_timeline(pdf):
    fig = page("Rain → a few weeks → mushrooms", "tournament 2 · the season clock"); ax = canvas(fig)
    image(fig, [0.02, 0.07, 0.5, 0.78], VIS2 / "timeline.png", crop=(140, 1200, 40, 1060))
    cloud(ax, 6.6, 5.7, 0.6); arrow(ax, 7.6, 5.75, 8.4, 5.75); ax.text(9.0, 5.75, "1–2\nweeks", ha="center", va="center", fontsize=14, family=HEAD)
    arrow(ax, 9.6, 5.75, 10.2, 5.75); mushroom(ax, 10.65, 5.45, 0.5)
    para(fig, 0.56, 0.6, "Before the first soaking rain of autumn (15 mm or more): about 6 finds per 100 nature outings.", 40, 12.5)
    para(fig, 0.56, 0.45, "After it: 12–25 per 100, highest about 5–8 weeks later. Then it slowly fades.", 40, 12.5)
    para(fig, 0.56, 0.3, "On the website: \"First good autumn rain in Troodos on 28 September. Mushrooms usually follow "
         "1–3 weeks later.\"", 40, 12.5, FOREST, HEAD)
    pdf.savefig(fig, facecolor=CREAM); plt.close(fig)


def p_years(pdf):
    fig = page("Every autumn is different, and only weather sees it", "tournament 2 · two autumns"); ax = canvas(fig)
    months = ["Sep", "Oct", "Nov", "Dec", "Jan"]
    a25, a26 = [1, 2, 13, 26, 39], [5, 25, 11, None, None]
    for k, (name, vals, rain, c, x0) in enumerate((("Autumn 2025: dry", a25, "first soaking rain: 8 Dec", SUN, 0.6),
                                                     ("Autumn 2026: wet", a26, "first soaking rain: 1 Oct", RAIN, 6.0))):
        box(ax, x0, 1.15, 5.1, 5.25, "white")
        ax.text(x0 + 0.3, 5.95, name, fontsize=17, family=HEAD, color=INK)
        ax.text(x0 + 0.3, 5.5, rain, fontsize=12, color=c, family=HEAD)
        for i, (m, v) in enumerate(zip(months, vals)):
            xx = x0 + 0.55 + i * 0.95
            if v is None:
                ax.text(xx, 1.65, "not yet", ha="center", fontsize=9, color=INK2, rotation=90)
            else:
                ax.add_patch(Rectangle((xx - 0.3, 1.5), 0.6, v / 40 * 3.3, fc=c)); ax.text(xx, 1.6 + v / 40 * 3.3, str(v), ha="center", fontsize=12, family=HEAD)
            ax.text(xx, 1.2, m, ha="center", fontsize=11, color=INK2)
        ri = 3 if k == 0 else 1
        cloud(ax, x0 + 0.4 + ri * 0.95, 5.0, 0.32)
    para(fig, 0.05, 0.115, "Find spots per month (date when half the forest had its first soaking rain; some areas got rain earlier). "
         "A calendar learned from other years is a coin toss on 2026 (50%); the weather map gets 86%.", 125, 11, INK)
    pdf.savefig(fig, facecolor=CREAM); plt.close(fig)


def p_local(pdf):
    fig = page("Local weather matters", "tournament 2 · the 9 km grid"); ax = canvas(fig)
    image(fig, [0.42, 0.07, 0.57, 0.8], VIS2 / "autumn_2026.png", crop=(270, 1090, 20, 1060))
    tile(ax, 0.6, 3.9, 2.1, 2.0, "80%", "each area gets its own first-rain date", FOREST)
    tile(ax, 2.9, 3.9, 2.1, 2.0, "76%", "one date for the whole island", GREY)
    para(fig, 0.05, 0.4, "Troodos, Paphos forest and Akamas get their first soaking rain on different days. "
         "Using the local rain wins on every test.", 40, 12.5)
    para(fig, 0.05, 0.2, "Right: autumn 2026. The big rain came at the end of September; 2–3 weeks later the forest lights up.", 40, 11, INK2)
    pdf.savefig(fig, facecolor=CREAM); plt.close(fig)


def p_formula(pdf):
    fig = page("The new map: FOREST × WEATHER", "putting it together"); ax = canvas(fig)
    for x, (head, sub, c) in zip((0.6, 4.3, 8.0), (("FOREST", "mixed, dense forest at\nthe right height", FOREST),
                                                   ("WEATHER", "season started by the first\nsoaking autumn rain", RAIN),
                                                   ("MAP", "where AND when the\nconditions are good", CAP))):
        box(ax, x, 4.2, 3.1, 2.3, c)
        ax.text(x + 1.55, 5.75, head, ha="center", fontsize=24, family=HEAD, color="white")
        ax.text(x + 1.55, 4.8, sub, ha="center", fontsize=11, color="white", va="center")
    ax.text(4.0, 5.35, "×", ha="center", va="center", fontsize=40, family=HEAD, color=INK)
    ax.text(7.7, 5.35, "=", ha="center", va="center", fontsize=40, family=HEAD, color=INK)
    rows = [("Where in the forest", 50, 59, 68), ("When (timing)", 70, 75, 80), ("185 old records", 51, 57, 72)]
    for i, (name, lv, tu, nw) in enumerate(rows):
        y = 3.2 - i * 0.8
        ax.text(0.6, y, name, fontsize=13, family=HEAD, va="center")
        for j, (v, c) in enumerate(((lv, GREY), (tu, "#c8c4b8"), (nw, CAP))):
            xx = 4.2 + j * 2.3
            ax.add_patch(Rectangle((xx, y - 0.22), (v - 40) / 45 * 2.0, 0.44, fc=c))
            ax.text(xx + (v - 40) / 45 * 2.0 + 0.08, y, f"{v}%", va="center", fontsize=12, family=HEAD)
    for j, n in enumerate(("Live", "Tuned (lab)", "New map")): ax.text(4.2 + j * 2.3, 3.75, n, fontsize=11.5, color=INK2, family=HEAD)
    pdf.savefig(fig, facecolor=CREAM); plt.close(fig)


def p_honest(pdf):
    fig = page("Honest corner: how sure are we?", "no hype"); ax = canvas(fig)
    cards = [("SURE ENOUGH", FOREST, ["Forest type beats today's map on every check", "First autumn rain + season beats tuned in all 4 years",
                                       "A calendar without weather loses", "Local rain beats one island date"]),
             ("NOT SURE", SUN, ["Which forest version is best (a tie)", "The exact settings (many tie)", "How strong the weather should be (0.3–0.7 tie)"]),
             ("WEAK SPOTS", RED, ["2026 timing: only +1 over tuned", "Inside the season it can't yet tell a good week from a quiet one",
                                   "Few finds (104 GPS in the forest)", "Finds follow people: corrected in part, not fully"])]
    for i, (h, c, items) in enumerate(cards):
        x = 0.6 + i * 3.6
        box(ax, x, 1.0, 3.35, 5.5, "white"); box(ax, x, 5.7, 3.35, 0.8, c)
        ax.text(x + 1.675, 6.1, h, ha="center", va="center", fontsize=15, family=HEAD, color="white")
        yy = 5.3
        for it in items:
            t = "\n".join(textwrap.wrap(it, 26))
            ax.text(x + 0.25, yy, "•  " + t.replace("\n", "\n    "), fontsize=11, color=INK, va="top", linespacing=1.4)
            yy -= 0.3 * (t.count("\n") + 1) + 0.28
    pdf.savefig(fig, facecolor=CREAM); plt.close(fig)


def p_next(pdf):
    fig = page("What happens next", "your call"); ax = canvas(fig)
    steps = [("1", "Build forest × weather into the LAB map and watch it this winter", FOREST),
             ("2", "Check new finds as they come in: does the map light up the right weeks?", RAIN),
             ("3", "Only then, with a yes: change the live site (the exact change is ready on paper)", CAP)]
    for i, (n, t, c) in enumerate(steps):
        y = 5.6 - i * 1.35
        ax.add_patch(Circle((1.0, y), 0.42, fc=c)); ax.text(1.0, y, n, ha="center", va="center", fontsize=20, family=HEAD, color="white")
        ax.text(1.7, y, "\n".join(textwrap.wrap(t, 60)), va="center", fontsize=14, color=INK)
    box(ax, 0.6, 0.85, 10.5, 1.55, RED)
    ax.text(5.85, 1.88, "Shroomy shows CONDITIONS only.", ha="center", fontsize=17, family=HEAD, color="white")
    ax.text(5.85, 1.3, "Never eat a wild mushroom based on this map, an app or an AI.\nEmergency 112  ·  Poison Centre 1401",
            ha="center", fontsize=12, color="white", va="center")
    mushroom(ax, 10.3, 3.0, 0.8)
    pdf.savefig(fig, facecolor=CREAM); plt.close(fig)


def main():
    with PdfPages(OUT) as pdf:
        for f in (p_cover, p_why, p_test, p_loop, p_round1, p_mixed, p_checks, p_maps, p_when, p_timeline, p_years, p_local,
                  p_formula, p_honest, p_next):
            f(pdf)
        d = pdf.infodict(); d["Title"] = "The Tournament of Maps"; d["Subject"] = "Shroomy R&D: where and when mushroom conditions are good in Cyprus"
    print("wrote", OUT, PAGE[0], "pages")




# ====================================================================================================== real map pages
sys.path.insert(0, str(Path(__file__).resolve().parent))
import map_pages as MP                                                         # noqa: E402

MON = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def colorbar(fig, rect, cmap, left, right, label=""):
    import numpy as np
    ax = fig.add_axes(rect); ax.imshow(np.linspace(0, 1, 256)[None, :], aspect="auto", cmap=cmap); ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_visible(False)
    fig.text(rect[0], rect[1] - 0.012, left, fontsize=9.5, color=INK2, va="top")
    fig.text(rect[0] + rect[2], rect[1] - 0.012, right, fontsize=9.5, color=INK2, va="top", ha="right")
    if label: fig.text(rect[0] + rect[2] / 2, rect[1] + rect[3] + 0.006, label, fontsize=9.5, color=INK2, ha="center")


def p_finalists(pdf):
    fig = page("Six maps, one month: January", "the real maps we tested")
    maps = MP.finalists_january()
    for i, (name, img) in enumerate(maps):
        ax = fig.add_axes([0.04 + (i % 3) * 0.32, 0.47 - (i // 3) * 0.36, 0.3, 0.32])
        MP.draw(ax, img, title=name, fs=12)
    colorbar(fig, [0.3, 0.085, 0.4, 0.018], MP.CMAP, "bottom of the forest this month", "top of the forest this month",
             "each forest square ranked against all other forest in January")
    pdf.savefig(fig, facecolor=CREAM); plt.close(fig)


def p_ingredients(pdf):
    fig = page("What the new map is made of", "the ingredients, as maps")
    for i, (name, img, cmap, lo, hi, note) in enumerate(MP.ingredients()):
        x, y = 0.04 + (i % 2) * 0.48, 0.46 - (i // 2) * 0.38
        ax = fig.add_axes([x, y, 0.44, 0.31]); MP.draw(ax, img, cmap=cmap, vmin=lo, vmax=hi, title=name, fs=13)
        fig.text(x, y - 0.008, note, fontsize=9.5, color=INK2, va="top")
    pdf.savefig(fig, facecolor=CREAM); plt.close(fig)


def p_first_rain(pdf):
    import numpy as np
    from datetime import date as _d, timedelta as _td
    fig = page("When did the first soaking rain come?", "local weather, as maps")
    for i, (y, img) in enumerate(MP.first_rain()):
        v = img[np.isfinite(img)]; lo, hi = np.percentile(v, 1), np.percentile(v, 99)
        ax = fig.add_axes([0.04 + i * 0.48, 0.27, 0.44, 0.5])
        MP.draw(ax, img, cmap=MP.RAINMAP, vmin=lo, vmax=hi, title=f"Autumn {y}", fs=16)
        day = lambda k: (_d(y, 9, 1) + _td(days=int(k)))
        colorbar(fig, [0.06 + i * 0.48, 0.2, 0.4, 0.018], MP.RAINMAP, f"{day(lo).day} {MON[day(lo).month]} (earliest)",
                 f"{day(hi).day} {MON[day(hi).month]} (latest)", "date of the first 15 mm+ rain")
    para(fig, 0.05, 0.13, "Between years the first soak came about two months apart (early October 2026 vs early December 2025). "
         "Inside one autumn, areas differ by up to 1-3 weeks: that is why each area gets its own date on the new map.", 120, 11.5, INK)
    pdf.savefig(fig, facecolor=CREAM); plt.close(fig)


def p_two_autumns_maps(pdf):
    from datetime import date as _d
    fig = page("Same weeks, two autumns", "the new map, week by week")
    week = MP.season_weeks()
    for row, y in enumerate((2025, 2026)):
        fig.text(0.04, 0.775 - row * 0.355, f"{y}: {'dry autumn, first soak in December' if y == 2025 else 'wet end of September'}",
                 fontsize=13, family=HEAD, color=SUN if y == 2025 else RAIN)
        for k, md in enumerate(("09-29", "10-20", "11-10")):
            w, img = week(f"{y}-{md}")
            d0 = _d.fromisoformat(w["start"])
            ax = fig.add_axes([0.04 + k * 0.32, 0.44 - row * 0.355, 0.3, 0.31])
            MP.draw(ax, img, title=f"{d0.day} {MON[d0.month]} {y}", fs=11.5)
    colorbar(fig, [0.3, 0.075, 0.4, 0.018], MP.CMAP, "poor", "very good conditions", "forest × weather, week average")
    pdf.savefig(fig, facecolor=CREAM); plt.close(fig)


def p_year(pdf):
    fig = page("A year of the new map", "forest × weather, month by month")
    for i, (m, img) in enumerate(MP.year_of_new_map()):
        ax = fig.add_axes([0.035 + (i % 4) * 0.24, 0.585 - (i // 4) * 0.245, 0.225, 0.215])
        MP.draw(ax, img, title=MON[m] + (" 2025" if m == 12 else " 2026"), fs=11)
    colorbar(fig, [0.3, 0.075, 0.4, 0.016], MP.CMAP, "poor", "very good conditions", "month average, real weather Dec 2025 – Nov 2026")
    pdf.savefig(fig, facecolor=CREAM); plt.close(fig)


def main_v2():
    PAGE[0] = 0
    with PdfPages(OUT) as pdf:
        for f in (p_cover, p_why, p_test, p_loop, p_round1, p_ingredients, p_mixed, p_checks, p_maps, p_finalists, p_when,
                  p_timeline, p_years, p_two_autumns_maps, p_local, p_first_rain, p_formula, p_year, p_honest, p_next):
            f(pdf)
        d = pdf.infodict(); d["Title"] = "The Tournament of Maps"; d["Subject"] = "Shroomy R&D: where and when mushroom conditions are good in Cyprus"
    print("wrote", OUT, PAGE[0], "pages")


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    main_v2()
