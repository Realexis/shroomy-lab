"""One typical year, inside the forest (Real's brief, 29 Nov 2026). Lab only: no scoring change, nothing live.

Question: "In the month a mushroom was found, did the map rate that part of the forest highly?"

MAP: 12 monthly maps, Dec 2025 - Nov 2026 (Nov = 1-28 Nov, the last day with weather), real weather (the same
     files as experiments/sim-2026; no new calls). Monthly map = the mean of the daily scores, every square.
     Settings: "live" (8-18 C, water gate, shade 1x) and "tuned" (4-10 C, no gate, shade 2x).
     Forest: "2018" = the lab's 2018 forest (2018 forest + the 15% pine squares; the lab map's "Old trees") and
     "new" = the 2025 tree map at 15% tree cover. The tree map only changes WHICH squares count: inside both,
     a square's score is the same. Burned squares score 0 from the day of the fire (as on the map).
     Versions asked for: live (2018 forest), tuned (2018 forest), tuned + new tree map. Also: live on the new forest.
FINDS: data/finds/finds_sim2026.json (= finds_for_lab.csv), every year, MONTH and LOCATION only.
     Tiers: exact; exact + candidate. Saprotrophs (dead wood / plant litter) left out.
     A find = a 25 m circle. Inside the forest = the circle touches a forest square of that forest layer.
     Duplicates: same day + same 250 m square = one "find spot" (one outing photographing a patch counts once).
CIRCLE: from the 10 m tree map (pixels whose centre lies within 25 m): tree cover (mean), pine / oak / other
     (share of the canopy), confidence (mean where there are trees). Score: the BEST touched forest square
     (and the mean of the touched forest squares, reported too).
TEST: each find vs 4,000 random circles in the same forest, same month, measured the same way.
     Win rate (50% = coin toss); top 10 / 25 / 50% = the find beats 90 / 75 / 50% of the random circles.
     95% ranges: re-sampling find DAYS (outings) 1,000 times.
Out (git-ignored, results/): monthly maps, per-find rows (private), summary.json (totals only), viewer data.
Run: site/pipeline/.venv/bin/python experiments/typical-forest/run.py      (about a minute)
"""
import json, sys, time
from collections import defaultdict
from datetime import date

import numpy as np
import rasterio

LAB = __import__("pathlib").Path(__file__).resolve().parents[2]
HERE = LAB / "experiments/typical-forest"
OUT = HERE / "results"; OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(LAB / "experiments/sim-2026"))
from sim import (FOREST_LAB, FOREST_NEW, LIVE, burned_before, config, factors_for, finds, forest_mask,   # noqa: E402
                 load_hab, score, weather)
from shroomy.score.downscale import Interpolator                                                        # noqa: E402

