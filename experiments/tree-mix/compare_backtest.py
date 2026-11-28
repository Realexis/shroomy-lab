"""Tree-mix test, step 3b: old vs new forest layer in the back-test, find by find (paired).

Reads experiments/02-backtest/results_main_*{rerun,treemix15,treemix25}.json (made by backtest.py with
--habitat=... --tag=...). Same 36 find events in every file, same order, so differences are paired.
Out: experiments/tree-mix/results/backtest_compare.json and a printed table.
"""
import json
from pathlib import Path

import numpy as np

LAB = Path(__file__).resolve().parents[2]
BT = LAB / "experiments/02-backtest"
RUNS = {"old live (2018, 25%)": "results_main_livehab_rerun.json", "old lab (2018 + 15% pine)": "results_main_rerun.json",
        "new 15% tree cover": "results_main_treemix15.json", "new 25% tree cover": "results_main_treemix25.json"}
RNG = np.random.default_rng(2026)
TESTS = ["A. vs random forest, same day", "B. vs random land, same day", "C. vs same spot, other days"]


def boot(x):
    x = np.asarray(x, float)
    if not len(x): return None
    m = x[RNG.integers(0, len(x), (2000, len(x)))].mean(axis=1)
    lo, hi = np.percentile(m, [2.5, 97.5])
    return dict(v=round(x.mean() * 100, 1), lo=round(lo * 100, 1), hi=round(hi * 100, 1), clear=bool(lo > 0 or hi < 0), n=len(x))


def main():
    R = {k: json.load(open(BT / f)) for k, f in RUNS.items()}
    ref = "old live (2018, 25%)"
    dates = [e["date"] for e in R[ref]["events"]]
    for k, r in R.items(): assert [e["date"] for e in r["events"]] == dates, k
    inside = {k: np.array([e["in_habitat"] for e in r["events"]]) for k, r in R.items()}
    out = dict(events=len(dates), inside={k: int(v.sum()) for k, v in inside.items()}, tables={})
    both = inside[ref] & inside["new 15% tree cover"]
    subsets = {"all 36 finds": np.ones(len(dates), bool), "inside its own forest": None,
               "inside BOTH old live and new 15%": both}
    for name, mask in subsets.items():
        t = {}
        for k, r in R.items():
            m = inside[k] if mask is None else mask
            t[k] = {tt: boot(np.asarray(r["per_event"][tt])[m]) for tt in TESTS}
            if k != ref and mask is not None:
                t[f"{k} minus old live"] = {tt: boot(np.asarray(r["per_event"][tt])[m] - np.asarray(R[ref]["per_event"][tt])[m])
                                            for tt in TESTS}
        out["tables"][name] = dict(n=int((inside[ref] if mask is None else mask).sum()) if mask is not None else "own", **t)
    # which finds move in or out of the forest with the new 15% layer
    lost = []
    for i in np.nonzero(inside[ref] != inside["new 15% tree cover"])[0]:
        e = R[ref]["events"][i]
        lost.append(dict(date=e["date"], old=bool(inside[ref][i]), new15=bool(inside["new 15% tree cover"][i])))
    out["changed_inside"] = lost
    (LAB / "experiments/tree-mix/results/backtest_compare.json").write_text(json.dumps(out, indent=1))
    print("inside its forest:", out["inside"])
    for name, t in out["tables"].items():
        print(f"\n== {name}")
        for k, v in t.items():
            if k == "n": continue
            print(f"  {k:42s}" + "".join(f"{(x['v'] if x else 0):+7.1f} ({x['lo']:+6.1f}..{x['hi']:+6.1f}){'*' if x['clear'] and 'minus' in k else ' '}" if x else "      -" for x in v.values()))
    print(lost)


if __name__ == "__main__":
    main()
