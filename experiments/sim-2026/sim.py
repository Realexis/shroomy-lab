"""2026 simulation: shared pieces (score versions, weather series, scoring one day, finds, events, win rates).

Score versions (all use the map's own code in site/pipeline/shroomy/score; only the inputs differ):
  live   = the live map as it is: 2018 forest (25% rule), live settings
  lab    = lab forest (2018 + 15% pine squares) + the experiment 06 tweak (6-13 C best band, no water gate, 2x shade)
  new    = the 2025 tree map (15% tree cover) as the forest, live settings
  tuned  = lab forest + settings picked by tune.py on finds from 2025 and earlier ONLY (results/tune.json)
"""
import json, sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import rasterio

LAB = Path(__file__).resolve().parents[2]
HERE = LAB / "experiments/sim-2026"
RESULTS = HERE / "results"; RESULTS.mkdir(exist_ok=True)
sys.path.insert(0, str(LAB / "site/pipeline"))
from shroomy import config                                   # noqa: E402
from shroomy.habitat import burns                            # noqa: E402
from shroomy.score import factors as F                       # noqa: E402
from shroomy.score.today import day_factors, water_gate      # noqa: E402

S = config.load("scoring")["score"]
# The lab's scoring.yaml can now be switched to "tuned" (site/scripts/lab-score.py). This experiment always
# starts from the LIVE settings (= git tag lab-score-old), pinned here so a switch never changes its results.
S["temperature"] = {**S["temperature"], "zero_at_c": 3, "best_from_c": 8, "best_to_c": 18, "zero_again_c": 24}
S["water_gate"] = {**S["water_gate"], "enabled": True}
S["weights"] = {**S["weights"], "shade": 0.10}
WEIGHTS = S["weights"]
TREES = S["general_map_trees"]
RNG_SEED = 2026

FOREST_LIVE = LAB / "experiments/05-pine15-score/backup/habitat_250m_live.tif"
FOREST_LAB = config.PROCESSED / "habitat_250m.tif"
FOREST_NEW = LAB / "experiments/tree-mix/results/habitat_250m_treemix15.tif"

LIVE = dict(t=(3, 8, 18, 24), gate=True, shade_x=1.0)          # = site/config/scoring.yaml
TWEAK = dict(t=(2, 6, 13, 20), gate=False, shade_x=2.0)        # = experiment 06 ("cooler + no gate + 2x shade")

# the three forest layers (habitat file, recipe); "tuned" is added when results/tune.json exists
VERSIONS = {"live": (FOREST_LIVE, LIVE), "lab": (FOREST_LAB, TWEAK), "new": (FOREST_NEW, LIVE)}
FOREST_OF = {"live": "live", "lab": "lab", "new": "new", "tuned": "lab"}


def all_versions():
    v = dict(VERSIONS)
    tj = RESULTS / "tune.json"
    if tj.exists():
        best = json.loads(tj.read_text())["best"]
        v["tuned"] = (FOREST_LAB, dict(t=tuple(best["t"]), gate=best["gate"], shade_x=best["shade_x"]))
    return v


# ------------------------------------------------------------------ forest
def load_hab(path):
    with rasterio.open(path) as s:
        hab = {s.descriptions[i]: s.read(i + 1) for i in range(s.count)}
        hab["transform"] = s.transform
    hab["burn_share"], hab["burn_date"] = burns.burned_layer()
    return hab


def forest_mask(hab):
    """The map's scored forest, burns left aside: open forest (no closed reserve) with a partner tree."""
    return (hab["habitat_filter"] > 0) & np.isin(hab["likely_tree"], TREES)


def burned_before(hab, rows, cols, on):
    return (hab["burn_share"][rows, cols] > 0.5) & (hab["burn_date"][rows, cols] > 0) \
        & (hab["burn_date"][rows, cols] < on.toordinal())


# ------------------------------------------------------------------ weather
# Same points (0.1 degree boxes, 128) and same model as the back-test: Open-Meteo's archive of the
# forecast model the live map uses (historical-forecast API, ECMWF IFS). Files, all git-ignored:
WX_FILES = sorted((LAB / "experiments/02-backtest/weather").glob("season_*.npz")) \
    + sorted((LAB / "experiments/typical-year/weather").glob("summer_*.npz")) \
    + sorted((HERE / "weather").glob("topup_*.npz"))
KEYS = ("precip", "tmean", "tmin", "soil")


def weather(start: date, end: date):
    """One daily series at the 128 points from `start` to `end` (asserts no day is missing)."""
    parts = [np.load(f) for f in WX_FILES]
    ref = parts[0]
    day = {}
    for p in parts:
        assert np.allclose(p["lon"], ref["lon"]) and np.allclose(p["lat"], ref["lat"]), "weather points differ"
        for i, d in enumerate(p["dates"]):
            if np.isfinite(p["precip"][:, i]).all():
                day.setdefault(str(d), (p, i))
    want = [(start + timedelta(days=i)).isoformat() for i in range((end - start).days + 1)]
    missing = [d for d in want if d not in day]
    assert not missing, f"weather missing for {missing[:3]} ({len(missing)} days)"
    out = {k: np.stack([day[d][0][k][:, day[d][1]] for d in want], axis=1) for k in KEYS}
    out.update(x=ref["x"], y=ref["y"], elev_om=ref["elev_om"], dates=np.array(want))
    return out