TUNED = dict(t=(1, 4, 10, 16), gate=False, shade_x=2.0)          # = site/scripts/lab-score.py "tuned"
RECIPES = {"live": LIVE, "tuned": TUNED}
FORESTS = {"2018": FOREST_LAB, "new": FOREST_NEW}
VERSIONS = [("live", "2018"), ("tuned", "2018"), ("live", "new"), ("tuned", "new")]   # Real asked for live, tuned, tuned + new trees
START, END = date(2025, 12, 1), date(2026, 11, 28)
MONTHS = [12, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
R = 25.0                      # circle radius, m
N_RAND = 4000
X0, Y0, RES = 426500.0, 3957500.0, 250.0
TREEMAP = next((LAB / "data/tree_mix").rglob("shroomy_tree_mix_10m_2025.tif"))


# ------------------------------------------------------------------ 1. monthly maps
def monthly_maps(habs):
    """mean daily score per month, per recipe, for every square that is forest in either layer."""
    union = np.zeros_like(forest_mask(habs["2018"]))
    for h in habs.values(): union |= forest_mask(h)
    rows, cols = np.nonzero(union)
    w = weather(date(2025, 10, 20), END)
    dates = [str(d) for d in w["dates"]]
    ref = habs["2018"]
    interp = Interpolator(np.c_[w["x"], w["y"]], np.c_[X0 + (cols + 0.5) * RES, Y0 - (rows + 0.5) * RES])
    clim = dict(np.load(config.PROCESSED / "weather" / "soil_climatology.npz"))
    acc = {k: np.zeros((12, len(rows))) for k in RECIPES}
    ndays = np.zeros(12)
    for t in range(dates.index(START.isoformat()), len(dates)):
        on = date.fromisoformat(dates[t]); m = MONTHS.index(on.month)
        f, inp, gate = factors_for(w, t, interp, ref, rows, cols, on, clim)
        ok = ~burned_before(ref, rows, cols, on)                    # forest membership is applied later
        for k, rc in RECIPES.items(): acc[k][m] += score(f, inp, gate, ok, rc)
        ndays[m] += 1
    maps = {k: (a / ndays[:, None]).astype("float32") for k, a in acc.items()}
    grid = np.full((560, 901), -1, "int32"); grid[rows, cols] = np.arange(len(rows))
    np.savez_compressed(OUT / "monthly_maps.npz", rows=rows, cols=cols, ndays=ndays, **maps)
    return rows, cols, grid, maps, ndays


# ------------------------------------------------------------------ 2-3. circles
def touched(x, y):
    """250 m squares (row, col) the 25 m circle touches."""
    r0, c0 = int((Y0 - y) // RES), int((x - X0) // RES)
    out = []
    for r in (r0 - 1, r0, r0 + 1):
        for c in (c0 - 1, c0, c0 + 1):
            cx0, cx1, cy1, cy0 = X0 + c * RES, X0 + (c + 1) * RES, Y0 - r * RES, Y0 - (r + 1) * RES
            dx = max(cx0 - x, 0, x - cx1); dy = max(cy0 - y, 0, y - cy1)
            if dx * dx + dy * dy <= R * R: out.append((r, c))
    return out


def tree_stats(tm, idx, x, y):
    """Tree map inside the 25 m circle: tree cover, pine/oak/other share of the canopy, confidence."""
    pr, pc = tm.index(x, y)
    win = rasterio.windows.Window(pc - 3, pr - 3, 7, 7)
    names = ("tree_cover", "pine", "oak", "other", "confidence")
    arr = tm.read([idx[b] for b in names], window=win, boundless=True, fill_value=np.nan)   # one read, all bands
    a = dict(zip(names, arr))
    rr, cc = np.mgrid[-3:4, -3:4]
    # pixel centres relative to the circle centre
    px = (pc + cc + 0.5) * 10 + X0 - x; py = Y0 - (pr + rr + 0.5) * 10 - y
    inside = px ** 2 + py ** 2 <= R * R
    tc = a["tree_cover"][inside]
    ok = np.isfinite(tc)
    if not ok.any(): return dict(tree_cover=None, pine=None, oak=None, other=None, confidence=None)
    tcs = np.nansum(tc[ok])
    sh = {k: (float(np.nansum(tc[ok] * np.nan_to_num(a[k][inside][ok])) / tcs) if tcs > 0 else None) for k in ("pine", "oak", "other")}
    conf = a["confidence"][inside][ok]
    return dict(tree_cover=float(np.mean(tc[ok])), **sh,
                confidence=float(np.average(np.nan_to_num(conf), weights=tc[ok])) if tcs > 0 else None)


def circle(grid, fmask, x, y):
    """Indexes (into the monthly maps) of the forest squares the circle touches, for one forest layer."""
    return [int(grid[r, c]) for r, c in touched(x, y) if 0 <= r < 559 and 0 <= c < 900 and fmask[r, c] and grid[r, c] >= 0]


# ------------------------------------------------------------------ helpers
def win(x, pool):
    pool = np.asarray(pool)
    return float(((pool < x).sum() + 0.5 * (pool == x).sum()) / len(pool))


def cluster_boot(vals, groups, n=1000, seed=7):
    vals = np.asarray(vals, float); groups = np.asarray(groups)
    if len(vals) == 0: return [float("nan")] * 3
    ug = np.unique(groups); by = [vals[groups == g] for g in ug]
    rng = np.random.default_rng(seed)
    ms = [np.concatenate([by[i] for i in rng.integers(0, len(ug), len(ug))]).mean() for _ in range(n)]
    return [float(vals.mean()), float(np.percentile(ms, 2.5)), float(np.percentile(ms, 97.5))]


def main():
    t0 = time.time()
    habs = {k: load_hab(p) for k, p in FORESTS.items()}
    fmasks = {k: forest_mask(h) for k, h in habs.items()}
    rows, cols, grid, maps, ndays = monthly_maps(habs)
    band = habs["2018"]["altitude_band"][rows, cols].astype(int)          # 1 low, 2 mid (600 m+), 3 high (1,200 m+)
    print(f"monthly maps: {len(rows):,} squares, days per month {ndays.astype(int).tolist()} ({time.time() - t0:.0f} s)", flush=True)

    rasterio.Env(GDAL_CACHEMAX=1024).__enter__()                      # keep decoded tree-map tiles in memory
    tm = rasterio.open(TREEMAP); tidx = {d: i + 1 for i, d in enumerate(tm.descriptions)}
    rng = np.random.default_rng(29)
    # random circles: a random forest square, a random point in it
    cache = OUT / "random_circles.json"
    rand = json.loads(cache.read_text()) if cache.exists() else {}
    for fk, fm in fmasks.items():
        if fk in rand: continue
        fr, fc = np.nonzero(fm)
        pick = rng.integers(0, len(fr), N_RAND)
        xs = X0 + (fc[pick] + rng.random(N_RAND)) * RES; ys = Y0 - (fr[pick] + rng.random(N_RAND)) * RES
        circ = [circle(grid, fm, x, y) for x, y in zip(xs, ys)]
        order = np.lexsort((xs, -ys // 2560))                      # visit by 256-px tile rows: fewer tile reads
        trees = [None] * N_RAND
        for i in order: trees[i] = tree_stats(tm, tidx, xs[i], ys[i])
        rand[fk] = dict(circ=circ, trees=trees, x=xs.tolist(), y=ys.tolist())
        print(f"  random circles, forest {fk} ({time.time() - t0:.0f} s)", flush=True)
    cache.write_text(json.dumps(rand))
    print(f"random circles done ({time.time() - t0:.0f} s)")

    recs = [r for r in finds() if r["tier"] in ("exact", "candidate")]        # saprotrophs kept for the "all mushrooms" run
    spots = sorted(recs, key=lambda r: (r["tier"] != "exact", r["date"], r["id"]))      # exact first when merging
    for r in spots: r["trees25"] = tree_stats(tm, tidx, r["x"], r["y"])

    per_ver = {}
    summary, rows_out = {"days_per_month": dict(zip([MON[m - 1] for m in MONTHS], ndays.astype(int).tolist())),
                         "squares": {k: int(m.sum()) for k, m in fmasks.items()}}, []
    RUNS = (("exact", ("exact",), False), ("exact + candidate", ("exact", "candidate"), False),
            ("all mushrooms, saprotrophs too (exact + candidate)", ("exact", "candidate"), True))
    for tier_name, tiers, with_sapro in RUNS:
        S = summary[tier_name] = {}
        for fk, fm in fmasks.items():
            # same day + same 250 m square = one find spot, counted within each run (exact kept first)
            seen, sel = set(), []
            for r in spots:
                if r["tier"] not in tiers or (not with_sapro and r["grows"] == "saprotroph"): continue
                k = (r["date"], r["row"], r["col"])
                if k in seen: continue
                seen.add(k); sel.append((r, circle(grid, fm, r["x"], r["y"])))
            inside = [(r, c) for r, c in sel if c]
            S[f"forest {fk}"] = {"spots_all": len(sel), "spots_inside": len(inside),
                                 "per_month": {MON[m - 1]: sum(r["month"] == m for r, _ in inside) for m in MONTHS},
                                 "tree_mushrooms": sum(r["grows"] == "tree mushroom" for r, _ in inside)}
            # extra question: trees in the circles, finds vs random circles in the same forest
            tr = {}
            for k in ("tree_cover", "pine", "oak", "other", "confidence"):
                a = np.array([r["trees25"][k] for r, _ in inside if r["trees25"][k] is not None])
                b = np.array([t[k] for t in rand[fk]["trees"] if t[k] is not None])
                d = [np.median(rng.choice(a, len(a))) - np.median(rng.choice(b, len(b))) for _ in range(1000)] if len(a) else [np.nan]
                tr[k] = dict(finds_median=float(np.median(a)) if len(a) else None, random_median=float(np.median(b)),
                             finds_mean=float(a.mean()) if len(a) else None, random_mean=float(b.mean()),
                             win=win_mean(a, b), diff_median_range=[float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))])
            S[f"forest {fk}"]["trees"] = tr
            for rk, fk2 in VERSIONS:
                if fk2 != fk: continue
                M = maps[rk]
                rc_ = [cc for cc in rand[fk]["circ"] if cc]
                RB = np.array([M[:, cc].max(axis=1) for cc in rc_]).T          # 12 x random circles: best square
                RM = np.array([M[:, cc].mean(axis=1) for cc in rc_]).T         # same, mean of touched squares
                RA = np.array([band[cc[int(np.argmax(M[:, cc].mean(axis=0)))]] for cc in rc_])  # altitude band of the circle
                fsq = np.nonzero(fm[rows, cols])[0]
                vals = defaultdict(list)
                for r, c in inside:
                    mi = MONTHS.index(r["month"])
                    best, mean = M[mi, c].max(), M[mi, c].mean()
                    w_ = win(best, RB[mi])
                    vals["win_same_alt"].append(win(best, RB[mi][RA == band[c[int(np.argmax(M[mi, c]))]]]))
                    vals["win"].append(w_); vals["win_mean_rule"].append(win(mean, RM[mi]))
                    vals["rank_squares"].append(win(best, M[mi, fsq]))
                    vals["top10"].append(w_ >= 0.9); vals["top25"].append(w_ >= 0.75); vals["top50"].append(w_ >= 0.5)
                    vals["month"].append(r["month"]); vals["day"].append(r["date"])
                    if tier_name == "exact + candidate":
                        rows_out.append(dict(id=r["id"], version=f"{rk}/{fk}", month=r["month"], best=float(best), mean=float(mean), win=w_))
                g = vals["day"]
                res = {k: cluster_boot(vals[k], g) for k in ("win", "win_mean_rule", "win_same_alt", "rank_squares", "top10", "top25", "top50")}
                per_ver[(tier_name, rk, fk)] = (vals["win"], g, vals["win_same_alt"])
                if rk == "tuned" and ("live", fk) in [(a, b) for a, b in VERSIONS]:
                    lw, lg, la = per_ver[(tier_name, "live", fk)] if (tier_name, "live", fk) in per_ver else (None, None, None)
                    if lw is not None:
                        res["vs_live"] = cluster_boot(np.array(vals["win"]) - np.array(lw), g)
                        res["vs_live_same_alt"] = cluster_boot(np.array(vals["win_same_alt"]) - np.array(la), g)
                res["n"] = len(g); res["outing_days"] = len(set(g))
                res["by_month"] = {}
                for m in MONTHS:
                    ii = [i for i, mm in enumerate(vals["month"]) if mm == m]
                    res["by_month"][MON[m - 1]] = dict(n=len(ii), win=float(np.mean([vals["win"][i] for i in ii])) if ii else None,
                                                       top25=float(np.mean([vals["top25"][i] for i in ii])) if ii else None,
                                                       forest_mean_score=float(M[MONTHS.index(m), fsq].mean()))
                S[f"{rk} / forest {fk}"] = res
                print(f"[{tier_name:17s}] {rk:5s} forest {fk:4s} n={res['n']:3d} ({res['outing_days']} days)  win {res['win'][0] * 100:4.0f}%"
                      f" ({res['win'][1] * 100:.0f}-{res['win'][2] * 100:.0f})  top10 {res['top10'][0] * 100:3.0f}%  top25 {res['top25'][0] * 100:3.0f}%"
                      f"  top50 {res['top50'][0] * 100:3.0f}%  (mean rule {res['win_mean_rule'][0] * 100:.0f}%, vs squares {res['rank_squares'][0] * 100:.0f}%)"
                      f"  same altitude {res['win_same_alt'][0] * 100:.0f}% ({res['win_same_alt'][1] * 100:.0f}-{res['win_same_alt'][2] * 100:.0f})"
                      + (f"  tuned-live {res['vs_live'][0] * 100:+.0f} ({res['vs_live'][1] * 100:+.0f}..{res['vs_live'][2] * 100:+.0f}),"
                         f" same altitude {res['vs_live_same_alt'][0] * 100:+.0f} ({res['vs_live_same_alt'][1] * 100:+.0f}..{res['vs_live_same_alt'][2] * 100:+.0f})" if "vs_live" in res else ""))
    near = near_test(maps, rows, cols, fmasks, band)
    near_finds = near.pop("_finds")                 # private spots: viewer only, never in summary.json
    summary["near (within 5 km)"] = near
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1, default=float))
    (OUT / "per_find.json").write_text(json.dumps(rows_out))
    viewer_data(rows, cols, grid, maps, fmasks, spots, near_finds)
    print(f"✓ done ({time.time() - t0:.0f} s)")


