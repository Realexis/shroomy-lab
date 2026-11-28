"""Tree-mix test, step 5: the close-up 50 m tree picture for the LAB map (never the 1.37 GB file).

Each 50 m patch (from results/treemix_50m.tif) gets one colour:
  pine = green, oak = orange, other trees = blue-grey, blended by their shares inside the patch,
  paler when the patch has few trees or the map is less sure (confidence under 0.7),
  no trees (land) = a pale wash, so the score colours underneath don't mix in. Sea = clear.
Made like the 50 m heat map (site/scripts/lab-heat50.py): image tiles, zoom 11-13, sharp patch edges.
Out: site/web/public/data/lab_trees50.pmtiles
Run: site/pipeline/.venv/bin/python experiments/tree-mix/export_web.py      (needs GDAL + pmtiles, Homebrew)
"""
import subprocess, tempfile
from pathlib import Path

import numpy as np
import rasterio
from rasterio.enums import ColorInterp

LAB = Path(__file__).resolve().parents[2]
SRC = LAB / "experiments/tree-mix/results/treemix_50m.tif"
OUT = LAB / "site/web/public/data/lab_trees50.pmtiles"
Z13 = "19.109257071294063"                        # metres per pixel at zoom 13
# Keep these in step with the legend in site/web/src/lab/trees.ts
PINE, OAK, OTHER, PALE = (0x1f, 0x7a, 0x3a), (0xe0, 0x8a, 0x1c), (0x6b, 0x7f, 0xa8), (0xf3, 0xef, 0xe6)


def run(*cmd):
    subprocess.run([str(c) for c in cmd], check=True)


def main():
    with rasterio.open(SRC) as s:
        b = {n: s.read(i + 1) for i, n in enumerate(s.descriptions)}
        prof = s.profile
    tc = np.nan_to_num(b["tree_cover"])
    with np.errstate(invalid="ignore", divide="ignore"):
        sh = [np.where(tc > 0, np.nan_to_num(b[n]) / tc, 0) for n in ("pine", "oak", "other")]
    tot = sh[0] + sh[1] + sh[2]
    tot[tot == 0] = 1
    sh = [x / tot for x in sh]
    rgb = sum(np.array(c, float)[:, None, None] * x for c, x in zip((PINE, OAK, OTHER), sh))
    # strength: more trees = stronger colour; less sure = paler
    sure = np.where(b["conf70"] >= 0.5, 1.0, 0.6)
    k = np.clip(tc / 0.5, 0, 1) * sure
    k = np.where(tc >= 0.05, 0.35 + 0.65 * k, 0)                     # under 5% trees = "no trees"
    pale = np.array(PALE, float)[:, None, None]
    rgb = pale + (rgb - pale) * k
    # land = the lab's own land squares (treemix_50m keeps 0 for the sea, so it can't tell sea from bare land)
    with rasterio.open(LAB / "experiments/05-pine15-score/backup/habitat_250m_live.tif") as s:
        lf = s.read(list(s.descriptions).index("land_fraction") + 1)
    land = np.repeat(np.repeat(lf > 0.5, 5, 0), 5, 1)[:tc.shape[0], :tc.shape[1]]
    alpha = np.where(land, np.where(tc >= 0.05, 0.92, 0.55), 0)
    rgba = np.zeros((4, *tc.shape), np.uint8)
    rgba[:3] = np.where(land, rgb, 0).round().clip(0, 255)
    rgba[3] = (alpha * 255).round()
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        with rasterio.open(t / "rgba.tif", "w", driver="GTiff", width=tc.shape[1], height=tc.shape[0], count=4,
                           dtype="uint8", crs=prof["crs"], transform=prof["transform"], compress="deflate",
                           photometric="RGB", alpha="UNASSOCIATED") as d:
            d.write(rgba)
            d.colorinterp = [ColorInterp.red, ColorInterp.green, ColorInterp.blue, ColorInterp.alpha]
        run("gdalwarp", "-q", "-t_srs", "EPSG:3857", "-r", "near", "-tr", Z13, Z13, "-tap", t / "rgba.tif", t / "merc.tif")
        run("gdal_translate", "-q", "-of", "MBTILES", "-co", "TILE_FORMAT=WEBP", "-co", "QUALITY=90", "-co", "ZOOM_LEVEL_STRATEGY=LOWER",
            "-co", "RESAMPLING=NEAREST", t / "merc.tif", t / "trees.mbtiles")
        run("gdaladdo", "-q", "-r", "nearest", t / "trees.mbtiles", "2", "4")
        OUT.unlink(missing_ok=True)
        subprocess.run(["pmtiles", "convert", t / "trees.mbtiles", OUT], check=True, capture_output=True)
    print(f"✓ {OUT.relative_to(LAB)} ({OUT.stat().st_size / 1e6:.1f} MB); tree patches: {int((tc >= 0.05).sum()):,}")


if __name__ == "__main__":
    main()
