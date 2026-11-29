"""Tournament of Maps: clean pictures for later (Instagram). Totals only: NO find spots in any picture.

  leaderboard_round<n>.png : every version of a round + live and tuned, win rate with its 95% range.
Run: site/pipeline/.venv/bin/python experiments/tournament/visuals.py 1
"""
import csv, sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
OUT = HERE / "visuals"; OUT.mkdir(exist_ok=True)
INK, INK2, MUTED, GRID, SURF = "#0b0b0b", "#52514e", "#8a8984", "#e4e3df", "#fcfcfb"
BLUE, ORANGE = "#2a78d6", "#eb6834"
BANNER = ("Conditions only. Never eat a wild mushroom based on this map, an app or an AI.\n"
          "Emergency 112  ·  Poison Centre 1401")


def rows(rnd):
    allr = list(csv.DictReader((HERE / "versions.csv").open()))
    return [r for r in allr if int(r["round"]) in (0, rnd)]


def leaderboard(rnd, key="ec_month", title=None):
    rs = sorted(rows(rnd), key=lambda r: float(r[key]))
    fig, ax = plt.subplots(figsize=(10.8, 13.5), dpi=100)
    fig.patch.set_facecolor(SURF); ax.set_facecolor(SURF)
    rk = key + "_range"
    for i, r in enumerate(rs):
        v = float(r[key]); lo, hi = (float(x) for x in r[rk].split("-"))
        ref = r["id"] in ("live", "tuned")
        c = ORANGE if r["id"] == "tuned" else (MUTED if r["id"] == "live" else BLUE)
        ax.plot([lo, hi], [i, i], color=c, lw=2, alpha=0.35, solid_capstyle="round")
        ax.plot(v, i, "o", ms=10, color=c, mec=SURF, mew=2, zorder=3)
        ax.text(hi + 1.2, i, f"{v:.0f}%", va="center", fontsize=13, color=INK, fontweight="bold" if ref else None)
    ax.set_yticks(range(len(rs)), [r["name"] for r in rs], fontsize=12, color=INK)
    ax.axvline(50, color=INK2, lw=1, ls=(0, (4, 3)))
    ax.text(50, len(rs) - 0.3, "coin toss", ha="center", fontsize=11, color=INK2)
    ax.set_xlim(30, 85)
    ax.set_xlabel("How often a real find beats a random forest spot (same month)", fontsize=13, color=INK2)
    ax.grid(axis="x", color=GRID, lw=1); ax.set_axisbelow(True)
    for s in ax.spines.values(): s.set_visible(False)
    ax.tick_params(length=0, colors=INK2)
    fig.suptitle(title or f"Tournament of Maps · Round {rnd}", x=0.05, ha="left", fontsize=24, fontweight="bold", color=INK, y=0.975)
    fig.text(0.05, 0.935, "Mushroom growing CONDITIONS in Cyprus · typical year inside the forest · 104 find spots\n"
             "Dot = score, line = 95% range.  Orange = lab's tuned map, grey = live map.", fontsize=12.5, color=INK2, va="top")
    fig.text(0.05, 0.02, BANNER, fontsize=12, color=INK, va="bottom",
             bbox=dict(boxstyle="round,pad=0.6", fc="#fff4d6", ec="#eda100"))
    fig.subplots_adjust(left=0.43, right=0.95, top=0.88, bottom=0.12)
    p = OUT / f"leaderboard_round{rnd}.png"
    fig.savefig(p, facecolor=SURF); plt.close(fig)
    print("wrote", p)