def win_mean(a, b):
    if len(a) == 0: return None
    b = np.sort(b)
    return float(np.mean([(np.searchsorted(b, x, "left") + np.searchsorted(b, x, "right")) / 2 / len(b) for x in a]))


# ------------------------------------------------------------------ 6. viewer data (local only)
def viewer_data(rows, cols, grid, maps, fmasks, spots, near_finds=()):
    """Monthly maps on the sim-2026 viewer's squares (same index image), + finds of all years by month."""
    V = LAB / "experiments/sim-2026/viewer/data"
    sq = np.load(LAB / "experiments/sim-2026/results/squares.npz")
    j = grid[sq["rows"], sq["cols"]]
    for rk in RECIPES:
        a = np.zeros((12, len(j)), "uint8")
        ok = j >= 0
        a[:, ok] = np.clip(np.rint(maps[rk][:, j[ok]]), 0, 100).astype("uint8")
        a.tofile(V / f"typ_{rk}.bin")
    for fk, fm in fmasks.items():
        fm[sq["rows"], sq["cols"]].astype("uint8").tofile(V / f"typ_forest_{fk}.bin")
    feats = [{"type": "Feature", "geometry": {"type": "Point", "coordinates": [round(r["lon"], 5), round(r["lat"], 5)]},
              "properties": dict(month=r["month"], year=r["year"], tier=r["tier"], grows=r["grows"], km=0,
                                 name=r["species"] or r["genus"] or "(no name)", date=r["date"],
                                 inside={fk: bool(circle(grid, fm, r["x"], r["y"])) for fk, fm in fmasks.items()},
                                 **{f"t_{k}": v for k, v in r["trees25"].items()})} for r in spots]
    feats += [{"type": "Feature", "geometry": {"type": "Point", "coordinates": [round(r["lon"], 5), round(r["lat"], 5)]},
               "properties": dict(month=r["month"], year=r["year"], tier="near", grows=r["grows"], km=round(r["radius"] / 1000, 1),
                                  name=r["name"] or "(no name)", date=r["date"], place=r.get("place") or "",
                                  inside=r["inside"])} for r in near_finds]
    (V / "typ_finds.json").write_text(json.dumps({"type": "FeatureCollection", "features": feats}))
    (V / "typ_meta.json").write_text(json.dumps({"months": [MON[m - 1] for m in MONTHS], "recipes": list(RECIPES),
                                                 "forests": list(fmasks), "first": START.isoformat(), "last": END.isoformat()}))


