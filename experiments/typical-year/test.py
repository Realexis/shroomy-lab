"""Typical-year test, steps 2-3: pool every year's finds into one year and test them on the window maps.

Each find event (same day, within 1 km = one) is put on the map of ITS two-week window, year ignored.
Win rate (50% = coin toss, 100% = always higher), per event, then averaged:
  A. vs random forest squares of that version's own forest, same window   -> does it pick the right forest?
  B. vs random land squares, same window                                  -> does the whole map pick the right places?
  C. vs the same square in the other 23 windows                           -> does it pick the right time of year?
95% ranges: re-sampling the events 2,000 times. Paired differences (lab - live, real year - 3-yr avg)
are re-sampled the same way, so "*" = the difference is bigger than the noise.

Out: results/test_<tag>.json and a printed table.
Run: site/pipeline/.venv/bin/python experiments/typical-year/test.py [--tag=NAME]
"""
import json
from collections import Counter

import numpy as np
from pyproj import Transformer

from common import (MAIN_YEAR, RESULTS, TAG, WINDOWS, WINTER, YEARS, forest_mask, label, load_hab,
                    pooled_finds, versions)

RNG = np.random.default_rng(2026)


def win(x, pool):
    return ((pool < x).sum() + 0.5 * (pool == x).sum()) / len(pool)


def boot(vals, n=2000):
    vals = np.asarray(vals, float)
    if len(vals) == 0: return dict(win=None, lo=None, hi=None, n=0)
    m = vals[RNG.integers(0, len(vals), (n, len(vals)))].mean(axis=1)
    return dict(win=round(float(vals.mean()) * 100, 1), lo=round(float(np.percentile(m, 2.5)) * 100, 1),
                hi=round(float(np.percentile(m, 97.5)) * 100, 1), n=len(vals))