# ------------------------------------------------------------------ the final (added after the final ran)
def final_board():
    import json
    allr = {r["id"]: r for r in csv.DictReader((HERE / "versions.csv").open()) if r["round"] == "9"}
    fj = json.loads((HERE / "results/final.json").read_text())
    order = sorted(allr, key=lambda k: float(allr[k]["ec_month"]))
    fig, ax = plt.subplots(figsize=(10.8, 13.5), dpi=100)
    fig.patch.set_facecolor(SURF); ax.set_facecolor(SURF)
    for i, k in enumerate(order):
        gps = float(allr[k]["ec_month"]); lo, hi = (float(x) for x in allr[k]["ec_month_range"].split("-"))
        v = fj[k]["village"]["not saprotrophs"]["win"]; vv, vlo, vhi = (100 * x for x in v)
        for y, val, a, b, c in ((i + 0.14, gps, lo, hi, BLUE), (i - 0.14, vv, vlo, vhi, ORANGE)):
            ax.plot([a, b], [y, y], color=c, lw=2, alpha=0.35, solid_capstyle="round")
            ax.plot(val, y, "o", ms=11, color=c, mec=SURF, mew=2, zorder=3)
            ax.text(b + 1, y, f"{val:.0f}%", va="center", fontsize=13, color=INK)
    ax.set_yticks(range(len(order)), [allr[k]["name"] for k in order], fontsize=14, color=INK)
    ax.axvline(50, color=INK2, lw=1, ls=(0, (4, 3))); ax.text(50, len(order) - 0.45, "coin toss", ha="center", fontsize=11, color=INK2)
    ax.set_xlim(35, 85); ax.set_ylim(-0.6, len(order) - 0.3)
    ax.set_xlabel("How often a real find beats a random forest spot (same month)", fontsize=13, color=INK2)
    ax.grid(axis="x", color=GRID, lw=1); ax.set_axisbelow(True)
    for s in ax.spines.values(): s.set_visible(False)
    ax.tick_params(length=0, colors=INK2)
    ax.legend(handles=[plt.Line2D([], [], marker="o", ls="", ms=10, color=BLUE, label="104 GPS find spots (the tournament test)"),
                       plt.Line2D([], [], marker="o", ls="", ms=10, color=ORANGE, label="185 village-level finds (never seen by any version)")],
              loc="lower right", frameon=False, fontsize=12)
    fig.suptitle("Tournament of Maps · The Final", x=0.05, ha="left", fontsize=24, fontweight="bold", color=INK, y=0.975)
    fig.text(0.05, 0.935, "Mushroom growing CONDITIONS in Cyprus · typical year inside the forest\n"
             "Dot = score, line = 95% range. 4 rounds, 45 versions, 5 finalists.", fontsize=12.5, color=INK2, va="top")
    fig.text(0.05, 0.02, BANNER, fontsize=12, color=INK, va="bottom", bbox=dict(boxstyle="round,pad=0.6", fc="#fff4d6", ec="#eda100"))
    fig.subplots_adjust(left=0.36, right=0.95, top=0.88, bottom=0.12)
    fig.savefig(OUT / "leaderboard_final.png", facecolor=SURF); plt.close(fig); print("wrote leaderboard_final.png")


def rounds_summary():
    steps = [("Start", "Tuned (lab)", 59, "the lab's\nmap today"),
             ("Round 1", "Only tree cover", 62, "temperature\n+ trees carry it;\nrain adds\nnothing to WHERE"),
             ("Round 2", "Temp + trees + mixed", 67, "mixed forest\nhelps; Dec-Jan\nstart to work"),
             ("Round 3", "Mixed forest leads", 70, "'not pine' is\nthe strongest\nlayer"),
             ("Round 4", "Not Calabrian pine", 72, "it's Calabrian\npine the finds\navoid")]
    fig, ax = plt.subplots(figsize=(10.8, 13.5), dpi=100)
    fig.patch.set_facecolor(SURF); ax.set_facecolor(SURF)
    xs = range(len(steps))
    ax.bar(xs, [s[2] - 40 for s in steps], bottom=40, width=0.62, color=[ORANGE] + [BLUE] * 4, edgecolor=SURF, linewidth=2)
    for x, (r, name, v, why) in zip(xs, steps):
        ax.text(x, v + 0.8, f"{v}%", ha="center", fontsize=18, fontweight="bold", color=INK)
        ax.text(x, 41, name, ha="center", va="bottom", rotation=90, fontsize=13, color=SURF, fontweight="bold")
        ax.text(x, 37.3, why, ha="center", va="top", fontsize=11.5, color=INK2)
    ax.axhline(50, color=INK2, lw=1, ls=(0, (4, 3))); ax.text(-0.45, 50.4, "coin toss", ha="left", fontsize=11, color=INK2)
    ax.set_xticks(list(xs), [s[0] for s in steps], fontsize=14, color=INK)
    ax.set_ylim(40, 78); ax.set_ylabel("Best score so far (finds that beat a random forest spot)", fontsize=13, color=INK2)
    ax.grid(axis="y", color=GRID); ax.set_axisbelow(True); ax.tick_params(length=0, colors=INK2, pad=110, axis="x")
    for s in ax.spines.values(): s.set_visible(False)
    fig.suptitle("Tournament of Maps · Round by round", x=0.05, ha="left", fontsize=24, fontweight="bold", color=INK, y=0.975)
    fig.text(0.05, 0.935, "Each round's lessons designed the next one.\nMushroom growing CONDITIONS in Cyprus, inside the forest.",
             fontsize=12.5, color=INK2, va="top")
    fig.text(0.05, 0.02, BANNER, fontsize=12, color=INK, va="bottom", bbox=dict(boxstyle="round,pad=0.6", fc="#fff4d6", ec="#eda100"))
    fig.subplots_adjust(left=0.1, right=0.97, top=0.88, bottom=0.22)
    fig.savefig(OUT / "rounds_summary.png", facecolor=SURF); plt.close(fig); print("wrote rounds_summary.png")


