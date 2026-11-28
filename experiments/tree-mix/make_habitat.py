"""Tree-mix test, step 1: a NEW 250 m habitat layer from the 2025 tree map, next to the old 2018 one.

Starts from a copy of the live habitat file (terrain, shade, reserves, altitude stay exactly the same)
and swaps only the forest part:
  forest             = mean tree cover of the square >= the threshold (default 15%; --min=0.25 for 25%)
  conifer_fraction   = share of the square under pine canopy       (was: share of 2018 conifer pixels)
  broadleaf_fraction = share under oak + other trees               (was: share of 2018 broadleaf pixels)
  forest_type        = 1 conifer if pine >= oak + other, else 2 broadleaf
  likely_tree        = the biggest of pine / oak / other:
                         pine  -> 2 Troodos black pine if black >= Calabrian share, else 1 Calabrian pine
                                  (5 cedar kept where the old layer had the Tripylos cedar zone)
                         oak   -> 3 golden oak (likely)
                         other -> 4 other broadleaf (not a partner tree in the score)
  habitat_filter     = forest, on land, not in a closed reserve (same as before)
Extra bands for later looks: tm_tree_cover, tm_pine, tm_oak, tm_other, tm_confidence, tm_conf70.
The old files are never touched.
Out: experiments/tree-mix/results/habitat_250m_treemix<min>.tif   (e.g. ..._treemix15.tif)
Run: site/pipeline/.venv/bin/python experiments/tree-mix/make_habitat.py [--min=0.15]
"""
import json, sys
from pathlib import Path

import numpy as np
import rasterio

LAB = Path(__file__).resolve().parents[2]
OLD = LAB / "experiments/05-pine15-score/backup/habitat_250m_live.tif"
TM = LAB / "experiments/tree-mix/results/treemix_250m.tif"
MIN = float(next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--min=")), 0.15))
DST = LAB / f"experiments/tree-mix/results/habitat_250m_treemix{round(MIN * 100)}.tif"


def main():
    with rasterio.open(OLD) as s:
        prof, names = s.profile, list(s.descriptions)
        d = {n: s.read(i + 1) for i, n in enumerate(names)}
    with rasterio.open(TM) as s:
        t = {n: s.read(i + 1) for i, n in enumerate(s.descriptions)}
    land = d["land_fraction"] > 0.5
    tc = t["tree_cover"]
    pine, oak, other = t["pine"], t["oak"], t["other"]
    forest = land & (tc >= MIN)
    conifer = forest & (pine >= oak + other)

    big = np.argmax(np.stack([pine, oak, other]), axis=0)          # 0 pine, 1 oak, 2 other
    tree = np.zeros(tc.shape, "float32")
    tree[forest & (big == 0)] = np.where(t["pine_black"] >= t["pine_calabrian"], 2, 1)[forest & (big == 0)]
    tree[forest & (big == 0) & (d["likely_tree"] == 5)] = 5        # Tripylos cedar zone (closed reserve)
    tree[forest & (big == 1)] = 3
    tree[forest & (big == 2)] = 4

    old = {k: d[k].copy() for k in ("habitat_filter", "likely_tree")}
    d["conifer_fraction"] = np.where(land, pine, 0).astype("float32")
    d["broadleaf_fraction"] = np.where(land, oak + other, 0).astype("float32")
    d["forest_type"] = np.where(conifer, 1, np.where(forest, 2, 0)).astype("float32")
    d["likely_tree"] = tree
    d["habitat_filter"] = (forest & (d["reserve_id"] == 0)).astype("float32")
    extra = {"tm_tree_cover": tc, "tm_pine": pine, "tm_oak": oak, "tm_other": other,
             "tm_confidence": t["confidence"], "tm_conf70": t["conf70"]}
    allnames = names + list(extra)
    prof.update(count=len(allnames))
    with rasterio.open(DST, "w", **prof) as o:
        for i, n in enumerate(allnames, 1):
            o.write((d[n] if n in d else extra[n]).astype("float32"), i)
            o.set_band_description(i, n)

    partner = lambda hf, lt: (hf > 0) & np.isin(lt, [1, 2, 3])
    po, pn = partner(old["habitat_filter"], old["likely_tree"]), partner(d["habitat_filter"], tree)
    TREE = {1: "Calabrian pine", 2: "black pine", 3: "golden oak", 4: "other broadleaf", 5: "cedar zone"}
    summ = dict(min_tree_cover=MIN, forest_squares=int(forest.sum()), open_habitat=int(d["habitat_filter"].sum()),
                partner_squares_new=int(pn.sum()), partner_squares_old_live=int(po.sum()),
                both=int((po & pn).sum()), only_old=int((po & ~pn).sum()), only_new=int((pn & ~po).sum()),
                by_tree_new={TREE[k]: int(((tree == k) & forest).sum()) for k in TREE},
                by_tree_old={TREE[k]: int(((old["likely_tree"] == k) & (d["land_fraction"] > 0.5)).sum()) for k in TREE},
                old_partner_now={TREE.get(k, "not forest"): int((po & (tree == k)).sum()) for k in (0, 1, 2, 3, 4, 5)})
    DST.with_suffix(".json").write_text(json.dumps(summ, indent=1))
    print(f"✓ {DST.relative_to(LAB)}"); print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