def main():
    V = versions()
    M = dict(np.load(RESULTS / f"maps_{TAG}.npz"))
    rows, cols = M["rows"], M["cols"]
    habs = {v: load_hab(p) for v, (p, _) in V.items()}
    ref = next(iter(habs.values()))
    H, Wd = ref["habitat_filter"].shape
    idx = np.full((H, Wd), -1); idx[rows, cols] = np.arange(len(rows))

    # full-grid lookups: square -> its score (0 outside the forest)
    def at(score, r, c):
        i = idx[r, c]
        return np.where(i >= 0, score[..., np.maximum(i, 0)], 0.0)

    weathers = {f"{y}": None for y in YEARS}
    maps = {}
    for v in V:
        for y in YEARS: maps[(v, str(y))] = M[f"score_{v}_{y}"]
        maps[(v, "3yr")] = np.mean([M[f"score_{v}_{y}"] for y in YEARS], axis=0)
    weathers = {"real": str(MAIN_YEAR), "3yr": "3yr"}

    land_r, land_c = np.nonzero(ref["land_fraction"] > 0.5)
    forest_pool = {v: idx[forest_mask(habs[v])] for v in V}

    finds, events = pooled_finds()
    to_utm = Transformer.from_crs("EPSG:4326", "EPSG:32636", always_xy=True)
    tr = ref["transform"]
    for e in events:
        x, y = to_utm.transform(e["lon"], e["lat"])
        e["row"], e["col"] = int((tr.f - y) // 250), int((x - tr.c) // 250)

    counts = {label(k): dict(finds=0, events=0, morel_finds=0) for k in range(len(WINDOWS))}
    for f in finds: counts[label(f["win"])]["morel_finds" if f["grp"] == "morels" else "finds"] += 1
    for e in events:
        if e["grp"] == "main": counts[label(e["win"])]["events"] += 1

    # per event, per version x weather: A, B, C
    per = {}
    for v in V:
        for wn, wkey in weathers.items():
            sc = maps[(v, wkey)]                                      # 24 x squares
            land_scores = at(sc, land_r, land_c)                      # 24 x land squares
            fpool = sc[:, forest_pool[v]]
            res = []
            for e in events:
                k = e["win"]
                own = at(sc, np.array([e["row"]]), np.array([e["col"]]))[:, 0]   # 24 windows at this square
                res.append(dict(A=win(own[k], fpool[k]), B=win(own[k], land_scores[k]),
                                C=win(own[k], np.delete(own, k)), score=float(own[k]),
                                in_forest=bool(forest_mask(habs[v])[e["row"], e["col"]])))
            per[(v, wn)] = res
    for i, e in enumerate(events): e["in_live"] = per[("live", "real")][i]["in_forest"]

    def table(select):
        out = {}
        sel = [i for i, e in enumerate(events) if select(e)]
        for (v, wn), res in per.items():
            out[f"{v} score, {'real year' if wn == 'real' else '3-yr average'} weather"] = \
                {t: boot([res[i][t] for i in sel]) for t in "ABC"}
        # paired differences
        def diff(a, b, t):
            d = np.array([per[a][i][t] - per[b][i][t] for i in sel])
            if len(d) == 0: return None
            m = d[RNG.integers(0, len(d), (2000, len(d)))].mean(axis=1)
            lo, hi = np.percentile(m, [2.5, 97.5])
            return dict(diff=round(float(d.mean()) * 100, 1), lo=round(float(lo) * 100, 1), hi=round(float(hi) * 100, 1),
                        clear=bool(lo > 0 or hi < 0))
        out["_lab minus live (real year)"] = {t: diff(("lab", "real"), ("live", "real"), t) for t in "ABC"}
        out["_lab minus live (3-yr avg)"] = {t: diff(("lab", "3yr"), ("live", "3yr"), t) for t in "ABC"}
        out["_real year minus 3-yr avg (live)"] = {t: diff(("live", "real"), ("live", "3yr"), t) for t in "ABC"}
        out["_real year minus 3-yr avg (lab)"] = {t: diff(("lab", "real"), ("lab", "3yr"), t) for t in "ABC"}
        return out, len(sel), sum(events[i]["n"] for i in sel)

    subsets = {
        "main group, all windows": lambda e: e["grp"] == "main",
        "main group, only finds inside the live forest": lambda e: e["grp"] == "main" and e["in_live"],
        "main group, winter (Nov-Jan)":lambda e: e["grp"] == "main" and WINDOWS[e["win"]][0] in WINTER,
        "main group, outside winter": lambda e: e["grp"] == "main" and WINDOWS[e["win"]][0] not in WINTER,
        "morels (spring group)": lambda e: e["grp"] == "morels",
    }
    result = dict(tag=TAG, main_year=f"Sep {MAIN_YEAR} - Aug {MAIN_YEAR + 1}", years=YEARS,
                  finds=len(finds), events=len(events), counts=counts,
                  finds_per_year=dict(sorted(Counter(f["date"][:4] for f in finds).items())), tables={})
    for name, sel in subsets.items():
        t, n_ev, n_f = table(sel)
        result["tables"][name] = dict(events=n_ev, finds=n_f, **t)

    # per-window win rate A/B for the main group (real year), to see WHICH windows each version wins
    result["by_window"] = {}
    for k in range(len(WINDOWS)):
        sel = [i for i, e in enumerate(events) if e["grp"] == "main" and e["win"] == k]
        if not sel: continue
        result["by_window"][label(k)] = {f"{v}/{wn}": {t: round(float(np.mean([per[(v, wn)][i][t] for i in sel])) * 100)
                                                     for t in "ABC"} for (v, wn) in per} | {"events": len(sel)}
    result["events_detail"] = [dict(date=e["date"], grp=e["grp"], window=label(e["win"]), n=e["n"], names=e["names"],
                                    **{f"{v}/{wn}": round(per[(v, wn)][i]["score"], 1) for (v, wn) in per},
                                    in_live_forest=per[("live", "real")][i]["in_forest"],
                                    in_lab_forest=per[("lab", "real")][i]["in_forest"])
                               for i, e in enumerate(events)]
    # per event win rates (same event order in every tag), for paired old-vs-new forest comparisons
    result["per_event"] = {f"{v}/{wn}": {t: [round(float(r[t]), 4) for r in res] for t in "ABC"} | {"in_forest": [r["in_forest"] for r in res]}
                           for (v, wn), res in per.items()}
    json.dump(result, open(RESULTS / f"test_{TAG}.json", "w"), indent=1, ensure_ascii=False)

    print(f"[{TAG}] {len(finds)} finds -> {len(events)} events")
    print("per window (finds / events / morel finds):")
    for k, c in counts.items(): print(f"  {k:10s} {c['finds']:3d} {c['events']:3d} {c['morel_finds']:2d}")
    for name, t in result["tables"].items():
        print(f"\n== {name}: {t['events']} events ({t['finds']} finds)")
        for row, vals in t.items():
            if row in ("events", "finds"): continue
            cells = []
            for test in "ABC":
                x = vals[test]
                if x is None or x.get("n") == 0: cells.append(f"{'-':>22s}"); continue
                if "diff" in x: cells.append(f"{x['diff']:+6.1f} ({x['lo']:+5.1f}..{x['hi']:+5.1f}){'*' if x['clear'] else ' '}")
                else: cells.append(f"{x['win']:6.1f} ({x['lo']:5.1f}-{x['hi']:5.1f})   ")
            print(f"  {row:42s}" + "".join(cells))


if __name__ == "__main__":
    main()
