"""Tournament of Maps: run one round (every version in versions.ROUNDS[n]) on THE TEST, update versions.csv.

Run: site/pipeline/.venv/bin/python experiments/tournament/run.py 1        (seconds per version)
Out: versions.csv (public: settings + totals only), results/round<n>.json (local), printed leaderboard.
Reference ("ref") = the lab's tuned score; every version is compared with it on the SAME finds.
"""
import csv, json, sys, time

import numpy as np

import harness as H
from versions import ROUNDS

CSV = H.HERE / "versions.csv"
COLS = ["id", "round", "name", "question", "settings", "tuned_on",
        "exact_month", "exact_month_range", "exact_window", "ec_month", "ec_month_range", "ec_window",
        "top10_exact_month", "top10_ec_month", "same_alt_exact_month", "same_alt_ec_month", "same_height_ec_month", "same_area_ec_month", "same_access_ec_month",
        "vs_tuned_exact_month", "vs_tuned_ec_month", "vs_tuned_ec_window", "vs_tuned_same_alt_ec", "vs_tuned_same_height_ec", "vs_tuned_same_area_ec", "vs_tuned_same_access_ec",
        "held_out_2026_exact", "held_out_2026_ec", "vs_tuned_2026_ec", "folds_year_beat_tuned", "folds_area_beat_tuned",
        "best_month", "worst_month", "confidence"]


def pct(x): return "" if x is None else f"{100 * x:.0f}"
def rng(v): return "" if v[0] is None else f"{100 * v[1]:.0f}-{100 * v[2]:.0f}"
def pts(v): return "" if v[0] is None else f"{100 * v[0]:+.0f} ({100 * v[1]:+.0f}..{100 * v[2]:+.0f})"


def confidence(r, vid):
    """plain label, from the paired difference with tuned (exact + candidate, months) and the folds"""
    if vid == "tuned": return "reference"
    d = r["exact + candidate|month"]["vs_ref"]; de = r["exact|month"]["vs_ref"]
    fy, fa = r["exact + candidate|month"]["folds_year"], r["exact + candidate|month"]["folds_area"]
    if d[1] > 0 and d[0] >= 0.02 and de[0] > 0 and fy[0] >= 3 and fa[0] >= 3: return "clearly better"
    if d[2] < 0 and d[0] <= -0.02 and de[0] < 0: return "clearly worse"
    if d[1] > 0: return "a little better (tiny but steady)"
    if d[2] < 0: return "a little worse (tiny but steady)"
    if d[0] >= 0.03 and fy[0] >= 3 and fa[0] >= 3: return "maybe better (could be luck)"
    if d[0] <= -0.03: return "probably worse"
    return "no real difference"


def row(vid, rnd, name, q, spec, tuned_on, r):
    em, ew, cm, cw = (r[k] for k in ("exact|month", "exact|window", "exact + candidate|month", "exact + candidate|window"))
    g = {k: v for k, v in cm["groups"].items()}
    best = max(g, key=lambda k: g[k]["win"]); worst = min(g, key=lambda k: g[k]["win"])
    return dict(id=vid, round=rnd, name=name, question=q, settings=json.dumps(H.short(spec), separators=(",", ":")),
                tuned_on=tuned_on, exact_month=pct(em["win"][0]), exact_month_range=rng(em["win"]), exact_window=pct(ew["win"][0]),
                ec_month=pct(cm["win"][0]), ec_month_range=rng(cm["win"]), ec_window=pct(cw["win"][0]),
                top10_exact_month=pct(em["top10"][0]), top10_ec_month=pct(cm["top10"][0]),
                same_alt_exact_month=pct(em["same_alt"][0]), same_alt_ec_month=pct(cm["same_alt"][0]),
                vs_tuned_exact_month=pts(em["vs_ref"]), vs_tuned_ec_month=pts(cm["vs_ref"]), vs_tuned_ec_window=pts(cw["vs_ref"]),
                vs_tuned_same_alt_ec=pts(cm["vs_ref_same_alt"]),
                same_height_ec_month=pct(cm["same_height"][0]), same_area_ec_month=pct(cm["same_area"][0]),
                vs_tuned_same_height_ec=pts(cm["vs_ref_same_height"]), vs_tuned_same_area_ec=pts(cm["vs_ref_same_area"]),
                same_access_ec_month=pct(cm["same_access"][0]), vs_tuned_same_access_ec=pts(cm["vs_ref_same_access"]),
                held_out_2026_exact=pct(em["test2026"][0]), held_out_2026_ec=pct(cm["test2026"][0]), vs_tuned_2026_ec=pts(cm["vs_ref_2026"]),
                folds_year_beat_tuned=f"{cm['folds_year'][0]}/{cm['folds_year'][1]}",
                folds_area_beat_tuned=f"{cm['folds_area'][0]}/{cm['folds_area'][1]}",
                best_month=f"{best} {pct(g[best]['win'])}%", worst_month=f"{worst} {pct(g[worst]['win'])}%",
                confidence=confidence(r, vid))


def save_csv(new_rows, rnd):
    old = list(csv.DictReader(CSV.open())) if CSV.exists() else []
    keep = [o for o in old if int(o["round"]) != rnd]
    allr = keep + new_rows
    allr.sort(key=lambda o: int(o["round"]))          # stable: keeps the order inside a round
    with CSV.open("w", newline="") as f:
        w = csv.DictWriter(f, COLS); w.writeheader(); w.writerows(allr)


def run_round(rnd, extra=None):
    H.setup()
    t0 = time.time()
    ref_r, ref_w = H.evaluate({})
    _, ref_w = H.evaluate({}, ref_w)          # (the reference vs itself: 0)
    out, rows = {}, []
    versions = ROUNDS[rnd] + (extra or [])
    for vid, name, q, spec, tuned_on in versions:
        r, _ = H.evaluate(spec, ref_w)
        out[vid] = dict(name=name, question=q, settings=H.short(spec), tuned_on=tuned_on, results=r)
        rows.append(row(vid, rnd, name, q, spec, tuned_on, r))
        print(f"  {vid:24s} exact {rows[-1]['exact_month']:>3s}%  e+c {rows[-1]['ec_month']:>3s}% / win {rows[-1]['ec_window']:>3s}%  "
              f"vs tuned {rows[-1]['vs_tuned_ec_month']:16s} height {rows[-1]['same_height_ec_month']}% {rows[-1]['vs_tuned_same_height_ec']:16s} area {rows[-1]['same_area_ec_month']}% access {rows[-1]['same_access_ec_month']}% {rows[-1]['vs_tuned_same_access_ec']:14s} 2026 {rows[-1]['held_out_2026_ec']:>3s}%  "
              f"folds y {rows[-1]['folds_year_beat_tuned']} a {rows[-1]['folds_area_beat_tuned']}  {rows[-1]['confidence']}", flush=True)
    (H.RES / f"round{rnd}.json").write_text(json.dumps(out, indent=1, default=float))
    save_csv(rows, rnd)
    print(f"round {rnd}: {len(versions)} versions ({time.time() - t0:.0f} s)")
    return out


if __name__ == "__main__":
    run_round(int(sys.argv[1]))
