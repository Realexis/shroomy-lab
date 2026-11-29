"""Weather tournament, Step 2: FOREST x WEATHER on everything. Lab only.

  FINAL map = 100 x WHERE x (0.5 + 0.5 x WHEN)            (picked in Round 5, combine_r5.py)
    WHERE = the lab's 🥈 mixed forest (site/pipeline/shroomy/score/where.py)
    WHEN  = (season x altitude + first 15 mm autumn rain growing window) / 2
  First try (also shown): 100 x WHERE x WHEN3, WHEN3 = (temperature + season x altitude + first 15 mm rain) / 3
Compared with: forest only (WHERE alone), tuned, live.
Checks:
  A. WHERE test (Tournament of Maps harness): typical year inside the forest, 104 / 65 GPS spots, months + 2-week
     windows, same height / area / access, 2026 held out, and the 185 village-level finds (never seen).
  B. WHEN test (when.py): real dates, two-week windows, effort-weighted, 2026 held out, empty windows.
Out: results/combine.json (local), printed tables.
Run: site/pipeline/.venv/bin/python experiments/weather-tournament/combine.py
"""
import importlib.util, json, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[1]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m; spec.loader.exec_module(m); return m


def part_a():
    sys.path.insert(0, str(LAB / "experiments/tournament"))
    H = load("harness", LAB / "experiments/tournament/harness.py")
    H.setup()
    W2 = dict(temperature=0.25, tree_cover=0.10, mixed=0.40)
    V = {"live": H.LIVE, "tuned": {}, "forest only (🥈)": {"weights": W2},
         "forest x weather (first try)": {"weights": W2, "mult": {"when3": 0.0}},
         "FINAL forest x weather": {"weights": W2, "mult": {"whenvar:season+first15": 0.5}}}
    ref_r, ref_w = H.evaluate({})
    out = {}
    for k, spec in V.items():
        r, _ = H.evaluate(spec, ref_w)
        out[k] = r
        c, e, cw = r["exact + candidate|month"], r["exact|month"], r["exact + candidate|window"]
        print(f"  A {k:18s} exact {e['win'][0]*100:3.0f}%  e+c {c['win'][0]*100:3.0f}% ({c['win'][1]*100:.0f}-{c['win'][2]*100:.0f})  2-week {cw['win'][0]*100:3.0f}%"
              f"  top10 {c['top10'][0]*100:3.0f}%  height {c['same_height'][0]*100:3.0f}  area {c['same_area'][0]*100:3.0f}  access {c['same_access'][0]*100:3.0f}"
              f"  2026 {c['test2026'][0]*100:3.0f}%  vs tuned {c['vs_ref'][0]*100:+.0f} ({c['vs_ref'][1]*100:+.0f}..{c['vs_ref'][2]*100:+.0f})"
              f"  months {' '.join(f'{m}:{x['win']*100:.0f}' for m, x in c['groups'].items())}", flush=True)
    tf = load("tf", LAB / "experiments/typical-forest/run.py")
    maps = {k: H.maps(spec)["month"] for k, spec in V.items()}
    tf.VERSIONS = [(k, "2018") for k in maps]
    g = np.zeros((560, 901), bool); g[H.CUBE.z["rows"], H.CUBE.z["cols"]] = H.CUBE.z["forest_2018"]
    near = tf.near_test(maps, H.CUBE.z["rows"], H.CUBE.z["cols"], {"2018": g}, H.CUBE.z["band"].astype(int))
    near.pop("_finds")                                       # private places: never saved
    for k in maps: out[k]["village"] = {gname: near[gname][f"{k} / forest 2018"] for gname in near}
    return out, maps


def part_b():
    sys.path.insert(0, str(HERE))
    W = load("when", HERE / "when.py")
    from versions import T, TUNED, LIVE
    W.setup()
    V = {"live": LIVE, "tuned": TUNED, "forest only (🥈)": T({"add": [(["where"], 1)]}),
         "weather only (WHEN winner)": T({"add": [(["simple3"], 1)]}),
         "forest x weather (first try)": T({"add": [(["where"], 1)], "mult": [(["simple3"], 0.0)]}),
         "FINAL forest x weather": T({"add": [(["where"], 1)], "mult": [(["when_var", ("season", "first15")], 0.5)]})}
    ref, ref_w, _ = W.evaluate(TUNED)
    out = {}
    for k, spec in V.items():
        r, _, _ = W.evaluate(spec, ref_w); out[k] = r
        e = r["effort"]; s = r["side"]
        print(f"  B {k:26s} effort {e['all'][0]*100:3.0f}% ({e['all'][1]*100:.0f}-{e['all'][2]*100:.0f})  in-season {r['in_season']['all'][0]*100:3.0f}%"
              f"  2026 {e['test2026'][0]*100:3.0f}%  vs tuned {e['vs_ref'][0]*100:+.0f} ({e['vs_ref'][1]*100:+.0f}..{e['vs_ref'][2]*100:+.0f})"
              f"  years {{{', '.join(f'{y}: {v*100:.0f}' for y, v in e['years'].items() if v is not None)}}}"
              f"  side busy {s['busy']*100:.0f} empty {s['empty']*100:.0f} summer {s['summer']*100:.0f}", flush=True)
    return out


if __name__ == "__main__":
    a, _ = part_a()
    b = part_b()
    (HERE / "results/combine.json").write_text(json.dumps({"A_where_test": a, "B_when_test": b}, indent=1, default=float))
