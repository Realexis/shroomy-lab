"""2026 simulation, Part B steps 2-3: score EVERY day of 2026 (1 Jan to the last day with weather)
over every forest square, with four versions (see sim.py): live, lab, new (2025 tree map), tuned.

Squares = every square that is scored forest in at least one version, plus every find's square
(a version gives 0 where the square is not its forest, or burned before that day, like the map).
Scores are whole numbers 0-100 (as on the map's own tiles), stored as uint8.
Out (git-ignored): experiments/sim-2026/results/
  squares.npz                    rows, cols, forest_<version> (bool per square)
  days_<version>_2026-MM.npz     score (days x squares, uint8), dates
Run: site/pipeline/.venv/bin/python experiments/sim-2026/simulate.py      (about 2-4 minutes)
"""
import time
from datetime import date, timedelta

import numpy as np

from sim import (FOREST_OF, RESULTS, all_versions, burned_before, config, factors_for, finds, forest_mask, load_hab,
                 score, weather, weather_days)
from shroomy.score.downscale import Interpolator

START = date(2026, 1, 1)


def main():
    t0 = time.time()
    V = all_versions()
    assert "tuned" in V, "run tune.py first"
    habs = {v: load_hab(p) for v, (p, _) in V.items() if v == FOREST_OF[v]}
    masks = {v: forest_mask(h) for v, h in habs.items()}
    union = np.zeros_like(next(iter(masks.values())), bool)
    for m in masks.values(): union |= m
    for r in finds(): union[r["row"], r["col"]] = True
    rows, cols = np.nonzero(union)
    np.savez_compressed(RESULTS / "squares.npz", rows=rows, cols=cols,
                        **{f"forest_{v}": masks[FOREST_OF[v]][rows, cols] for v in V})
    end = max(date.fromisoformat(d) for d in weather_days())
    w = weather(START - timedelta(days=40), end)
    dates = [str(d) for d in w["dates"]]
    ref = habs["lab"]
    tr = ref["transform"]
    interp = Interpolator(np.c_[w["x"], w["y"]], np.c_[tr.c + (cols + 0.5) * 250, tr.f - (rows + 0.5) * 250])
    clim = dict(np.load(config.PROCESSED / "weather" / "soil_climatology.npz"))
    print(f"{len(rows):,} squares, {START} to {end}, versions {list(V)}")
    month, buf, days = None, {v: [] for v in V}, []

    def flush():
        for v in V:
            np.savez_compressed(RESULTS / f"days_{v}_{month}.npz", score=np.stack(buf[v]), dates=np.array(days))
            buf[v].clear()
        print(f"  {month} saved ({len(days)} days, {time.time() - t0:.0f} s)", flush=True)
        days.clear()

    for t in range(dates.index(START.isoformat()), len(dates)):
        on = date.fromisoformat(dates[t])
        if month and on.isoformat()[:7] != month: flush()
        month = on.isoformat()[:7]
        f, inp, gate = factors_for(w, t, interp, ref, rows, cols, on, clim)
        for v, (_, recipe) in V.items():
            h = habs[FOREST_OF[v]]
            ok = masks[FOREST_OF[v]][rows, cols] & ~burned_before(h, rows, cols, on)
            buf[v].append(np.clip(np.rint(score(f, inp, gate, ok, recipe)), 0, 100).astype("uint8"))
        days.append(on.isoformat())
    flush()
    print(f"✓ done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
