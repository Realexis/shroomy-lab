"""Weather tournament pictures (Instagram-ready). Totals and maps only: NO find spots. Safety banner on each.
  timeline.png       finds per 100 outings, by weeks after the season's first 15 mm rain (island middle)
  leaderboard.png    best timing score per round + the final map
  autumn_2026.png    the final map lighting up in autumn 2026, week by week
Run: site/pipeline/.venv/bin/python experiments/weather-tournament/visuals.py
"""
import csv, importlib.util, json, sys
from datetime import date, timedelta
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent; LAB = HERE.parents[1]
OUT = HERE / "visuals"; OUT.mkdir(exist_ok=True)
INK, INK2, GRID, SURF, BLUE, ORANGE, MUTED = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb", "#2a78d6", "#eb6834", "#8a8984"
BANNER = "Conditions only. Never eat a wild mushroom based on this map, an app or an AI.\nEmergency 112  ·  Poison Centre 1401"


def frame(title, sub):
    fig = plt.figure(figsize=(10.8, 13.5), dpi=100); fig.patch.set_facecolor(SURF)
    fig.suptitle(title, x=0.05, ha="left", fontsize=24, fontweight="bold", color=INK, y=0.975)
    fig.text(0.05, 0.935, sub, fontsize=12.5, color=INK2, va="top")
    fig.text(0.05, 0.02, BANNER, fontsize=12, color=INK, va="bottom", bbox=dict(boxstyle="round,pad=0.6", fc="#fff4d6", ec="#eda100"))
    return fig


def style(ax):
    ax.set_facecolor(SURF); ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
    for s in ax.spines.values(): s.set_visible(False)
    ax.tick_params(length=0, colors=INK2)


