"""Tree-mix test, step 0: read the big 10 m tree map ONCE and boil it down to 250 m and 50 m squares.

In:  data/tree_mix/**/shroomy_tree_mix_10m_2025.tif  (1.37 GB, 8 bands, same grid as the lab: 25 x 25 px per square)
     the 2018 forest type at 10 m (read only, from the live project's cached download) -> for the count check
Out: experiments/tree-mix/results/treemix_250m.tif  and  treemix_50m.tif  (stay on this Mac)
  tree_cover     mean canopy share of the whole square (sea and empty = 0)
  pine, oak, other, pine_black, pine_calabrian, oak_golden
                 share of the WHOLE SQUARE under that tree's canopy (mean of tree_cover x share)
  confidence     tree-weighted mean confidence
  conf70         share of the tree canopy with confidence >= 0.7 (right 90%+ of the time)
  old_forest     (250 m only) share of 10 m pixels that are forest in Copernicus 2018 (the old rule's number)
  tc_old_forest  (250 m only) mean new tree cover INSIDE those 2018 forest pixels
Reads in strips of 10 squares (250 px rows), about 200 MB of memory at a time.
Run: site/pipeline/.venv/bin/python experiments/tree-mix/summarise.py
"""
import json, sys, time
from pathlib import Path

import numpy as np
import rasterio
from rasterio.windows import Window

LAB = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(LAB / "site/pipeline"))
SRC = next((LAB / "data/tree_mix").rglob("shroomy_tree_mix_10m_2025.tif"))
FTY = Path.home() / "Desktop/WORK/Claude_Code/shroomy-lite/data/raw/forest_type/forest_type.vrt"   # read only
OUT = LAB / "experiments/tree-mix/results"; OUT.mkdir(parents=True, exist_ok=True)
STRIP = 250                                  # 10 squares of 250 m
SHARES = ["pine", "oak", "other", "pine_black", "pine_calabrian", "oak_golden"]


def blocks(a, k):
    h, w = a.shape
    return a.reshape(h // k, k, w // k, k).sum(axis=(1, 3))


def main():
    t0 = time.time()
    with rasterio.open(SRC) as s, rasterio.open(FTY) as f:
        assert s.transform.c == 426500 and s.transform.f == 3957500 and s.res == (10, 10), "grid mismatch"
        assert f.transform == s.transform and f.shape == s.shape, "2018 forest grid differs"
        band = {d: i + 1 for i, d in enumerate(s.descriptions)}
        H, W = s.height, s.width
        names250 = ["tree_cover", *SHARES, "confidence", "conf70", "old_forest", "tc_old_forest"]
        names50 = ["tree_cover", *SHARES, "confidence", "conf70"]
        o250 = {n: np.zeros((H // 25, W // 25), "float32") for n in names250}
        o50 = {n: np.zeros((H // 5, W // 5), "float32") for n in names50}
        stats = dict(pixels=0, land=0, tree_px=0, tree_area=0.0, conf70_area=0.0, conf0_tree_px=0)
        for r0 in range(0, H, STRIP):
            h = min(STRIP, H - r0); h -= h % 25
            win = Window(0, r0, W, h)
            tc = s.read(band["tree_cover"], window=win)
            land = np.isfinite(tc)
            tc0 = np.where(land, tc, 0).astype("float32")
            conf = np.nan_to_num(s.read(band["confidence"], window=win))
            parts = {n: tc0 * np.nan_to_num(s.read(band[n], window=win)) for n in SHARES}
            hi = (conf >= 0.7) * tc0
            fty = f.read(1, window=win)
            oldf = ((fty == 1) | (fty == 2)).astype("float32")
            for k, o in ((25, o250), (5, o50)):
                n = k * k
                rr = slice(r0 // k, (r0 + h) // k)
                area = blocks(tc0, k)
                o["tree_cover"][rr] = area / n
                for name in SHARES: o[name][rr] = blocks(parts[name], k) / n
                with np.errstate(invalid="ignore", divide="ignore"):
                    o["confidence"][rr] = np.where(area > 0, blocks(conf * tc0, k) / area, 0)
                    o["conf70"][rr] = np.where(area > 0, blocks(hi, k) / area, 0)
                if k == 25:
                    of = blocks(oldf, 25)
                    o["old_forest"][rr] = of / n
                    with np.errstate(invalid="ignore", divide="ignore"):
                        o["tc_old_forest"][rr] = np.where(of > 0, blocks(tc0 * oldf, 25) / of, np.nan)
            stats["pixels"] += tc.size; stats["land"] += int(land.sum()); stats["tree_px"] += int((tc0 > 0).sum())
            stats["tree_area"] += float(tc0.sum()); stats["conf70_area"] += float(hi.sum())
            stats["conf0_tree_px"] += int(((tc0 > 0) & (conf == 0)).sum())
            print(f"  rows {r0:>6}-{r0 + h:<6} {time.time() - t0:5.0f} s", flush=True)

    for res, o, names in ((250, o250, names250), (50, o50, names50)):
        H_, W_ = next(iter(o.values())).shape
        prof = dict(driver="GTiff", width=W_, height=H_, count=len(names), dtype="float32", crs="EPSG:32636",
                    transform=rasterio.transform.from_origin(426500, 3957500, res, res), nodata=np.nan,
                    compress="deflate", predictor=3, tiled=True)
        with rasterio.open(OUT / f"treemix_{res}m.tif", "w", **prof) as d:
            for i, n in enumerate(names, 1):
                d.write(o[n], i); d.set_band_description(i, n)
    # a short summary of the whole map
    t = o250["tree_cover"]
    summ = dict(
        land_km2=round(stats["land"] / 1e4), tree_canopy_km2=round(stats["tree_area"] / 1e4),
        tree_pixels_share_of_land=round(stats["tree_px"] / stats["land"], 3),
        canopy_share_conf70=round(stats["conf70_area"] / stats["tree_area"], 3),
        tree_pixels_conf0=stats["conf0_tree_px"],
        canopy_km2_by_group={n: round(float(o250[n].sum()) * 0.0625, 1) for n in SHARES},
        squares_tree_cover={f">={p}%": int((t >= p / 100).sum()) for p in (10, 15, 20, 25, 30, 40, 50)},
        seconds=round(time.time() - t0))
    (OUT / "treemix_summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
