"""Tree-mix switch: today's 250 m score rebuilt on the NEW tree layer (15% tree cover), for the lab map only.

Same code, same saved weather run (data/processed/weather/run_2026-11-27.npz, no new weather calls),
same 8 days as the lab map; only the habitat file differs (results/habitat_250m_treemix15.tif, burns applied
the same way). The lab's own score files are NOT touched: the day maps are written to a temp folder.
Out: site/web/public/data/lab_cells_new.pmtiles  (layer "cells": s0..s7 = score per day, like cells.pmtiles)
     site/web/public/data/lab_cells_new.json      (square counts for the note)
Run: site/pipeline/.venv/bin/python experiments/tree-mix/export_score_new.py
"""
import contextlib, io, json, sys, tempfile
from pathlib import Path

import numpy as np
import rasterio
from pyproj import Transformer

LAB = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(LAB / "site/pipeline"))
from shroomy import config                                    # noqa: E402
from shroomy.export.web import write_pmtiles                  # noqa: E402
from shroomy.grid import habitat_grid                         # noqa: E402
from shroomy.score import today                               # noqa: E402

HAB = LAB / "experiments/tree-mix/results/habitat_250m_treemix15.tif"
RUN = config.PROCESSED / "weather/run_2026-11-27.npz"
OUT = LAB / "site/web/public/data/lab_cells_new.pmtiles"
DAYS = 8


def load_new(on=None):
    from shroomy.habitat import burns
    with rasterio.open(HAB) as src:
        hab = {src.descriptions[i]: src.read(i + 1) for i in range(src.count)}
    return burns.apply(hab, on)


def main():
    meta = json.loads((LAB / "site/web/public/data/meta.json").read_text())
    assert meta["weather_run"] == "2026-11-27" and len(meta["days"]) == DAYS, "lab map data changed: check RUN"
    today.load_habitat = load_new                       # this script only: score on the new tree layer
    scores = []
    with tempfile.TemporaryDirectory() as t:
        today.OUT = Path(t)
        for off in range(DAYS):
            with contextlib.redirect_stdout(io.StringIO()):
                tif = today.score_day(RUN, off)
            with rasterio.open(tif) as s:
                scores.append(s.read(1))
    S = np.stack(scores)
    rows, cols = np.nonzero(np.isfinite(S).all(axis=0))
    g = habitat_grid()
    to_ll = Transformer.from_crs(g.crs, "EPSG:4326", always_xy=True)
    feats = []
    for r, c in zip(rows, cols):
        x0, y1 = g.west + c * g.res, g.north - r * g.res
        xs, ys = to_ll.transform([x0, x0 + g.res, x0 + g.res, x0, x0], [y1, y1, y1 - g.res, y1 - g.res, y1])
        feats.append({"type": "Feature", "properties": {f"s{d}": int(round(float(S[d, r, c]))) for d in range(DAYS)},
                      "geometry": {"type": "Polygon", "coordinates": [[[round(a, 5), round(b, 5)] for a, b in zip(xs, ys)]]}})
    with tempfile.TemporaryDirectory() as t:
        gj = Path(t) / "cells.geojson"
        gj.write_text(json.dumps({"type": "FeatureCollection", "features": feats}, separators=(",", ":")))
        write_pmtiles(gj, OUT, "cells", 6, 13)
    # old = the squares the lab map draws now (2018 forest + 15% pine squares), from its own score files
    old = np.stack([rasterio.open(config.PROCESSED / f"scores/score_{d['date']}.tif").read(1) for d in meta["days"]])
    o, n = np.isfinite(old).all(axis=0), np.isfinite(S).all(axis=0)
    both = o & n
    info = dict(new_squares=int(n.sum()), old_squares=int(o.sum()), both=int(both.sum()),
                only_old=int((o & ~n).sum()), only_new=int((n & ~o).sum()),
                same_score_where_both=bool(np.allclose(old[:, both], S[:, both], atol=0.01)))
    OUT.with_suffix(".json").write_text(json.dumps(info, indent=1))
    print(f"✓ {OUT.relative_to(LAB)} ({OUT.stat().st_size / 1e6:.1f} MB)", json.dumps(info))


if __name__ == "__main__":
    main()