def january_maps():
    """January, forest ranked against itself, for live / tuned / the champion. NO finds on it."""
    import numpy as np
    import harness as H
    from matplotlib.colors import LinearSegmentedColormap
    from versions import ROUNDS
    H.setup()
    spec = {v[0]: v[3] for r in ROUNDS.values() for v in r}
    show = [("live", "Live map"), ("tuned", "Tuned (lab)"), ("r4-not-calabrian", "Champion: not Calabrian pine")]
    stops = [(0, (35, 65, 63)), (30, (62, 107, 87)), (50, (126, 159, 85)), (65, (227, 194, 74)), (80, (255, 160, 64)), (100, (255, 90, 54))]
    cmap = LinearSegmentedColormap.from_list("shroomy", [(a / 100, tuple(c / 255 for c in rgb)) for a, rgb in stops])
    f = H.CUBE.z["forest_2018"]; rows, cols = H.CUBE.z["rows"][f], H.CUBE.z["cols"][f]
    r0, r1, c0, c1 = 242, 505, 10, 480        # Troodos and the south-west (where the finds are); north range left out
    fig, axs = plt.subplots(3, 1, figsize=(10.8, 13.5), dpi=100)
    fig.patch.set_facecolor(SURF)
    for ax, (vid, name) in zip(axs, show):
        v = H.maps(spec[vid])["month"][1][f]                      # index 1 = January
        rank = (np.argsort(np.argsort(v)) + 0.5) / len(v) * 100
        img = np.full((560, 901), np.nan); img[rows, cols] = rank
        ax.imshow(img[r0:r1, c0:c1], cmap=cmap, vmin=0, vmax=100, interpolation="nearest")
        ax.set_facecolor("#eef0ea"); ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values(): s.set_visible(False)
        ax.set_title(name, loc="left", fontsize=16, fontweight="bold", color=INK)
    fig.suptitle("January: which forest looks best?", x=0.05, ha="left", fontsize=24, fontweight="bold", color=INK, y=0.985)
    fig.text(0.05, 0.952, "Each forest square ranked against all other forest that month (orange = top, dark green = bottom).\n"
             "Typical year, mushroom growing CONDITIONS only. No find spots shown.", fontsize=12, color=INK2, va="top")
    fig.text(0.05, 0.012, BANNER, fontsize=12, color=INK, va="bottom", bbox=dict(boxstyle="round,pad=0.6", fc="#fff4d6", ec="#eda100"))
    fig.subplots_adjust(left=0.02, right=0.98, top=0.9, bottom=0.075, hspace=0.12)
    fig.savefig(OUT / "maps_january_top.png", facecolor=SURF); plt.close(fig); print("wrote maps_january_top.png")


if __name__ == "__main__":
    if sys.argv[1] == "final": final_board(); rounds_summary(); january_maps()
    else: leaderboard(int(sys.argv[1]))