def weather_days():
    """Every date that has weather (for tune.py: which old finds can be scored)."""
    have = set()
    for f in WX_FILES:
        p = np.load(f)
        have |= {str(d) for i, d in enumerate(p["dates"]) if np.isfinite(p["precip"][:, i]).all()}
    return have


# ------------------------------------------------------------------ one day's score
def factors_for(w, t, interp, hab, rows, cols, on, clim):
    elev = np.nan_to_num(hab["elevation_m"][rows, cols])
    band = hab["altitude_band"][rows, cols].astype(int)
    shade = hab["shade_score"][rows, cols]
    f, inp = day_factors(S, w, t, interp, elev, band, shade, on.month, clim)
    a = max(0, t - 36)                                                  # the gate looks back 30 days
    gate, _, _ = water_gate(S, interp(w["precip"][:, a: t + 1]), t - a)
    return f, inp, gate


def score(f, inp, gate, ok, recipe):
    """The day's score (0-100) for one recipe, from the shared factors."""
    z, b0, b1, z2 = recipe["t"]
    f2 = f
    if (z, b0, b1, z2) != LIVE["t"]:
        tc = {**S["temperature"], "zero_at_c": z, "best_from_c": b0, "best_to_c": b1, "zero_again_c": z2}
        f2 = {**f, "temperature": F.temperature_factor(inp["t7_mean_c"], inp["frost_days"], tc)}
    w = {**WEIGHTS, "shade": WEIGHTS["shade"] * recipe["shade_x"]}
    s = F.combine(f2, w, ok)
    return s * gate if recipe["gate"] else s


# ------------------------------------------------------------------ finds and events
TIERS = {"exact": ("exact",), "exact + candidate": ("exact", "candidate"), "any_mushroom": ("any_mushroom",)}

# How a find grows (Real, 29 Nov: saprotrophs = on dead wood or plant litter, a separate group).
# Only the lab's OWN lists are used (reports/backtest-groups.md), nothing guessed:
#   tree mushroom = the back-test KEEP list;  saprotroph = "On wood" list + "Ground decomposers" list
#   (experiments/02-backtest/backtest.py GROUND), or no genus but the photo check saw it on wood.
#   Everything else (dung, no genus, genera the lab has not sorted yet) = "not sorted".
WOOD = {"Stereum", "Tulasnella", "Sistotrema", "Crepidotus", "Phellinus", "Gymnopilus", "Inocutis", "Auricularia",
        "Dacrymyces", "Pleurotus", "Schizophyllum", "Botryobasidium", "Coniophora", "Rhizoctonia", "Laetiporus",
        "Ganoderma", "Fomes", "Fomitiporia", "Fuscoporia", "Porodaedalea", "Armillaria", "Omphalotus", "Trametes",
        "Exidia", "Tremella", "Phaeotremella", "Calocera", "Chondrostereum", "Byssomerulius", "Sistotremastrum",
        "Elfvingia", "Scutellinia", "Sarcoscypha"}


def growth_group(genus, substrate=None):
    sys.path.insert(0, str(LAB / "experiments/02-backtest"))
    bt = __import__("backtest")
    g = genus or ""
    if g in bt.KEEP: return "tree mushroom"
    if g in WOOD or g in bt.GROUND: return "saprotroph"
    if not g and substrate == "wood": return "saprotroph"
    return "not sorted"


def finds():
    return json.load(open(LAB / "data/finds/finds_sim2026.json"))["records"]


def events(recs):
    """One event = finds on the same day within 1 km (one outing or patch counts once), as in the back-test."""
    ev = []
    for r in sorted(recs, key=lambda r: (r["date"], r["id"])):
        for e in ev:
            if e["date"] == r["date"] and np.hypot((e["lat"] - r["lat"]) * 111, (e["lon"] - r["lon"]) * 91) < 1.0:
                e["n"] += 1; e["ids"].append(r["id"]); break
        else:
            ev.append(dict(date=r["date"], lat=r["lat"], lon=r["lon"], row=r["row"], col=r["col"], n=1, ids=[r["id"]],
                           **{k: r[k] for k in r if k.startswith("forest_")}))
    return ev


# ------------------------------------------------------------------ win rates
def win(x, pool):
    """Share of `pool` below x (ties count half). 0.5 = coin toss."""
    pool = np.asarray(pool)
    return float(((pool < x).sum() + 0.5 * (pool == x).sum()) / len(pool))


def boot(vals, n=1000, seed=RNG_SEED):
    vals = np.asarray(vals, float)
    if len(vals) == 0: return (float("nan"),) * 3
    rng = np.random.default_rng(seed)
    m = vals[rng.integers(0, len(vals), (n, len(vals)))].mean(axis=1)
    return float(vals.mean()), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def boot_diff(a, b, n=1000, seed=RNG_SEED):
    d = np.asarray(a, float) - np.asarray(b, float)
    if len(d) == 0: return (float("nan"),) * 3
    rng = np.random.default_rng(seed)
    m = d[rng.integers(0, len(d), (n, len(d)))].mean(axis=1)
    return float(d.mean()), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))
