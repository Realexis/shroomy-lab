"""Forest outline test: THE ONE SETTING. Which 250 m squares count as "forest" (where the map looks and scores).

  SHROOMY_FOREST   = which outline (default "old")
      old          the 2018 Copernicus forest (the lab's habitat_250m.tif: open forest with a partner tree),
                   used by every tournament until now
      ours10 / ours15 / ours20 / ours25
                   OUR tree map: land, not a closed reserve (same rule as old), mean tree cover of the
                   250 m square >= 10 / 15 / 20 / 25 %
      ours15w ...  the same, "no orchards": squares where "other trees" (olive, carob, fruit, plane...) is the
                   biggest group are left out (the old outline leaves those out too)
      old+ours15   old OR ours15 (Round 6: keep the old squares AND add ours)
      arena        old OR ours10: the shared ground for the head-to-head score (every outline is scored inside it)
  SHROOMY_TREEMAP  = our tree map's 250 m summary (default: the 2025 map, experiments/tree-mix/results/treemix_250m.tif).
                   For a new tree map (e.g. multi-year): make its 250 m summary with experiments/tree-mix/summarise.py
                   (same bands), point this at it, then re-run `run_all.sh`. Nothing else changes.
The tree layers of every recipe (tree cover, mixed forest, ...) also come from SHROOMY_TREEMAP.
"""
import os, sys
from functools import lru_cache
from pathlib import Path

import numpy as np

LAB = Path(__file__).resolve().parents[2]
HERE = LAB / "experiments/forest-outline"
RES = HERE / "results"; RES.mkdir(exist_ok=True)
FOREST = os.environ.get("SHROOMY_FOREST", "old")
TREEMAP = Path(os.environ.get("SHROOMY_TREEMAP", LAB / "experiments/tree-mix/results/treemix_250m.tif"))
TAG = "" if TREEMAP.name == "treemix_250m.tif" else "_" + TREEMAP.stem      # results of another tree map kept apart
CUTS = (10, 15, 20, 25)
CANDIDATES = [f"ours{c}" for c in CUTS] + [f"ours{c}w" for c in CUTS]
EXTRA = ["old+ours15"]                                   # Round 6 (a lesson of the rounds, not a cut-off candidate)
NAMES = {"old": "OLD (2018 forest map)", "old+ours15": "OLD or OURS 15%", "arena": "shared ground (old or ours 10%)",
         **{f"ours{c}": f"OURS, tree cover {c}%+" for c in CUTS},
         **{f"ours{c}w": f"OURS, tree cover {c}%+, no orchards" for c in CUTS}}
sys.path.insert(0, str(LAB / "experiments/sim-2026"))


@lru_cache(None)
def _base():
    import rasterio
    from sim import FOREST_LAB, forest_mask, load_hab
    h = load_hab(FOREST_LAB)
    with rasterio.open(TREEMAP) as s:
        t = {d: np.nan_to_num(s.read(i + 1)) for i, d in enumerate(s.descriptions)}
    return forest_mask(h), (h["land_fraction"] > 0.5) & (h["reserve_id"] == 0), t


@lru_cache(None)
def mask(name=None):
    """560 x 901 bool grid of the outline"""
    name = name or FOREST
    old, land_open, t = _base()
    if name == "old": return old
    if name == "arena": return old | mask("ours10")
    if name.startswith("old+"): return old | mask(name[4:])
    if not name.startswith("ours"): raise KeyError(name)
    cut = int(name[4:6]) / 100
    m = land_open & (t["tree_cover"] >= cut)
    if name.endswith("w"):
        big = np.argmax(np.stack([t["pine"], t["oak"], t["other"]]), axis=0)
        m &= big != 2
    return m


def trees():
    return _base()[2]