def timeline():
    sys.path.insert(0, str(HERE)); import when as W
    W.setup(); D = W.DATA
    age = W.first_soak_age(15)[D.rand]
    # island middle: days since the first 15 mm; "before" (-1) while less than half the forest has had it
    started = (age >= 0).mean(axis=0)
    with np.errstate(all="ignore"): med = np.nanmedian(np.where(age >= 0, age, np.nan), axis=0)
    med = np.where(started >= 0.5, med, -7.0)
    di = {d: i for i, d in enumerate(D.days)}
    def bin_of(dstr):
        d = date.fromisoformat(dstr)
        if d not in di or d.month in (5, 6, 7, 8): return None
        a = med[di[d]]
        return None if not np.isfinite(a) else int(a // 7) + 1           # bar 0 = before the first rain
    finds = [bin_of(r["date"]) for r in W.sim.finds() if r["tier"] in ("exact", "candidate")]
    tree = [bin_of(r["date"]) for r in W.sim.finds() if r["tier"] in ("exact", "candidate") and r["grows"] == "tree mushroom"]
    e = json.load(open(LAB / "data/finds/raw/effort.json")); outs = {(x["u"], x["d"]) for x in e}
    eff = [bin_of(d) for _, d in outs]
    K = 17
    cnt = lambda xs: np.bincount([x for x in xs if x is not None and x < K], minlength=K)[:K]
    cf, ct, ce = cnt(finds), cnt(tree), cnt(eff)
    rate = 100 * cf / np.maximum(ce, 1); rt = 100 * ct / np.maximum(ce, 1)
    fig = frame("Rain → a few weeks → mushrooms",
                "Mushroom finds per 100 nature outings, by weeks after the autumn's first soaking rain (15 mm+)\n"
                "Cyprus, autumns 2022–2026, real weather. Outings = when people were out recording anything.")
    ax = fig.add_axes([0.1, 0.2, 0.86, 0.66]); style(ax)
    x = np.arange(K)
    ax.bar(x, rate, width=0.78, color=BLUE, edgecolor=SURF, linewidth=2, label="all mushrooms")
    ax.bar(x, rt, width=0.78, color=ORANGE, edgecolor=SURF, linewidth=2, label="tree mushrooms")
    ax.axvline(0.5, color=INK2, lw=1.5, ls=(0, (4, 3))); ax.text(0.6, max(rate.max(), 1) * 1.02, "first soaking rain", fontsize=12, color=INK2)
    ax.set_xticks(x, ["before"] + [str(i) for i in x[1:] - 1], fontsize=12); ax.set_xlim(-0.6, K - 0.4)
    ax.set_xlabel("weeks after the first soaking rain of autumn", fontsize=13, color=INK2)
    ax.set_ylabel("finds per 100 outings", fontsize=13, color=INK2)
    ax.legend(frameon=False, fontsize=12, loc="upper right")
    fig.text(0.1, 0.125, "Before the first soaking rain: about 6 finds per 100 outings. After it: 12–25, highest 5–8 weeks later.\n"
             "Tree mushrooms come later than the rest. Small numbers: one autumn can move a bar a lot.", fontsize=12, color=INK2)
    fig.savefig(OUT / "timeline.png", facecolor=SURF); plt.close(fig)
    summary = {"weeks": list(map(int, x)), "finds": cf.tolist(), "tree": ct.tolist(), "outings": ce.tolist()}
    (HERE / "results/timeline.json").write_text(json.dumps(summary))
    print("wrote timeline.png", summary)


def leaderboard():
    rows = list(csv.DictReader((HERE / "versions.csv").open()))
    by = {}
    for r in rows: by.setdefault(int(r["round"]), []).append(r)
    steps = [("Live", 70, MUTED), ("Tuned (lab)", 75, ORANGE), ("Calendar, fair\n(no weather)", 69, MUTED)]
    for rnd, lab in ((1, "R1: first\nautumn rain"), (2, "R2"), (3, "R3: temp + season\n+ first rain"), (4, "R4")):
        pool = [r for r in by[rnd] if "cal" not in r["id"]]      # calendar versions left out: they learned from finds
        best = max(pool, key=lambda r: float(r["effort_busy"])); steps.append((lab, float(best["effort_busy"]), BLUE))
    steps.append(("FINAL\nforest × weather", 80, "#1baf7a"))
    fig = frame("Weather tournament · When do mushrooms come?",
                "Real dates 2022–2026, two-week windows, 280 find spots in busy windows.\n"
                "Score = how highly the map rates the find's two weeks vs other weeks at the same spot (50% = coin toss).")
    ax = fig.add_axes([0.1, 0.22, 0.86, 0.64]); style(ax)
    x = np.arange(len(steps))
    ax.bar(x, [s[1] - 40 for s in steps], bottom=40, color=[s[2] for s in steps], width=0.66, edgecolor=SURF, linewidth=2)
    for i, (n, v, _) in enumerate(steps): ax.text(i, v + 0.6, f"{v:.0f}%", ha="center", fontsize=15, fontweight="bold", color=INK)
    ax.set_xticks(x, [s[0] for s in steps], fontsize=11, color=INK); ax.set_ylim(40, 88)
    ax.axhline(50, color=INK2, lw=1, ls=(0, (4, 3))); ax.text(-0.45, 50.5, "coin toss", fontsize=11, color=INK2)
    fig.text(0.1, 0.13, "Weather beats the usual calendar: in 2026 the season came early (wet October) and only the weather saw it.\n"
             "Rain amount alone knows little; the date of the FIRST soaking rain knows a lot.", fontsize=12, color=INK2)
    fig.savefig(OUT / "leaderboard.png", facecolor=SURF); plt.close(fig); print("wrote leaderboard.png")


def autumn():
    from matplotlib.colors import LinearSegmentedColormap
    V = LAB / "experiments/sim-2026/viewer/data"
    meta = json.loads((V / "season_meta.json").read_text())
    sq = np.load(LAB / "experiments/sim-2026/results/squares.npz")
    a = np.fromfile(V / "season_final.bin", "uint8").reshape(len(meta["weeks"]), -1)
    fo = np.fromfile(V / "season_forest.bin", "uint8").astype(bool)
    stops = [(0, (35, 65, 63)), (30, (62, 107, 87)), (50, (126, 159, 85)), (65, (227, 194, 74)), (80, (255, 160, 64)), (100, (255, 90, 54))]
    cmap = LinearSegmentedColormap.from_list("s", [(p / 100, tuple(c / 255 for c in rgb)) for p, rgb in stops])
    want = ["2026-09-07", "2026-09-28", "2026-10-19", "2026-11-09"]
    wi = [next(i for i, w in enumerate(meta["weeks"]) if w["start"] >= d) for d in want]
    fig = frame("Autumn 2026: the forest lights up after rain",
                "Forest × weather map, week by week (mushroom growing CONDITIONS). No find spots shown.")
    for k, i in enumerate(wi):
        ax = fig.add_axes([0.03 + (k % 2) * 0.48, 0.5 - (k // 2) * 0.36, 0.46, 0.34])
        img = np.full((560, 901), np.nan); m = fo
        img[sq["rows"][m], sq["cols"][m]] = a[i][m]
        ax.imshow(img[242:505, 10:480], cmap=cmap, vmin=0, vmax=100, interpolation="nearest")
        ax.set_facecolor("#eef0ea"); ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values(): s.set_visible(False)
        w = meta["weeks"][i]; d0 = date.fromisoformat(w["start"])
        ax.set_title(f"{d0.day} {d0.strftime('%b')}: rain that week {w['rain_mm']:.0f} mm", loc="left", fontsize=14, fontweight="bold", color=INK)
    fig.text(0.05, 0.13, "Orange = very good conditions, dark green = poor. The first big autumn rain came at the end of September;\n"
             "about 2–3 weeks later the forest lights up.", fontsize=12, color=INK2)
    fig.savefig(OUT / "autumn_2026.png", facecolor=SURF); plt.close(fig); print("wrote autumn_2026.png")


if __name__ == "__main__":
    timeline(); leaderboard(); autumn()
