"""2026 simulation, Part A: load the Cyprus Mushroom Finds export and snap every find to the map.

In:  data/finds/finds_for_lab.csv (copied from the Cyprus Mushroom Finds project; git-ignored, private)
Out: data/finds/finds_sim2026.json (git-ignored, private: exact find spots)
     one record per row, the three tiers kept apart (exact / candidate / any_mushroom), plus:
       row, col        its 250 m map square (EPSG:32636 grid, 900 x 559 squares)
       px_row, px_col  its 10 m pixel in the 2025 tree map
       tm_tree_cover, tm_pine, tm_oak, tm_other, tm_confidence  (that pixel; shares 0-1, NaN = no data)
       forest_live / forest_lab / forest_new   inside each version's scored forest (partner tree, open)
       grows           tree mushroom / saprotroph (dead wood or plant litter) / not sorted (sim.growth_group)
Run: site/pipeline/.venv/bin/python experiments/sim-2026/load_finds.py
"""
import csv, json, math, sys
from collections import Counter
from pathlib import Path

import numpy as np
import rasterio
from pyproj import Transformer

LAB = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(LAB / "experiments/sim-2026"))
from sim import VERSIONS, forest_mask, growth_group, load_hab   # noqa: E402

SRC = LAB / "data/finds/finds_for_lab.csv"
# substrate seen in the photo check (only for finds without a species), from the finds project's own file
_FP = LAB.parent / "cyprus-mushroom-finds/data/finds.json"
_fp = json.load(open(_FP)) if _FP.exists() else {"records": []}
SUBSTRATE = {r["id"]: r.get("substrate") for r in (_fp["records"] if isinstance(_fp, dict) else _fp)}
OUT = LAB / "data/finds/finds_sim2026.json"
TREEMAP = next((LAB / "data/tree_mix").rglob("shroomy_tree_mix_10m_2025.tif"))
BANDS = ("tree_cover", "pine", "oak", "other", "confidence")


def main():
    rows = list(csv.DictReader(open(SRC, newline="")))
    to_utm = Transformer.from_crs("EPSG:4326", "EPSG:32636", always_xy=True)
    habs = {v: load_hab(p) for v, (p, _) in VERSIONS.items()}
    masks = {v: forest_mask(h) for v, h in habs.items()}
    tr = next(iter(habs.values()))["transform"]
    out = []
    with rasterio.open(TREEMAP) as tm:
        idx = {d: i + 1 for i, d in enumerate(tm.descriptions)}
        for r in rows:
            lat, lon = float(r["lat"]), float(r["lon"])
            x, y = to_utm.transform(lon, lat)
            row, col = rasterio.transform.rowcol(tr, x, y)
            pr, pc = tm.index(x, y)
            win = rasterio.windows.Window(pc, pr, 1, 1)
            vals = {b: float(tm.read(idx[b], window=win)[0, 0]) for b in BANDS}
            rec = {k: r[k] for k in ("id", "date", "species", "genus", "tree_partner", "tier", "source", "licence", "note")}
            rec.update(lat=lat, lon=lon, accuracy_m=float(r["accuracy_m"]) if r["accuracy_m"] else None,
                       year=int(r["year"]), month=int(r["month"]), x=x, y=y, row=int(row), col=int(col),
                       px_row=int(pr), px_col=int(pc),
                       **{f"tm_{b}": (None if math.isnan(v) else round(v, 4)) for b, v in vals.items()},
                       **{f"forest_{v}": bool(m[row, col]) for v, m in masks.items()})
            rec["substrate"] = SUBSTRATE.get(r["id"])
            rec["grows"] = growth_group(r["genus"], rec["substrate"])
            out.append(rec)
    OUT.write_text(json.dumps({"made_from": SRC.name, "rows": len(out), "records": out}, indent=0))
    tiers = Counter(r["tier"] for r in out)
    print(f"✓ {OUT.relative_to(LAB)}: {len(out)} finds {dict(tiers)}")
    for t in ("exact", "candidate", "any_mushroom"):
        sub = [r for r in out if r["tier"] == t]
        tc = np.array([r["tm_tree_cover"] if r["tm_tree_cover"] is not None else np.nan for r in sub])
        print(f"  {t:13s} n={len(sub):3d}  2026={sum(r['year'] == 2026 for r in sub):3d}  "
              f"tree cover>0: {np.nansum(tc > 0):3.0f}  median cover {np.nanmedian(tc):.2f}  "
              + "  ".join(f"in {v} forest {sum(r[f'forest_{v}'] for r in sub)}" for v in VERSIONS))
    print("  2026 by how they grow:", dict(Counter((r["tier"], r["grows"]) for r in out if r["year"] == 2026)))


if __name__ == "__main__":
    main()
