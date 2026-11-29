"""Weather tournament: run one round of WHEN versions (versions.py), print + save the leaderboard.
Run: site/pipeline/.venv/bin/python experiments/weather-tournament/run.py 0
Out: versions.csv (public: settings + totals), results/round<n>.json (local).
Reference = the lab's tuned score (its whole daily score used as a timing signal).
"""
import csv, json, sys

import when as W
from versions import ROUNDS, REF

CSV = W.HERE / "versions.csv"
COLS = ["id", "round", "name", "question", "settings", "tuned_on", "effort_busy", "effort_range", "plain_busy",
        "in_season", "vs_tuned_effort", "held_out_2026", "vs_tuned_2026", "tree_mushrooms", "saprotrophs",
        "years_beat_tuned", "side_busy_windows", "side_empty_windows", "side_summer", "label"]


def p(x): return "" if x is None else f"{100 * x:.0f}"
def pr(v): return "" if v[0] is None else f"{100 * v[1]:.0f}-{100 * v[2]:.0f}"
def pts(v): return "" if not v or v[0] is None else f"{100 * v[0]:+.0f} ({100 * v[1]:+.0f}..{100 * v[2]:+.0f})"


def plain(spec):
    """settings as plain JSON: {"add": [[layer, weight], ...], "mult": [[layer, floor], ...]}"""
    return {part: [[list(k), v] for k, v in d.items()] for part, d in spec.items()}


def label(r, vid):
    if vid == REF[0]: return "reference"
    d = r["effort"]["vs_ref"]; yb = r["_years_beat"]
    if d[1] > 0 and d[0] >= 0.02 and yb[0] >= yb[1] - 1: return "clearly better"
    if d[2] < 0 and d[0] <= -0.02: return "clearly worse"
    if d[0] >= 0.03: return "maybe better (could be luck)"
    if d[0] <= -0.03: return "probably worse"
    return "no real difference"


def run_round(rnd):
    W.setup()
    ref, ref_w, _ = W.evaluate(REF[3])
    rows, out = [], {}
    for vid, name, q, spec, tuned_on in ROUNDS[rnd]:
        r, w, _ = W.evaluate(spec, ref_w)
        e = r["effort"]
        yb = [sum(1 for y in e["years"] if e["years"][y] is not None and ref["effort"]["years"][y] is not None
                  and e["years"][y] > ref["effort"]["years"][y]),
              sum(1 for y in e["years"] if e["years"][y] is not None)]
        r["_years_beat"] = yb
        out[vid] = dict(name=name, question=q, settings=plain(spec), tuned_on=tuned_on, results=r)
        s = r["side"]
        rows.append(dict(id=vid, round=rnd, name=name, question=q, settings=json.dumps(plain(spec), separators=(",", ":")), tuned_on=tuned_on,
                         effort_busy=p(e["all"][0]), effort_range=pr(e["all"]), plain_busy=p(r["plain"]["all"][0]),
                         in_season=p(r["in_season"]["all"][0]), vs_tuned_effort=pts(e.get("vs_ref")),
                         held_out_2026=p(e["test2026"][0]), vs_tuned_2026=pts(e.get("vs_ref_2026")),
                         tree_mushrooms=p(e["tree"]), saprotrophs=p(e["sapro"]), years_beat_tuned=f"{yb[0]}/{yb[1]}",
                         side_busy_windows=p(s["busy"]), side_empty_windows=p(s["empty"]), side_summer=p(s["summer"]),
                         label=label(r, vid)))
        x = rows[-1]
        print(f"  {vid:22s} effort {x['effort_busy']:>3s}% ({x['effort_range']:7s}) plain {x['plain_busy']:>3s}% in-season {x['in_season']:>3s}%"
              f"  vs tuned {x['vs_tuned_effort']:17s} 2026 {x['held_out_2026']:>3s}%  tree {x['tree_mushrooms']:>3s} sapro {x['saprotrophs']:>3s}"
              f"  yrs {x['years_beat_tuned']}  side: busy {x['side_busy_windows']} empty {x['side_empty_windows']} summer {x['side_summer']}  {x['label']}", flush=True)
    (W.RES / f"round{rnd}.json").write_text(json.dumps(out, indent=1, default=float))
    old = [o for o in (csv.DictReader(CSV.open()) if CSV.exists() else []) if int(o["round"]) != rnd]
    allr = sorted(old + rows, key=lambda o: int(o["round"]))
    with CSV.open("w", newline="") as f:
        wr = csv.DictWriter(f, COLS); wr.writeheader(); wr.writerows(allr)
    print(f"round {rnd}: {len(rows)} versions; busy find spots {r['n_busy']} (2026: {r['n_busy_2026']}), all {r['n_all']}")
    return out


if __name__ == "__main__":
    run_round(int(sys.argv[1]))
