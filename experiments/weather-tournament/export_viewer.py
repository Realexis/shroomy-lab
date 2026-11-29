"""Weather tournament: week-by-week season maps for the LOCAL viewer (experiments/sim-2026/viewer/season.html).

Every week 1 Sep 2025 - 28 Nov 2026 (real weather), the mean daily score of three maps, on the viewer's squares:
  final   = 100 x WHERE x (0.5 + 0.5 x WHEN)       (the weather tournament's result)
  where   = 100 x WHERE                            (🥈 mixed forest)
  weather = 100 x WHEN                             (season x altitude + first 15 mm autumn rain growing window)
  tuned   = the lab's tuned score (for comparison)
Also per week: share of the forest where the season's first 15 mm rain has come, and the island's rain that week.
Finds of each week (GPS, all mushrooms) go to season_finds.json: LOCAL ONLY (exact spots), git-ignored folder.
Run: site/pipeline/.venv/bin/python experiments/weather-tournament/export_viewer.py
"""
import importlib.util, json, sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent; LAB = HERE.parents[1]
V = LAB / "experiments/sim-2026/viewer/data"
START = date(2025, 9, 1)


def main():
    sys.path.insert(0, str(LAB / "experiments/tournament"))
    spec = importlib.util.spec_from_file_location("harness", LAB / "experiments/tournament/harness.py")
    H = importlib.util.module_from_spec(spec); sys.modules["harness"] = H; spec.loader.exec_module(H)
    H.SCORE_START = START                                       # score from 1 Sep 2025 (the cube has weather from 1 Aug)
    H.setup()
    W2 = dict(temperature=0.25, tree_cover=0.10, mixed=0.40)
    when = H.layer("whenvar:season+first15", H.full({}))
    where = H.daily({"weights": W2}) / 100.0
    tuned = H.daily({})
    final = 100 * where * (0.5 + 0.5 * when)
    days = H.CUBE.days
    weeks = [(START + timedelta(days=7 * i)) for i in range(((days[-1] - START).days) // 7 + 1)]
    wk = np.array([(d - START).days // 7 for d in days])
    sq = np.load(LAB / "experiments/sim-2026/results/squares.npz")
    grid = np.full((560, 901), -1); grid[H.CUBE.z["rows"], H.CUBE.z["cols"]] = np.arange(H.CUBE.n)
    j = grid[sq["rows"], sq["cols"]]; ok = j >= 0
    out = {}
    for name, arr in (("final", final), ("where", 100 * where), ("weather", 100 * when * H.CUBE.ok), ("tuned", tuned)):
        a = np.zeros((len(weeks), len(j)), "uint8")
        for i in range(len(weeks)):
            m = arr[:, wk == i].mean(axis=1)
            a[i, ok] = np.clip(np.rint(m[j[ok]]), 0, 100).astype("uint8")
        a.tofile(V / f"season_{name}.bin"); out[name] = a
    f = H.CUBE.z["forest_2018"]
    age = H.first_soak_age(15)
    P = H.CUBE.P()[:, H.CUBE.d0:]
    info = [dict(start=w.isoformat(), started=float((age[f][:, wk == i].max(axis=1) >= 0).mean()),
                 rain_mm=float(np.median(P[f][:, wk == i].sum(axis=1)))) for i, w in enumerate(weeks)]
    np.asarray(f[j.clip(0)] & ok, "uint8").tofile(V / "season_forest.bin")
    (V / "season_meta.json").write_text(json.dumps({"weeks": info, "maps": list(out)}))
    # finds of each week (LOCAL ONLY)
    recs = [r for r in H.all_finds() if r["tier"] in ("exact", "candidate") and START <= date.fromisoformat(r["date"]) <= days[-1]]
    feats = [{"type": "Feature", "geometry": {"type": "Point", "coordinates": [round(r["lon"], 5), round(r["lat"], 5)]},
              "properties": dict(week=(date.fromisoformat(r["date"]) - START).days // 7, date=r["date"], tier=r["tier"], grows=r["grows"],
                                 name=r["species"] or r["genus"] or "(no name)")} for r in recs]
    (V / "season_finds.json").write_text(json.dumps({"type": "FeatureCollection", "features": feats}))
    print(f"viewer: {len(weeks)} weeks x {ok.sum():,} squares, 4 maps, {len(feats)} finds (local only)")


if __name__ == "__main__":
    main()
