"""WHERE part of the lab score (Tournament of Maps 🥈 "Mixed forest", reports/TOURNAMENT-REPORT.md). LAB ONLY.

    where = (0.25 x temperature + 0.10 x tree cover + 0.40 x mixed forest) / 0.75        (0..1)

  temperature  = the map's own 7-day temperature factor (scoring.yaml "temperature", the tuned 4-10 C band):
                 in practice "the right height for this time of year"
  tree cover   = 2025 tree map, share of the 250 m square under trees: 0 at 10%, full at 60%
  mixed forest = share of the canopy that is NOT pine (oak + other broadleaf): 0 at 0%, full at 40%

Tree data: site/data/processed/trees_250m.tif (bands tree_cover, pine, oak, other; copied from the 2025 tree map's
250 m summary, experiments/tree-mix). Settings: scoring.yaml "where". The WHEN part (weather readiness) comes from
the weather tournament; the lab map = where x when once that is chosen.
"""
import numpy as np
import rasterio

from .. import config
from . import factors as F

TREES = config.PROCESSED / "trees_250m.tif"


def tree_layers(rows=None, cols=None):
    with rasterio.open(TREES) as s:
        d = {s.descriptions[i]: np.nan_to_num(s.read(i + 1)) for i in range(s.count)}
    return {k: v[rows, cols] for k, v in d.items()} if rows is not None else d


def forest_factors(trees, W):
    """the two fixed forest layers (0..1): tree cover and mixed forest"""
    canopy = trees["pine"] + trees["oak"] + trees["other"]
    nonpine = np.where(canopy > 0, (trees["oak"] + trees["other"]) / np.maximum(canopy, 1e-9), 0.0)
    return {"tree_cover": F.ramp(trees["tree_cover"], *W["tree_cover_ramp"]),
            "mixed": F.ramp(nonpine, *W["mixed_ramp"])}


def where_score(f_temperature, forest, W):
    """0..1. f_temperature: the map's temperature factor (same shape as forest layers, or broadcastable)."""
    w = W["weights"]
    tot = w["temperature"] + w["tree_cover"] + w["mixed"]
    return (w["temperature"] * np.asarray(f_temperature) + w["tree_cover"] * forest["tree_cover"]
            + w["mixed"] * forest["mixed"]) / tot
