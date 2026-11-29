"""Real map pages for the story PDF: the maps we made and tested. Conditions only, NO find spots on any map.
Uses the tournament harness (experiments/tournament/harness.py) and the season viewer data (git-ignored, local).
"""
import importlib.util, json, sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
from matplotlib.colors import LinearSegmentedColormap

LAB = Path(__file__).resolve().parents[2]
STOPS = [(0, (35, 65, 63)), (30, (62, 107, 87)), (50, (126, 159, 85)), (65, (227, 194, 74)), (80, (255, 160, 64)), (100, (255, 90, 54))]
CMAP = LinearSegmentedColormap.from_list("shroomy", [(p / 100, tuple(c / 255 for c in rgb)) for p, rgb in STOPS])
RAINMAP = LinearSegmentedColormap.from_list("rain", ["#0b3c75", "#2a78d6", "#8cbcef", "#e3eefb"])
GREENS = LinearSegmentedColormap.from_list("g", ["#eef3e6", "#8fb069", "#2f6b4f", "#123d2a"])
CROP = (242, 505, 10, 480)                       # Troodos and the south-west (the north range left out)
H = None


def harness():
    global H
    if H is None:
        sys.path.insert(0, str(LAB / "experiments/tournament"))
        spec = importlib.util.spec_from_file_location("harness", LAB / "experiments/tournament/harness.py")
        H = importlib.util.module_from_spec(spec); sys.modules["harness"] = H; spec.loader.exec_module(H)
        H.SCORE_START = date(2025, 9, 1)         # cube weather from 1 Aug 2025: score from 1 Sep 2025
        H.setup()
    return H


def grid(values, mask=None):
    """values per cube square -> 560 x 901 image (NaN off the 2018 forest), cropped"""
    h = harness(); z = h.CUBE.z
    m = z["forest_2018"] if mask is None else mask
    img = np.full((560, 901), np.nan); img[z["rows"][m], z["cols"][m]] = np.asarray(values)[m]
    r0, r1, c0, c1 = CROP
    return img[r0:r1, c0:c1]


def draw(ax, img, cmap=CMAP, vmin=0, vmax=100, title=None, fs=12):
    ax.set_facecolor("#e9ece3"); ax.imshow(img, cmap=cmap, vmin=vmin, vmax=vmax, interpolation="nearest")
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_visible(False)
    if title: ax.set_title(title, loc="left", fontsize=fs, family="Arial Rounded MT Bold", color="#1d2a22", pad=4)


def typical_days():
    h = harness()
    return np.array([d >= date(2025, 12, 1) for d in h.CUBE.days])


def month_mean(daily, month):
    h = harness(); sel = typical_days() & (h.CUBE.month == month)
    return daily[:, sel].mean(axis=1)


def rank(v):
    """percentile among the 2018 forest squares (what the test measures)"""
    h = harness(); f = h.CUBE.z["forest_2018"]
    out = np.full(len(v), np.nan); vv = v[f]
    out[f] = (np.argsort(np.argsort(vv, kind="stable"), kind="stable") + 0.5) / len(vv) * 100
    return out


W2 = dict(temperature=0.25, tree_cover=0.10, mixed=0.40)
FINALISTS = [("Live map", "LIVE"), ("Tuned (lab today)", {}), ("Mixed forest (🥈)", {"weights": W2}),
             ("Not Calabrian pine (🥇)", {"weights": dict(temperature=0.25, tree_cover=0.10, not_calabrian=0.40)}),
             ("Forest only, no weather", {"weights": dict(tree_cover=0.25, mixed=0.40)}),
             ("NEW: forest × weather", {"weights": W2, "mult": {"whenvar:season+first15": 0.5}})]


def finalists_january():
    h = harness()
    out = []
    for name, spec in FINALISTS:
        d = h.daily(h.LIVE if spec == "LIVE" else spec)
        out.append((name.replace(" (🥈)", " (2nd)").replace(" (🥇)", " (1st)"), grid(rank(month_mean(d, 1)))))
    return out


def ingredients():
    h = harness(); z = h.CUBE.z
    canopy = z["tm_pine"] + z["tm_oak"] + z["tm_other"]
    nonpine = np.where(canopy > 0, (z["tm_oak"] + z["tm_other"]) / np.maximum(canopy, 1e-9), 0)
    temp = h.L_temperature((1, 4, 10, 16), 7, 0.1)
    return [("Tree cover (2025 tree map)", grid(100 * z["tm_tree_cover"]), GREENS, 0, 70, "0% → 70%+ of the square under trees"),
            ("Mixed forest: share NOT pine", grid(100 * nonpine), GREENS, 0, 50, "0% → 50%+ oak and other broadleaf"),
            ("Right temperature, January", grid(100 * month_mean(temp, 1)), CMAP, 0, 100, "7-day mean in the 4–10 °C band"),
            ("Right temperature, October", grid(100 * month_mean(temp, 10)), CMAP, 0, 100, "the good height moves with the season")]


def first_rain():
    """days after 1 Sep until the season's first 15 mm soak, per square, autumn 2025 and autumn 2026"""
    h = harness(); age = h.first_soak_age(15); days = h.CUBE.days
    out = []
    for y, end in ((2025, date(2026, 2, 28)), (2026, date(2026, 11, 28))):
        idx = [i for i, d in enumerate(days) if date(y, 9, 1) <= d <= end]
        a = age[:, idx]; started = a >= 0
        first = np.where(started.any(axis=1), started.argmax(axis=1).astype(float), np.nan)
        out.append((y, grid(first)))
    return out


def season_weeks():
    V = LAB / "experiments/sim-2026/viewer/data"
    meta = json.loads((V / "season_meta.json").read_text())
    sq = np.load(LAB / "experiments/sim-2026/results/squares.npz")
    a = np.fromfile(V / "season_final.bin", "uint8").reshape(len(meta["weeks"]), -1)
    fo = np.fromfile(V / "season_forest.bin", "uint8").astype(bool)
    def week(d):
        i = next(i for i, w in enumerate(meta["weeks"]) if w["start"] >= d)
        img = np.full((560, 901), np.nan); img[sq["rows"][fo], sq["cols"][fo]] = a[i][fo]
        r0, r1, c0, c1 = CROP
        return meta["weeks"][i], img[r0:r1, c0:c1]
    return week


def year_of_new_map():
    h = harness()
    d = h.daily(FINALISTS[-1][1])
    return [(m, grid(month_mean(d, m))) for m in (12, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11)]
