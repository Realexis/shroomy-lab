"""2026 simulation, add-on: does the "cold preference" just follow where people walk?

Easy-to-reach places: distance from each 250 m square's centre to the nearest road and the nearest forest
track or footpath, from the lab's own OpenStreetMap basemap (web/public/tiles/basemap.pmtiles, zoom 14;
ODbL). No download. Small paths missing from OpenStreetMap are missed here too.

Checks (2026 finds, exact + candidate, and tree mushrooms only; events inside each version's forest):
  1. How close are finds to a road / track / path, compared with random forest squares?
  2. Are cold squares easier to reach? (forest squares by altitude band: share within 250 m of a road or path)
  3. The WHERE test again, but each find is compared only with forest squares that are about as easy to
     reach (same distance band). If "tuned" (cold) beats "live" only because cold places are near paths,
     its lead shrinks here.
  4. The same, comparing each find only with forest in the same altitude band (low / mid / high).
  5. Where people go at all: iNaturalist outings (one person, one day, any living thing recorded inside the
     scored forest; data/finds/raw/effort.json from experiment 06): share that reach the high Troodos.
Out: results/access.json (git-ignored; totals only) and printed tables.
Run: site/pipeline/.venv/bin/python experiments/sim-2026/access.py
"""
import json

import numpy as np
import pyogrio
import shapely

from sim import LAB, RESULTS, boot, events, finds, win

BASEMAP = LAB / "site/web/public/tiles/basemap.pmtiles"
CACHE = RESULTS / "access_lines.npz"
ROAD = {"highway", "major_road", "minor_road"}
PATH = {"track", "path", "footway", "steps", "bridleway"}
BANDS = [0, 100, 250, 500, 1000, np.inf]
LABELS = ["under 100 m", "100-250 m", "250-500 m", "500 m-1 km", "over 1 km"]


def lines():
    df = pyogrio.read_dataframe(BASEMAP, layer="roads", columns=["kind", "kind_detail"], ZOOM_LEVEL=14).to_crs("EPSG:32636")
    road = df[df["kind"].isin(list(ROAD))].geometry.values
    path = df[(df["kind"] == "path") & df["kind_detail"].isin(list(PATH))].geometry.values
    return road, path


def distances(xy, geoms):
    tree = shapely.STRtree(geoms)
    pts = shapely.points(xy)
    _, d = tree.query_nearest(pts, return_distance=True, all_matches=False)
    return d


