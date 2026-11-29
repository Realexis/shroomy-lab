"""Tournament of Maps: THE FINAL. 5 finalists on every check, plus one check no version has ever seen:
the village-level finds (museum specimens, DNA records, papers; place known to 1-5 km; experiments/typical-forest
near_test, the same rules: a circle as wide as the place uncertainty, MEAN month score of its forest squares, vs
1,500 random forest circles of the same size, same month; saprotrophs out).
Also writes the top 3 into the local-only viewer (experiments/sim-2026/viewer/data, git-ignored).
Run: site/pipeline/.venv/bin/python experiments/tournament/final.py
"""
import importlib.util, json, sys

import numpy as np

import harness as H
import run as RUN
from versions import ROUNDS

FINALISTS = ["live", "tuned", "r3-win-fair-weights", "r4-not-calabrian", "r4-notemp-fair"]
NICE = {"live": "Live map", "tuned": "Tuned (lab)", "r3-win-fair-weights": "Mixed forest (R3 leader)",
        "r4-not-calabrian": "Not Calabrian pine (R4 leader)", "r4-notemp-fair": "Forest only, no weather"}
TOP3 = ["r4-not-calabrian", "r3-win-fair-weights", "r4-notemp-fair"]


def spec_of(vid):
    for rnd in ROUNDS.values():
        for v in rnd:
            if v[0] == vid: return v
    raise KeyError(vid)


def main():
    C, T = H.setup()
    vs = [spec_of(v) for v in FINALISTS]
    vs = [(vid, NICE[vid], q, spec, tuned_on) for vid, _, q, spec, tuned_on in vs]
    ROUNDS[9] = vs
    out = RUN.run_round(9)                        # round 9 = the final in versions.csv

    # village-level finds: typical-forest's own near_test on these finalists' month maps
    spec_ = importlib.util.spec_from_file_location("tf", H.LAB / "experiments/typical-forest/run.py")
    tf = importlib.util.module_from_spec(spec_); spec_.loader.exec_module(tf)
    maps = {vid: H.maps(spec)["month"] for vid, _, _, spec, _ in vs}
    tf.VERSIONS = [(vid, "2018") for vid in maps]
    fm = {"2018": C.z["forest_2018"].copy()}
    g = np.zeros((560, 901), bool); g[C.z["rows"], C.z["cols"]] = C.z["forest_2018"]
    near = tf.near_test(maps, C.z["rows"], C.z["cols"], {"2018": g}, C.z["band"].astype(int))
    near.pop("_finds")                            # private places: never saved
    for vid in maps:
        out[vid]["village"] = {k: near[k][f"{vid} / forest 2018"] for k in near}
    (H.RES / "final.json").write_text(json.dumps(out, indent=1, default=float))
    viewer(maps)


def viewer(maps):
    """top 3 month maps on the viewer's squares (same order as typ_live.bin / typ_tuned.bin)"""
    V = H.LAB / "experiments/sim-2026/viewer/data"
    sq = np.load(H.LAB / "experiments/sim-2026/results/squares.npz")
    grid = np.full((560, 901), -1); grid[H.CUBE.z["rows"], H.CUBE.z["cols"]] = np.arange(H.CUBE.n)
    j = grid[sq["rows"], sq["cols"]]; ok = j >= 0
    for vid in TOP3:
        a = np.zeros((12, len(j)), "uint8")
        a[:, ok] = np.clip(np.rint(maps[vid][:, j[ok]]), 0, 100).astype("uint8")
        a.tofile(V / f"typ_{vid}.bin")
    meta = json.loads((V / "typ_meta.json").read_text())
    meta["recipes"] = ["live", "tuned"] + TOP3
    meta["names"] = {k: NICE[k] for k in meta["recipes"]}
    (V / "typ_meta.json").write_text(json.dumps(meta))
    print("viewer: wrote", ", ".join(f"typ_{v}.bin" for v in TOP3))


if __name__ == "__main__":
    main()