# ------------------------------------------------------------------ 7. "near" finds (within 5 km), added 29 Nov
NEAR_SRC = LAB / "site/data/web-private/finds_full.json"     # the lab's merged Past finds (experiments/01-past-finds)
GROW = {"tree": "tree mushroom", "sapro": "saprotroph", "unsorted": "not sorted"}


def near_test(maps, rows, cols, fmasks, band):
    """Village-level finds (museum, DNA, papers…: the place is known to 1-5 km, set by the finds project's rules).
    A 25 m circle makes no sense for them, so each is a circle as wide as its place uncertainty (its acc_m),
    scored as the MEAN month score of the forest squares inside it, and compared with random forest circles of
    the same size (centred on random forest squares), same month. Saprotrophs out (side line with them)."""
    from scipy.spatial import cKDTree
    from pyproj import Transformer
    recs = json.load(open(NEAR_SRC))["records"]
    to_utm = Transformer.from_crs("EPSG:4326", "EPSG:32636", always_xy=True)
    seen, nf = set(), []
    for r in recs:
        if r.get("lq") != "near" or r.get("group") != "mushroom" or not r.get("month") or not r.get("acc_m"): continue
        k = ((r["date"] or "")[:10], round(r["lat"], 3), round(r["lon"], 3), r["name"])
        if k in seen: continue
        seen.add(k)
        x, y = to_utm.transform(r["lon"], r["lat"])
        nf.append(dict(r, x=x, y=y, radius=float(min(max(r["acc_m"], 1000), 5000)), grows=GROW.get(r.get("grow"), "not sorted"),
                       place=r.get("place")))
    out = {}
    rng = np.random.default_rng(5)
    cxy = np.c_[X0 + (cols + 0.5) * RES, Y0 - (rows + 0.5) * RES]
    for fk, fm in fmasks.items():
        fidx = np.nonzero(fm[rows, cols])[0]
        tree = cKDTree(cxy[fidx])
        for r in nf: r.setdefault("inside", {})[fk] = bool(tree.query_ball_point([r["x"], r["y"]], r["radius"]))
        radii = sorted({r["radius"] for r in nf})
        rand = {}
        for rad in radii:                      # 1,500 random forest circles of each size
            c = cxy[fidx[rng.integers(0, len(fidx), 1500)]] + (rng.random((1500, 2)) - 0.5) * RES
            rand[rad] = [fidx[np.array(ii)] for ii in tree.query_ball_point(c, rad) if ii]
        for rk, fk2 in VERSIONS:
            if fk2 != fk: continue
            M = maps[rk]
            RMn = {rad: np.array([M[:, ii].mean(axis=1) for ii in rand[rad]]).T for rad in radii}
            for gname, keep in (("tree mushrooms", ("tree mushroom",)), ("not saprotrophs", ("tree mushroom", "not sorted")),
                                ("all mushrooms", ("tree mushroom", "not sorted", "saprotroph"))):
                sel = [r for r in nf if r["grows"] in keep and r["inside"][fk]]
                w, g, mon = [], [], []
                for r in sel:
                    mi = MONTHS.index(r["month"])
                    ii = fidx[np.array(tree.query_ball_point([r["x"], r["y"]], r["radius"]))]
                    w.append(win(M[mi, ii].mean(), RMn[r["radius"]][mi])); g.append(r["date"] or f"{r['year']}-{r['month']}"); mon.append(r["month"])
                res = dict(n=len(w), win=cluster_boot(w, g), top25=cluster_boot([x >= .75 for x in w], g),
                           top10=cluster_boot([x >= .9 for x in w], g),
                           per_month={MON[m - 1]: sum(x == m for x in mon) for m in MONTHS},
                           by_month={MON[m - 1]: (round(float(np.mean([x for x, mm in zip(w, mon) if mm == m])), 3)
                                                  if m in mon else None) for m in MONTHS})
                out.setdefault(gname, {})[f"{rk} / forest {fk}"] = res
                print(f"[near, {gname:16s}] {rk:5s} forest {fk:4s} n={res['n']:3d}  win {res['win'][0] * 100:4.0f}% "
                      f"({res['win'][1] * 100:.0f}-{res['win'][2] * 100:.0f})  top10 {res['top10'][0] * 100:3.0f}%  top25 {res['top25'][0] * 100:3.0f}%", flush=True)
    out["_finds"] = nf
    return out


if __name__ == "__main__":
    main()
