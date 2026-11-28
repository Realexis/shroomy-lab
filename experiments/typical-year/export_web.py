"""Typical-year test, step 3b: the lab map view (a two-week slider / Play through the year).

Writes, for the MAIN weather year (Sep 2025 - Aug 2026) only, to keep it light on phones:
  site/web/public/data/lab_year.pmtiles   layer "year": per forest square l0..l23 (live score)
                                          and b0..b23 (lab score), 0-100 in steps of 5 (lighter tiles), window 0 = 1-14 Sep
  site/web/public/data/lab_year_finds.geojson   the pooled find events (any year) with their window
Run: site/pipeline/.venv/bin/python experiments/typical-year/export_web.py [--tag=NAME]
"""
import json, tempfile
from pathlib import Path

import numpy as np
from pyproj import Transformer

from common import LAB, MAIN_YEAR, RESULTS, TAG, WINDOWS, label, pooled_finds
from shroomy.export.web import write_pmtiles
from shroomy.grid import habitat_grid


def main():
    M = dict(np.load(RESULTS / f"maps_{TAG}.npz"))
    live, lab = M[f"score_live_{MAIN_YEAR}"], M[f"score_lab_{MAIN_YEAR}"]
    g = habitat_grid()
    to_ll = Transformer.from_crs(g.crs, "EPSG:4326", always_xy=True)
    feats = []
    for i, (r, c) in enumerate(zip(M["rows"], M["cols"])):
        if live[:, i].max() < 0.5 and lab[:, i].max() < 0.5: continue           # never scored (e.g. burned)
        x0, y0 = g.west + c * g.res, g.north - r * g.res
        lon, lat = to_ll.transform([x0, x0 + g.res, x0 + g.res, x0, x0], [y0, y0, y0 - g.res, y0 - g.res, y0])
        p = {f"l{k}": int(5 * round(live[k, i] / 5)) for k in range(len(WINDOWS))}
        p.update({f"b{k}": int(5 * round(lab[k, i] / 5)) for k in range(len(WINDOWS))})
        feats.append({"type": "Feature", "properties": p,
                      "geometry": {"type": "Polygon", "coordinates": [[[round(a, 5), round(b, 5)] for a, b in zip(lon, lat)]]}})
    out = LAB / "site/web/public/data/lab_year.pmtiles"
    with tempfile.TemporaryDirectory() as t:
        gj = Path(t) / "year.geojson"
        gj.write_text(json.dumps({"type": "FeatureCollection", "features": feats}, separators=(",", ":")))
        write_pmtiles(gj, out, "year", 6, 12)
    print(f"✓ {len(feats):,} squares -> {out.relative_to(LAB)} ({out.stat().st_size // 1024} kB)")

    _, events = pooled_finds()
    fe = [{"type": "Feature", "geometry": {"type": "Point", "coordinates": [round(e["lon"], 4), round(e["lat"], 4)]},
           "properties": {"w": e["win"], "grp": e["grp"], "date": e["date"], "n": e["n"], "name": e["names"][0]}}
          for e in events]
    fo = LAB / "site/web/public/data/lab_year_finds.geojson"
    fo.write_text(json.dumps({"type": "FeatureCollection", "features": fe}, separators=(",", ":"), ensure_ascii=False))
    print(f"✓ {len(fe)} find events -> {fo.relative_to(LAB)} ({fo.stat().st_size // 1024} kB)")
    print("windows:", [label(k) for k in range(len(WINDOWS))])


if __name__ == "__main__":
    main()
