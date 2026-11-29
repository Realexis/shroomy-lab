"""Weather tournament Round 5 (combining): which WHEN shape and how strong a multiplier keep the forest's WHERE skill
while adding the weather's WHEN skill? Picked on 2025-and-earlier finds only (both tests), then 2026 + village shown.
  map = 100 x WHERE x (floor + (1 - floor) x WHEN_variant)
Run: site/pipeline/.venv/bin/python experiments/weather-tournament/combine_r5.py     Out: results/combine_r5.json
"""
import json, sys
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent; LAB = HERE.parents[1]
sys.path.insert(0, str(HERE))
from combine import load                                                       # noqa: E402

VARS = ["temp+season+first15", "temp+first15", "season+first15", "first15"]
FLOORS = [0.0, 0.3, 0.5, 0.7]


def main():
    H = load("harness", LAB / "experiments/tournament/harness.py"); H.setup()
    W = load("when", HERE / "when.py"); W.setup()
    from versions import T
    W2 = dict(temperature=0.25, tree_cover=0.10, mixed=0.40)
    _, ref_a = H.evaluate({}); from versions import TUNED; _, ref_b, _ = W.evaluate(TUNED)
    rows = []
    for v, fl in product(VARS, FLOORS):
        ra, _ = H.evaluate({"weights": W2, "mult": {f"whenvar:{v}": fl}}, ref_a)
        rb, _, _ = W.evaluate(T({"add": [(["where"], 1)], "mult": [(["when_var", v.split("+")], fl)]}), ref_b)
        a, b = ra["exact + candidate|month"], rb["effort"]
        row = dict(when=v, floor=fl, where_train=a["train"], when_train=b["train"], pick=(a["train"] + b["train"]) / 2,
                   where_all=a["win"][0], where_exact=ra["exact|month"]["win"][0], where_2026=a["test2026"][0],
                   when_all=b["all"][0], when_in_season=rb["in_season"]["all"][0], when_2026=b["test2026"][0],
                   empty=rb["side"]["empty"], summer=rb["side"]["summer"])
        rows.append(row)
        print(f"  {v:22s} floor {fl:.1f}  pick(train) {row['pick']*100:4.1f}  WHERE {row['where_all']*100:3.0f}% (2026 {row['where_2026']*100:3.0f})"
              f"  WHEN {row['when_all']*100:3.0f}% in-season {row['when_in_season']*100:3.0f} (2026 {row['when_2026']*100:3.0f})"
              f"  empty {row['empty']*100:3.0f} summer {row['summer']*100:3.0f}", flush=True)
    best = max(rows, key=lambda r: r["pick"])
    print("picked on 2025-and-earlier:", best["when"], "floor", best["floor"])
    (HERE / "results/combine_r5.json").write_text(json.dumps(dict(rows=rows, best=best), indent=1))


if __name__ == "__main__":
    main()
