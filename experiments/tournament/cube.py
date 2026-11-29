"""Tournament of Maps: build the shared "cube" once (weather per point per day + fixed layers per forest square).

Every version in the tournament is scored from this one file, so a version takes seconds, not minutes.
Same squares, weather and maths as experiments/typical-forest/run.py (which reproduces live 51% / tuned 59%):
  squares  = every square that is forest in the lab 2018 forest OR the 2025 tree map at 15% (the same list and
             order as run.py, so its 4,000 cached random circles can be reused as they are)
  weather  = the 128 weather points, 1 Aug 2025 - 28 Nov 2026 (sim.weather, saved files, no new calls).
             Kept at the POINTS (small); harness.py spreads it to the squares with the map's own interpolation.
  fixed    = altitude, altitude band, shade (+ its 3 parts), burn date, the 2025 tree map at 250 m
             (tree cover, pine / oak / other share, confidence).
Out: results/cube.npz (git-ignored; no find data in it, but kept local like the other results).
Run: site/pipeline/.venv/bin/python experiments/tournament/cube.py      (about a minute)
    --arena (forest outline test, experiments/forest-outline): squares = the shared ground (old 2018 forest OR our
    tree map at 10%), tree layers from outline.TREEMAP, a mask per outline (ol_<name>) and the distance to a road /
    path for every square. Out: experiments/forest-outline/results/cube_arena.npz
"""
import sys, time
from datetime import date
from pathlib import Path

import numpy as np
import rasterio

LAB = Path(__file__).resolve().parents[2]
HERE = LAB / "experiments/tournament"
OUT = HERE / "results"; OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(LAB / "experiments/sim-2026"))
from sim import FOREST_LAB, FOREST_NEW, S, config, forest_mask, load_hab, weather   # noqa: E402
from shroomy.score import factors as F                                             # noqa: E402
from shroomy.score.downscale import Interpolator                                   # noqa: E402

START, END = date(2025, 8, 1), date(2026, 11, 28)      # weather span (score days start 1 Dec 2025)
X0, Y0, RES = 426500.0, 3957500.0, 250.0
TREEMIX = LAB / "experiments/tree-mix/results/treemix_250m.tif"


ARENA = "--arena" in sys.argv


def main():
    t0 = time.time()
    h18, hnew = load_hab(FOREST_LAB), load_hab(FOREST_NEW)
    f18, fnew = forest_mask(h18), forest_mask(hnew)
    union = f18 | fnew
    extra, out = {}, OUT / "cube.npz"
    treemix = TREEMIX
    if ARENA:
        sys.path.insert(0, str(LAB / "experiments/forest-outline"))
        import outline as OL
        union = union | OL.mask("arena")
        treemix, out = OL.TREEMAP, OL.RES / f"cube_arena{OL.TAG}.npz"
    rows, cols = np.nonzero(union)
    if ARENA:
        extra = {f"ol_{k}": OL.mask(k)[rows, cols] for k in ["old", "arena"] + OL.CANDIDATES + OL.EXTRA}
        import access as AC                                     # experiments/sim-2026/access.py: OSM lines, no download
        road, path = AC.lines()
        xy = np.c_[X0 + (cols + 0.5) * RES, Y0 - (rows + 0.5) * RES]
        extra["d_access"] = np.minimum(AC.distances(xy, road), AC.distances(xy, path)).astype("float32")
    w = weather(START, END)
    interp = Interpolator(np.c_[w["x"], w["y"]], np.c_[X0 + (cols + 0.5) * RES, Y0 - (rows + 0.5) * RES])

    lapse = S["temperature"]["lapse_rate_c_per_km"]
    tmean0 = F.to_sea_level(w["tmean"], w["elev_om"][:, None], lapse)
    tmin0 = F.to_sea_level(w["tmin"], w["elev_om"][:, None], lapse)

    # soil percentile at the points, every day, exactly as day_factors does it
    from scipy.spatial import cKDTree
    clim = dict(np.load(config.PROCESSED / "weather" / "soil_climatology.npz"))
    _, nn = cKDTree(np.c_[clim["x"], clim["y"]]).query(np.c_[w["x"], w["y"]])
    soil_pct = np.zeros_like(w["soil"])
    for t in range(w["soil"].shape[1]):
        p = F.percentile_in(w["soil"][:, t], clim["sorted_values"][nn])
        soil_pct[:, t] = np.nan_to_num(p, nan=np.nanmedian(p))

    burn = np.where((h18["burn_share"][rows, cols] > 0.5) & (h18["burn_date"][rows, cols] > 0),
                    h18["burn_date"][rows, cols], 0).astype("int64")
    with rasterio.open(treemix) as s:
        tm = {d: s.read(i + 1)[rows, cols] for i, d in enumerate(s.descriptions)}

    np.savez_compressed(
        out, **extra,
        rows=rows, cols=cols, forest_2018=f18[rows, cols], forest_new=fnew[rows, cols],
        dates=w["dates"], verts=interp.verts, wts=interp.w,
        precip_pt=w["precip"].astype("float32"), tmean0_pt=tmean0.astype("float32"),
        tmin0_pt=tmin0.astype("float32"), soil_pct_pt=soil_pct.astype("float32"),
        elev=np.nan_to_num(h18["elevation_m"][rows, cols]).astype("float32"),
        band=h18["altitude_band"][rows, cols].astype("int8"),
        shade=np.nan_to_num(h18["shade_score"][rows, cols]).astype("float32"),
        facing=np.nan_to_num(h18["facing_score"][rows, cols]).astype("float32"),
        valley=np.nan_to_num(h18["valley_score"][rows, cols]).astype("float32"),
        low_sun=np.nan_to_num(h18["low_sun_score"][rows, cols]).astype("float32"),
        tpi=np.nan_to_num(h18["tpi_m"][rows, cols]).astype("float32"),
        slope=np.nan_to_num(h18["slope_deg"][rows, cols]).astype("float32"),
        likely_tree=h18["likely_tree"][rows, cols].astype("int8"),
        burn_ord=burn,
        **{f"tm_{k}": np.nan_to_num(v).astype("float32") for k, v in tm.items()
           if k in ("tree_cover", "pine", "oak", "other", "confidence", "pine_black", "pine_calabrian", "oak_golden")})
    print(f"cube: {len(rows):,} squares ({f18[rows, cols].sum():,} in the 2018 forest), "
          f"{len(w['dates'])} days {w['dates'][0]} .. {w['dates'][-1]} ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