def main():
    sq = np.load(RESULTS / "squares.npz")
    rows, cols = sq["rows"], sq["cols"]
    xy = np.c_[426500 + (cols + 0.5) * 250, 3957500 - (rows + 0.5) * 250]
    if CACHE.exists():
        c = np.load(CACHE); d_road, d_path = c["d_road"], c["d_path"]
    else:
        road, path = lines()
        d_road, d_path = distances(xy, road), distances(xy, path)
        np.savez_compressed(CACHE, d_road=d_road, d_path=d_path)
    d_any = np.minimum(d_road, d_path)
    band = np.digitize(d_any, BANDS[1:-1])
    import rasterio
    with rasterio.open(LAB / "site/data/processed/habitat_250m.tif") as s:
        alt = s.read(s.descriptions.index("altitude_band") + 1)[rows, cols]
        elev = s.read(s.descriptions.index("elevation_m") + 1)[rows, cols]
    pos = {(r, c): i for i, (r, c) in enumerate(zip(rows, cols))}
    out = {}

    # 2. cold vs easy to reach (lab forest squares)
    forest = sq["forest_lab"]
    out["by_altitude"] = {}
    print("forest squares (lab forest): share within 250 m of a road or path, median distance")
    for b, name in ((1, "low"), (2, "mid"), (3, "high")):   # 0 = sea, 1 = under 600 m, 2 = 600-1,200 m, 3 = 1,200 m+
        m = forest & (alt == b)
        if not m.any(): continue
        out["by_altitude"][name] = dict(squares=int(m.sum()), within_250m=float((d_any[m] <= 250).mean()),
                                        median_m=float(np.median(d_any[m])), median_road_m=float(np.median(d_road[m])))
        print(f"  {name:4s} {m.sum():6d} squares  within 250 m: {(d_any[m] <= 250).mean() * 100:3.0f}%"
              f"  median to road or path {np.median(d_any[m]):5.0f} m  to road {np.median(d_road[m]):5.0f} m")

    # load day maps
    maps, dates = {}, None
    for v in ("live", "lab", "new", "tuned"):
        parts = [np.load(RESULTS / f"days_{v}_2026-{m:02d}.npz") for m in range(1, 13) if (RESULTS / f"days_{v}_2026-{m:02d}.npz").exists()]
        maps[v] = np.concatenate([p["score"] for p in parts]); dates = [str(d) for p in parts for d in p["dates"]]

    recs = [r for r in finds() if r["year"] == 2026 and r["tier"] in ("exact", "candidate") and r["date"] <= dates[-1]]
    for gname, sel in (("exact + candidate", lambda r: True), ("tree mushrooms", lambda r: r["grows"] == "tree mushroom")):
        ev = events([r for r in recs if sel(r)])
        idx = np.array([pos[(e["row"], e["col"])] for e in ev])
        # 1. how easy to reach, finds vs random forest
        rnd = np.random.default_rng(3).choice(np.nonzero(forest)[0], 3000, replace=False)
        o = dict(events=len(ev), find_median_m=float(np.median(d_any[idx])), forest_median_m=float(np.median(d_any[rnd])),
                 find_within_250m=float((d_any[idx] <= 250).mean()), forest_within_250m=float((d_any[rnd] <= 250).mean()),
                 find_high_share=float((alt[idx] == 3).mean()), forest_high_share=float((alt[rnd] == 3).mean()),
                 find_bands=[int((band[idx] == k).sum()) for k in range(5)])
        print(f"\n== {gname}: {len(ev)} events")
        print(f"  median distance to road or path: finds {o['find_median_m']:.0f} m vs forest {o['forest_median_m']:.0f} m;"
              f" within 250 m: {o['find_within_250m'] * 100:.0f}% vs {o['forest_within_250m'] * 100:.0f}%;"
              f" high Troodos (1,200 m+): {o['find_high_share'] * 100:.0f}% vs {o['forest_high_share'] * 100:.0f}%")
        # 3. WHERE, all forest vs same-access forest
        o["where"] = {}
        for v in maps:
            fv = sq[f"forest_{v}"]
            allw, samew, samealt = [], [], []
            for e, i in zip(ev, idx):
                if not fv[i]: continue
                t = dates.index(e["date"]); x = maps[v][t, i]
                allw.append(win(x, maps[v][t, fv]))
                samew.append(win(x, maps[v][t, fv & (band == band[i])]))
                samealt.append(win(x, maps[v][t, fv & (alt == alt[i])]))
            o["where"][v] = dict(n=len(allw), all_forest=boot(allw), same_access=boot(samew), same_altitude=boot(samealt),
                                 top10_alt=float(np.mean(np.array(samealt) >= .9)),
                                 top10_all=float(np.mean(np.array(allw) >= .9)), top10_same=float(np.mean(np.array(samew) >= .9)))
            w = o["where"][v]
            print(f"  {v:6s} n={w['n']:3d}  vs all forest {w['all_forest'][0] * 100:4.0f}% (top10 {w['top10_all'] * 100:3.0f}%)"
                  f"   vs equally easy-to-reach forest {w['same_access'][0] * 100:4.0f}% ({w['same_access'][1] * 100:.0f}-{w['same_access'][2] * 100:.0f}) (top10 {w['top10_same'] * 100:3.0f}%)"
                  f"   vs same altitude band {w['same_altitude'][0] * 100:4.0f}% (top10 {w['top10_alt'] * 100:3.0f}%)")
        out[gname] = o
    # 5. where people record anything (effort), forest outings reaching the high band
    eff = json.load(open(LAB / "data/finds/raw/effort.json"))
    from pyproj import Transformer
    ex, ey = Transformer.from_crs("EPSG:4326", "EPSG:32636", always_xy=True).transform([e["lon"] for e in eff], [e["lat"] for e in eff])
    er = np.floor((3957500 - np.array(ey)) / 250).astype(int); ec = np.floor((np.array(ex) - 426500) / 250).astype(int)
    lab_forest = {(r, c) for r, c in zip(rows[forest], cols[forest])}
    alt_of = dict(zip(zip(rows, cols), alt))
    days = {}
    for e, r, c in zip(eff, er, ec):
        if (r, c) in lab_forest: days.setdefault((e["u"], e["d"]), []).append(alt_of[(r, c)])
    reach = np.array([max(b) == 3 for b in days.values()])
    out["outings"] = dict(person_days=len(reach), reach_high=float(reach.mean()), forest_high=float((alt[forest] == 3).mean()))
    print(f"\nforest outings (any living thing recorded, 2022-26): {len(reach)}; reaching the high Troodos: {reach.mean() * 100:.0f}%"
          f" (high Troodos = {(alt[forest] == 3).mean() * 100:.1f}% of the forest)")
    (RESULTS / "access.json").write_text(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
