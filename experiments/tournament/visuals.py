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
    ax.set_yticks(range(len(rs)), [r["name"] for r in rs], fontsize=13, color=INK)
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
    fig.subplots_adjust(left=0.36, right=0.95, top=0.88, bottom=0.12)
    p = OUT / f"leaderboard_round{rnd}.png"
    fig.savefig(p, facecolor=SURF); plt.close(fig)
    print("wrote", p)


if __name__ == "__main__":
    leaderboard(int(sys.argv[1]))
