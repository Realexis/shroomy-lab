"""2026 simulation, Part B step 4: data for the LOCAL-ONLY 2026 viewer (never published, never committed).

Out: experiments/sim-2026/viewer/data/ (git-ignored; holds exact find spots)
  meta.json                 dates, versions, image corners, square count
  index.bin                 uint16 per image pixel: which square (65535 = none); Web Mercator image
  <version>_2026-MM.bin     uint8 days x squares (the day maps from simulate.py, as raw bytes)
  finds.json                the dated 2026 finds (all three tiers), with each version's score that day
Run: site/pipeline/.venv/bin/python experiments/sim-2026/viewer/make_data.py
"""
import json, math, sys
from pathlib import Path

import numpy as np
from pyproj import Transformer

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from sim import RESULTS, all_versions, finds                   # noqa: E402

OUT = HERE / "data"; OUT.mkdir(exist_ok=True)
W = 2400                                                     # image width in pixels (~95 m each)


def merc(lon, lat):
    return lon * math.pi / 180, math.log(math.tan(math.pi / 4 + lat * math.pi / 360))


def main():
    sq = np.load(RESULTS / "squares.npz")
    rows, cols = sq["rows"], sq["cols"]
    to_ll = Transformer.from_crs("EPSG:32636", "EPSG:4326", always_xy=True)
    to_utm = Transformer.from_crs("EPSG:4326", "EPSG:32636", always_xy=True)
    west0, north0, res = 426500.0, 3957500.0, 250.0
    xs = west0 + np.r_[cols, cols + 1] * res; ys = north0 - np.r_[rows, rows + 1] * res
    lon, lat = to_ll.transform(xs, ys)
    w_, e_, s_, n_ = lon.min() - .01, lon.max() + .01, lat.min() - .01, lat.max() + .01
    (mx0, my0), (mx1, my1) = merc(w_, n_), merc(e_, s_)
    H = int(round(W * (my0 - my1) / (mx1 - mx0)))
    # every image pixel centre -> lon/lat -> UTM -> 250 m square -> its number in `squares`
    px = (np.arange(W) + 0.5) / W * (mx1 - mx0) + mx0
    py = my0 - (np.arange(H) + 0.5) / H * (my0 - my1)
    plon = np.degrees(px)[None, :].repeat(H, 0)
    plat = np.degrees(2 * np.arctan(np.exp(py)) - math.pi / 2)[:, None].repeat(W, 1)
    ux, uy = to_utm.transform(plon.ravel(), plat.ravel())
    c = np.floor((np.asarray(ux) - west0) / res).astype(int); r = np.floor((north0 - np.asarray(uy)) / res).astype(int)
    lookup = np.full((560, 901), 65535, "uint16")
    lookup[rows, cols] = np.arange(len(rows), dtype="uint16")
    ok = (r >= 0) & (r < 560) & (c >= 0) & (c < 901)
    idx = np.full(r.shape, 65535, "uint16"); idx[ok] = lookup[r[ok], c[ok]]
    idx.astype("<u2").tofile(OUT / "index.bin")

    V = list(all_versions())
    for v in V:                                               # which squares each version draws (its forest)
        sq[f"forest_{v}"].astype("uint8").tofile(OUT / f"forest_{v}.bin")
    dates, maps = None, {}
    for v in V:
        ds, arrs = [], []
        for m in range(1, 13):
            f = RESULTS / f"days_{v}_2026-{m:02d}.npz"
            if not f.exists(): continue
            p = np.load(f); p["score"].astype("uint8").tofile(OUT / f"{v}_2026-{m:02d}.bin")
            ds += [str(d) for d in p["dates"]]; arrs.append(p["score"])
        dates, maps[v] = ds, np.concatenate(arrs)
    pos = {(a, b): i for i, (a, b) in enumerate(zip(rows, cols))}
    fs = []
    for r_ in finds():
        if r_["year"] != 2026 or r_["date"] > dates[-1]: continue
        t, i = dates.index(r_["date"]), pos[(r_["row"], r_["col"])]
        fs.append(dict(date=r_["date"], tier=r_["tier"], grows=r_["grows"], name=r_["species"] or r_["genus"] or "mushroom (no name)",
                       lon=round(r_["lon"], 5), lat=round(r_["lat"], 5), acc=r_["accuracy_m"], src=r_["source"],
                       tree=r_["tm_tree_cover"], scores={v: int(maps[v][t, i]) for v in V},
                       forest={v: bool(sq[f"forest_{v}"][i]) for v in V}))
    (OUT / "finds.json").write_text(json.dumps({"type": "FeatureCollection", "features": [
        {"type": "Feature", "geometry": {"type": "Point", "coordinates": [f.pop("lon"), f.pop("lat")]}, "properties": f}
        for f in fs]}))
    months = sorted({d[:7] for d in dates})
    (OUT / "meta.json").write_text(json.dumps(dict(
        versions=V, dates=dates, months={m: [d for d in dates if d.startswith(m)] for m in months},
        squares=int(len(rows)), width=W, height=H, corners=[[w_, n_], [e_, n_], [e_, s_], [w_, s_]],
        finds=len(fs)), indent=0))
    print(f"✓ viewer data: {W}x{H} image, {len(rows):,} squares, {len(dates)} days, {len(fs)} finds, "
          f"{sum(f.stat().st_size for f in OUT.iterdir()) / 1e6:.0f} MB")


if __name__ == "__main__":
    main()
