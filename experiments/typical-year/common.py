"""Typical-year test: shared pieces (forest layer, score versions, weather years, two-week windows, finds).

SWAPPING THE FOREST LAYER (e.g. the canopy-atlas "Likely tree mix" later):
  build a habitat GeoTIFF with the same bands as site/data/processed/habitat_250m.tif
  (at least habitat_filter, likely_tree, altitude_band, shade_score, elevation_m, land_fraction),
  then run every step with  --forest=PATH/TO/habitat.tif --tag=canopy
  Both score versions then use that forest; results get the tag in their file names, so the
  2018-forest results stay untouched for comparison.
"""
import calendar, json, sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import rasterio

LAB = Path(__file__).resolve().parents[2]
HERE = LAB / "experiments/typical-year"
sys.path.insert(0, str(LAB / "site/pipeline"))
from shroomy import config                                   # noqa: E402
from shroomy.habitat import burns                            # noqa: E402

S = config.load("scoring")["score"]
WEIGHTS = S["weights"]
TREES = S["general_map_trees"]


def arg(name, default=None):
    return next((a.split("=", 1)[1] for a in sys.argv if a.startswith(f"--{name}=")), default)


TAG = arg("tag", "forest2018")
RESULTS = HERE / "results"; RESULTS.mkdir(exist_ok=True)

# ------------------------------------------------------------------ forest layer + score versions
FOREST_LIVE = LAB / "experiments/05-pine15-score/backup/habitat_250m_live.tif"   # live 2018 forest (25% rule)
FOREST_LAB = config.PROCESSED / "habitat_250m.tif"                                # lab: + 15% pine squares
_override = arg("forest")


def versions():
    """name -> (habitat file, score recipe). 'live' = the live score as it is today;
    'lab' = the lab forest + the experiment 06 tweak (6-13 C best band, no water gate, 2x shade)."""
    f_live = Path(_override) if _override else FOREST_LIVE
    f_lab = Path(_override) if _override else FOREST_LAB
    return {"live": (f_live, "live"), "lab": (f_lab, "tweak")}


def load_hab(path):
    with rasterio.open(path) as s:
        hab = {s.descriptions[i]: s.read(i + 1) for i in range(s.count)}
        hab["transform"] = s.transform
    hab["burn_share"], hab["burn_date"] = burns.burned_layer()
    return hab


def forest_mask(hab):
    """The map's habitat, burns left aside: open forest (no closed reserve) with a partner tree."""
    return (hab["habitat_filter"] > 0) & np.isin(hab["likely_tree"], TREES)


def burned_before(hab, rows, cols, on):
    return (hab["burn_share"][rows, cols] > 0.5) & (hab["burn_date"][rows, cols] > 0) \
        & (hab["burn_date"][rows, cols] < on.toordinal())


# ------------------------------------------------------------------ weather years
# A "mushroom year" runs 1 Sep -> 31 Aug, so the winter sits in the middle.
YEARS = [2023, 2024, 2025]          # Sep 2023-Aug 2024, Sep 2024-Aug 2025, Sep 2025-Aug 2026
MAIN_YEAR = 2025                    # "last year" = Sep 2025 - Aug 2026 (the last full year)
LOOKBACK = 31                       # the score looks back 30 days


def weather_year(y):
    """Daily weather at the 128 points from 1 Aug y (look-back) to 31 Aug y+1, one series."""
    parts = [np.load(HERE / f"weather/summer_{y}.npz"),
             np.load(LAB / f"experiments/02-backtest/weather/season_{y}.npz"),
             np.load(HERE / f"weather/summer_{y + 1}.npz"),
             np.load(LAB / f"experiments/02-backtest/weather/season_{y + 1}.npz")]
    for p in parts[1:]:
        assert np.allclose(p["lon"], parts[0]["lon"]) and np.allclose(p["lat"], parts[0]["lat"])
    start, end = date(y, 8, 1), date(y + 1, 8, 31)
    want = [(start + timedelta(days=i)).isoformat() for i in range((end - start).days + 1)]
    day = {}
    for p in parts:
        for i, d in enumerate(p["dates"]):
            day.setdefault(str(d), (p, i))
    missing = [d for d in want if d not in day]
    assert not missing, f"weather missing for {missing[:3]}... ({len(missing)} days)"
    out = {k: np.stack([day[d][0][k][:, day[d][1]] for d in want], axis=1) for k in ("precip", "tmean", "tmin", "soil")}
    out.update(x=parts[0]["x"], y=parts[0]["y"], elev_om=parts[0]["elev_om"], dates=np.array(want))
    return out


# ------------------------------------------------------------------ two-week windows
# Half-months (1-14 and 15-end), Sep -> Aug: 24 windows of 14-17 days with plain date labels.
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
ORDER = [9, 10, 11, 12, 1, 2, 3, 4, 5, 6, 7, 8]
WINDOWS = [(m, h) for m in ORDER for h in (0, 1)]          # (month, 0 = 1-14, 1 = 15-end)
WINTER = {11, 12, 1}                                       # finds peak Nov - Jan: the windows that matter most


def label(k):
    m, h = WINDOWS[k]
    last = calendar.monthrange(2001, m)[1]               # Feb: 28 (29 in leap years)
    return f"1–14 {MON[m - 1]}" if h == 0 else f"15–{last} {MON[m - 1]}"


def window_of(d: date):
    return WINDOWS.index((d.month, 0 if d.day <= 14 else 1))


def window_days(k, y):
    """The dates of window k in the mushroom year starting Sep y."""
    m, h = WINDOWS[k]
    yr = y if m >= 9 else y + 1
    d0 = date(yr, m, 1 if h == 0 else 15)
    d1 = date(yr, m, 14) if h == 0 else (date(yr + (m == 12), m % 12 + 1, 1) - timedelta(days=1))
    return [d0 + timedelta(days=i) for i in range((d1 - d0).days + 1)]


# ------------------------------------------------------------------ finds, pooled over all years
# Same KEEP group as the back-test (ground mushrooms that live with trees + target species).
sys.path.insert(0, str(LAB / "experiments/02-backtest"))
_bt = __import__("backtest")
KEEP = _bt.KEEP


def pooled_finds():
    """Finds with a good spot (within 500 m, not blurred) and an exact day, any year.
    Returns (finds, events): one event = finds on the same day within 1 km (one patch counts once).
    Each event: group 'main' (no morels) or 'morels' (Morchella, the spring group), and its window."""
    recs = json.load(open(LAB / "data/finds/finds.json"))["records"]
    finds = []
    for r in recs:
        genus = (r["name"] or "").split(" ")[0]
        if r["group"] != "mushroom" or genus not in KEEP: continue
        if r["loc"] != "good" or r["obscured"] or not r["date"] or len(r["date"]) != 10: continue
        d = date.fromisoformat(r["date"])
        if d >= date.today(): continue
        finds.append({**r, "grp": "morels" if genus == "Morchella" else "main", "win": window_of(d)})
    events = []
    for r in sorted(finds, key=lambda r: r["date"]):
        for e in events:
            if e["date"] == r["date"] and e["grp"] == r["grp"] and \
                    np.hypot((e["lat"] - r["lat"]) * 111, (e["lon"] - r["lon"]) * 91) < 1.0:
                e["n"] += 1; e["names"].append(r["name"]); break
        else:
            events.append(dict(date=r["date"], grp=r["grp"], win=r["win"], lat=r["lat"], lon=r["lon"], n=1, names=[r["name"]]))
    return finds, events
