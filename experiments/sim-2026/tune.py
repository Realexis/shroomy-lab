"""2026 simulation, Part C step 5: fair refining. Pick settings on finds from 2025 and EARLIER only.

Why: the lab tweak (experiment 06) was picked on outings from seasons 2022-26, which include Jan-Apr and
Oct-Nov 2026. So the lab version has already "seen" 2026. This script picks its own settings without any
2026 data (no 2026 finds, no 2026 weather), so the 2026 check of the "tuned" version is clean.

Finds: tiers exact + candidate, dated 2022-2025, in Sep-Apr (the scored season), weather available.
Events: same day within 1 km = one event. Forest: the lab forest (2018 + 15% pine squares).
Grid (24 recipes): 6 temperature bands x water gate on/off x shade 1x/2x.
Goal = mean of two win rates (50% = coin toss):
  WHERE: find square vs 3,000 random forest squares on the same day
  WHEN:  find square on its day vs the same square on every other Sep-Apr day up to 31 Dec 2025
Out: experiments/sim-2026/results/tune.json (git-ignored)
Run: site/pipeline/.venv/bin/python experiments/sim-2026/tune.py
"""
import json, time
from datetime import date, timedelta
from itertools import product

import numpy as np

from sim import (FOREST_LAB, LIVE, RESULTS, TWEAK, boot, boot_diff, burned_before, config, events, factors_for,
                 finds, forest_mask, load_hab, score, weather, weather_days, win)
from shroomy.score.downscale import Interpolator

CUTOFF = date(2025, 12, 31)
SEASON = {9, 10, 11, 12, 1, 2, 3, 4}
# live, the exp-06 tweak, and colder / warmer bands around them (1-4-10-16 added after the first run picked
# the coldest band on the grid's edge)
BANDS = [(3, 8, 18, 24), (2, 6, 13, 20), (2, 5, 12, 18), (1, 4, 10, 16), (3, 7, 15, 21), (4, 10, 20, 26)]
GRID = [dict(t=b, gate=g, shade_x=s) for b, g, s in product(BANDS, (True, False), (1.0, 2.0))]


def segments(have):
    """Runs of consecutive days with weather, up to the cutoff."""
    ds = sorted(date.fromisoformat(d) for d in have if date.fromisoformat(d) <= CUTOFF)
    segs, a = [], ds[0]
    for p, q in zip(ds, ds[1:]):
        if (q - p).days != 1: segs.append((a, p)); a = q
    segs.append((a, ds[-1]))
    return segs


def main():
    t0 = time.time()
    have = weather_days()
    segs = segments(have)
    recs = [r for r in finds() if r["tier"] in ("exact", "candidate") and 2022 <= r["year"] <= 2025 and r["month"] in SEASON]
    ok_day = lambda d: any(a + timedelta(days=36) <= d <= b for a, b in segs)
    recs = [r for r in recs if ok_day(date.fromisoformat(r["date"]))]
    ev = events(recs)
    print(f"{len(recs)} finds -> {len(ev)} events (2022-2025, Sep-Apr); weather segments: {[(str(a), str(b)) for a, b in segs]}")

    hab = load_hab(FOREST_LAB)
    forest = forest_mask(hab)
    rng = np.random.default_rng(6)
    fr, fc = np.nonzero(forest)
    pick = rng.choice(len(fr), 3000, replace=False)
    er = np.array([e["row"] for e in ev]); ec = np.array([e["col"] for e in ev])
    rows = np.r_[er, fr[pick]]; cols = np.r_[ec, fc[pick]]
    nE = len(ev)
    clim = dict(np.load(config.PROCESSED / "weather" / "soil_climatology.npz"))
    tr = hab["transform"]
    cxy = np.c_[tr.c + (cols + 0.5) * 250, tr.f - (rows + 0.5) * 250]

    # scores per recipe: day -> array over (events + pool)
    day_scores = {}                                         # iso day -> (len(GRID), cells)
    for a, b in segs:
        if (b - a).days < 40: continue
        w = weather(a, b)
        interp = Interpolator(np.c_[w["x"], w["y"]], cxy)
        for t in range(36, len(w["dates"])):
            on = date.fromisoformat(str(w["dates"][t]))
            if on.month not in SEASON: continue
            f, inp, gate = factors_for(w, t, interp, hab, rows, cols, on, clim)
            ok = forest[rows, cols] & ~burned_before(hab, rows, cols, on)
            day_scores[on.isoformat()] = np.stack([score(f, inp, gate, ok, r) for r in GRID]).astype("float32")
        print(f"  segment {a}..{b} scored ({time.time() - t0:.0f} s)", flush=True)

    days = sorted(day_scores)
    res = []
    for g, rec in enumerate(GRID):
        where, when = [], []
        for k, e in enumerate(ev):
            sc = day_scores[e["date"]][g]
            where.append(win(sc[k], sc[nE:]))
            when.append(win(sc[k], [day_scores[d][g][k] for d in days if d != e["date"]]))
        res.append(dict(recipe={**rec, "t": list(rec["t"])}, where=where, when=when, goal=[(a + b) / 2 for a, b in zip(where, when)]))
    live = next(r for r in res if r["recipe"] == {**LIVE, "t": list(LIVE["t"])})
    tweak = next(r for r in res if r["recipe"] == {**TWEAK, "t": list(TWEAK["t"])})
    best = max(res, key=lambda r: np.mean(r["goal"]))
    table = []
    for r in sorted(res, key=lambda r: -np.mean(r["goal"])):
        d = boot_diff(r["goal"], live["goal"])
        table.append(dict(recipe=r["recipe"], goal=boot(r["goal"]), where=boot(r["where"]), when=boot(r["when"]),
                          diff_vs_live=d))
        rc = r["recipe"]
        print(f"  {str(rc['t']):18s} gate {'on ' if rc['gate'] else 'off'} shade x{rc['shade_x']:.0f}:  goal {np.mean(r['goal']) * 100:5.1f}"
              f"  where {np.mean(r['where']) * 100:5.1f}  when {np.mean(r['when']) * 100:5.1f}  vs live {d[0] * 100:+5.1f} ({d[1] * 100:+.1f}..{d[2] * 100:+.1f})")
    out = dict(cutoff=str(CUTOFF), finds=len(recs), events=nE, days_scored=len(days), best=best["recipe"],
               live=table[[t["recipe"] for t in table].index(live["recipe"])],
               tweak=table[[t["recipe"] for t in table].index(tweak["recipe"])], table=table)
    (RESULTS / "tune.json").write_text(json.dumps(out, indent=1))
    print(f"✓ best on 2022-2025: {best['recipe']}  ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
