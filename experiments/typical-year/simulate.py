"""Typical-year test, step 1: one score map per two-week window for a whole year.

For each weather year (Sep y -> Aug y+1; y = 2023, 2024, 2025) and each score version
('live' as it is today, 'lab' = 15% pine squares + 6-13 C band + no water gate + 2x shade),
every forest square is scored on EVERY day with the map's own code (site/pipeline/shroomy/score),
and a window's map = the mean of its daily scores. The "3-year average" map = the mean of the
three years' window maps (averaging the raw rain instead would make it drizzle every day,
which breaks the rain-burst and water-gate rules).
Squares outside both forests score 0 (the map gives them no score).

Out: experiments/typical-year/results/maps_<tag>.npz
  rows, cols (forest squares), score_<version>_<year> (24 windows x squares, 0-100)
Run: site/pipeline/.venv/bin/python experiments/typical-year/simulate.py [--forest=PATH --tag=NAME]
"""
import time
from datetime import date

import numpy as np

from common import (HERE, LOOKBACK, RESULTS, S, TAG, WEIGHTS, WINDOWS, YEARS, burned_before, forest_mask,
                    load_hab, versions, weather_year, window_days)
from shroomy import config
from shroomy.score import factors as F
from shroomy.score.downscale import Interpolator
from shroomy.score.today import day_factors, water_gate

TWEAK_T = {**S["temperature"], "zero_at_c": 2, "best_from_c": 6, "best_to_c": 13, "zero_again_c": 20}
TWEAK_W = {**WEIGHTS, "shade": WEIGHTS["shade"] * 2}


def main():
    V = versions()
    habs = {v: load_hab(p) for v, (p, _) in V.items()}
    ref = next(iter(habs.values()))
    union = np.zeros_like(ref["habitat_filter"], bool)
    for h in habs.values(): union |= forest_mask(h)
    rows, cols = np.nonzero(union)
    print(f"[{TAG}] {len(rows):,} forest squares (both versions together)")
    ok = {v: forest_mask(habs[v])[rows, cols] for v in V}
    clim = dict(np.load(config.PROCESSED / "weather" / "soil_climatology.npz"))
    tr = ref["transform"]
    cells_xy = np.c_[tr.c + (cols + 0.5) * 250, tr.f - (rows + 0.5) * 250]
    out = dict(rows=rows, cols=cols)
    for y in YEARS:
        t0 = time.time()
        w = weather_year(y)
        dates = [str(d) for d in w["dates"]]
        interp = Interpolator(np.c_[w["x"], w["y"]], cells_xy)
        elev = np.nan_to_num(ref["elevation_m"][rows, cols])
        band = ref["altitude_band"][rows, cols].astype(int)
        shade = ref["shade_score"][rows, cols]
        maps = {v: np.zeros((len(WINDOWS), len(rows)), "float32") for v in V}
        for k in range(len(WINDOWS)):
            days = window_days(k, y)
            acc = {v: np.zeros(len(rows)) for v in V}
            for on in days:
                t = dates.index(on.isoformat()); assert t >= LOOKBACK
                f, inp = day_factors(S, w, t, interp, elev, band, shade, on.month, clim)
                for v, (_, recipe) in V.items():
                    hab_ok = ok[v] & ~burned_before(habs[v], rows, cols, on)
                    if recipe == "live":
                        a = max(0, t - 36)                                   # the gate looks back 30 days
                        gate, _, _ = water_gate(S, interp(w["precip"][:, a: t + 1]), t - a)
                        s = F.combine(f, WEIGHTS, hab_ok) * gate
                    else:
                        f2 = {**f, "temperature": F.temperature_factor(inp["t7_mean_c"], inp["frost_days"], TWEAK_T)}
                        s = F.combine(f2, TWEAK_W, hab_ok)
                    acc[v] += s
            for v in V: maps[v][k] = acc[v] / len(days)
            print(f"  {y}: window {k + 1}/{len(WINDOWS)} done ({time.time() - t0:.0f} s)", flush=True)
        for v in V: out[f"score_{v}_{y}"] = maps[v]
    np.savez_compressed(RESULTS / f"maps_{TAG}.npz", **out)
    print(f"✓ saved results/maps_{TAG}.npz")


if __name__ == "__main__":
    main()
