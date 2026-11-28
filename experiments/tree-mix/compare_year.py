"""Tree-mix test, step 4b: old vs new forest layer in the typical-year test, find by find (paired).

Reads experiments/typical-year/results/test_{forest2018,treemix15,treemix25}.json (same 45 events, same order).
Old forest per score: live score -> live 2018 forest; lab score -> 2018 + 15% pine squares.
New forest: the same tree-mix layer for both scores.
Out: experiments/tree-mix/results/year_compare.json and a printed table.
"""
import json
from pathlib import Path

import numpy as np

LAB = Path(__file__).resolve().parents[2]
RES = LAB / "experiments/typical-year/results"
RNG = np.random.default_rng(2026)


def boot(x):
    x = np.asarray(x, float)
    if not len(x): return None
    m = x[RNG.integers(0, len(x), (2000, len(x)))].mean(axis=1)
    lo, hi = np.percentile(m, [2.5, 97.5])
    return dict(v=round(x.mean() * 100, 1), lo=round(lo * 100, 1), hi=round(hi * 100, 1), clear=bool(lo > 0 or hi < 0), n=len(x))


def main():
    T = {t: json.load(open(RES / f"test_{t}.json")) for t in ("forest2018", "treemix15", "treemix25")}
    ev = T["forest2018"]["events_detail"]
    for t in T.values(): assert [e["date"] for e in t["events_detail"]] == [e["date"] for e in ev]
    main_ = np.array([e["grp"] == "main" for e in ev])
    out = {"events_main": int(main_.sum()), "rows": {}}
    for key in ("live/real", "lab/real", "live/3yr", "lab/3yr"):
        old = T["forest2018"]["per_event"][key]
        oin = np.array(old["in_forest"]) & main_
        for new in ("treemix15", "treemix25"):
            nw = T[new]["per_event"][key]
            nin = np.array(nw["in_forest"]) & main_
            row = dict(inside_old=int(oin.sum()), inside_new=int(nin.sum()), inside_both=int((oin & nin).sum()))
            both = oin & nin
            for name, m_old, m_new in (("all main", main_, main_), ("inside own forest", oin, nin), ("inside both", both, both)):
                for t in "ABC":
                    o, n = np.array(old[t]), np.array(nw[t])
                    row[f"{name} {t}"] = dict(old=boot(o[m_old]), new=boot(n[m_new]),
                                              diff=boot(n[m_old] - o[m_old]) if m_old is m_new else None)
            out["rows"][f"{key} {new}"] = row
    (LAB / "experiments/tree-mix/results/year_compare.json").write_text(json.dumps(out, indent=1))
    f = lambda x: f"{x['v']:5.1f}" if x else "   - "
    d = lambda x: (f"{x['v']:+5.1f}{'*' if x['clear'] else ' '}" if x else "      ")
    for k, r in out["rows"].items():
        print(f"\n== {k}: inside old {r['inside_old']}, new {r['inside_new']}, both {r['inside_both']}")
        for name in ("all main", "inside own forest", "inside both"):
            print(f"  {name:18s}" + "  ".join(f"{t}: {f(r[f'{name} {t}']['old'])} -> {f(r[f'{name} {t}']['new'])} {d(r[f'{name} {t}']['diff'])}" for t in "ABC"))


if __name__ == "__main__":
    main()
