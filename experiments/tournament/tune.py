"""Tournament of Maps: fair picking of settings on finds from 2025 and EARLIER only (2026 never seen).

Round 2: the temperature band (temperature layer alone). Grid: best from 0..10 C (steps of 2), best width 4..10 C,
3 C ramps on each side; plus the same grid for a separate December-January band on top of the year band.
Goal (train only) = mean win rate of exact + candidate finds dated 2025 or earlier, by month and by 2-week window.
Run: site/pipeline/.venv/bin/python experiments/tournament/tune.py      Out: results/tune_r2.json (local)
"""
import json, sys
from itertools import product

import harness as H


def train_score(spec):
    r, _ = H.evaluate(spec)
    return (r["exact + candidate|month"]["train"] + r["exact + candidate|window"]["train"]) / 2


def main():
    H.setup()
    only_t = {"weights": {"temperature": 1.0}}
    grid = [[b0 - 3, b0, b0 + w, b0 + w + 3] for b0, w in product(range(0, 11, 2), range(4, 11, 2))]
    res = sorted(((train_score({**only_t, "temp": g}), g) for g in grid), reverse=True)
    best = res[0][1]
    print("year band, best 5 (train):", [(round(s * 100, 1), g) for s, g in res[:5]], " tuned's band:",
          round(train_score({**only_t, "temp": [1, 4, 10, 16]}) * 100, 1))
    res_dj = sorted(((train_score({**only_t, "temp": best, "temp_dec_jan": g}), g) for g in grid), reverse=True)
    print("Dec-Jan band on top, best 5 (train):", [(round(s * 100, 1), g) for s, g in res_dj[:5]])
    out = dict(year=dict(best=best, top=res[:8]), dec_jan=dict(best=res_dj[0][1], top=res_dj[:8]))
    (H.RES / "tune_r2.json").write_text(json.dumps(out, indent=1))


WIN = dict(temperature=0.25, tree_cover=0.25, mixed=0.15)          # Round 2 winner


def round3():
    """Round 3: the winner's weights, then its tree / mixed ramps, picked on 2025-and-earlier finds only."""
    H.setup()
    ws = sorted(((train_score({"weights": dict(temperature=0.25, tree_cover=t, mixed=m)}), [t, m])
                 for t, m in product((0.1, 0.25, 0.4, 0.6), (0.05, 0.15, 0.25, 0.4))), reverse=True)
    print("weights (trees, mixed) with temperature 0.25, best 5:", [(round(a * 100, 1), b) for a, b in ws[:5]],
          " winner as is:", round(train_score({"weights": WIN}) * 100, 1))
    rs = sorted(((train_score({"weights": WIN, "tree_cover": t, "mixed": m}), [t, m])
                 for t, m in product(([0, 0.4], [0.1, 0.6], [0.2, 0.8], [0.3, 1.0]), ([0, 0.2], [0, 0.4], [0, 0.6], [0.1, 0.5]))), reverse=True)
    print("ramps (tree cover, mixed), best 5:", [(round(a * 100, 1), b) for a, b in rs[:5]])
    (H.RES / "tune_r3.json").write_text(json.dumps(dict(weights=ws[:8], ramps=rs[:8]), indent=1))


def private_score(spec, keep):
    """mean win (exact + candidate, month and window averaged) over the finds where keep(Fs) is True"""
    _, pv = H.evaluate(spec)
    Fs = H.TEST.sets["exact + candidate"]
    sc = []
    for g in ("month", "window"):
        m = Fs[f"ok_{g}"] & keep(Fs)
        sc.append(pv[f"exact + candidate|{g}"]["all"][m].mean())
    return float(sum(sc) / 2)


def grid4(temp=True, small=False):
    tw = (0, 0.1, 0.25) if not small else (0, 0.1, 0.25)
    mw = (0.4, 0.6, 0.8, 1.2) if temp and not small else (0.15, 0.4, 0.8)
    mr = ([0, 0.4], [0.1, 0.5], [0, 0.6], [0.2, 0.8]) if not small else ([0, 0.4], [0.1, 0.5])
    tr = ([0.1, 0.6], [0.3, 1.0]) if not small else ([0.3, 1.0],)
    out = []
    for t, m, a, b in product(tw, mw, mr, tr):
        if t == 0 and b != tr[0]: continue
        w = dict(tree_cover=t, mixed=m, **({"temperature": 0.25} if temp else {}))
        out.append({"weights": {k: v for k, v in w.items() if v}, "mixed": a, "tree_cover": b})
    return out


def round4():
    H.setup()
    train = lambda Fs: Fs["year"] <= 2025
    res = {}
    for name, temp in (("with temperature", True), ("no temperature", False)):
        sc = sorted(((private_score(sp, train), json.dumps(sp)) for sp in grid4(temp)), reverse=True)
        print(f"{name}: {len(sc)} tried; best 5 (train):", [(round(a * 100, 1), b) for a, b in sc[:5]])
        res[name] = sc[:10]
    # leave one area out: re-pick on 2025-and-earlier finds OUTSIDE the area, score the area's finds (all years)
    loao = {}
    for area in H.AREAS:
        cand = grid4(True, small=True)
        best = max(cand, key=lambda sp: private_score(sp, lambda Fs: (Fs["year"] <= 2025) & (Fs["area"] != area)))
        inside = lambda Fs: Fs["area"] == area
        loao[area] = dict(picked=best, area_win=private_score(best, inside), tuned_area_win=private_score({}, inside),
                          r3_leader_area_win=private_score({"weights": dict(temperature=0.25, tree_cover=0.10, mixed=0.40)}, inside))
        print(f"  without {area:28s} picked trees {best['weights'].get('tree_cover', 0)} mixed {best['weights']['mixed']} "
              f"ramps {best['mixed']} {best['tree_cover']} -> {area}: {loao[area]['area_win'] * 100:.0f}% "
              f"(tuned {loao[area]['tuned_area_win'] * 100:.0f}%, R3 leader {loao[area]['r3_leader_area_win'] * 100:.0f}%)")
    res["leave one area out"] = loao
    (H.RES / "tune_r4.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"3": round3, "4": round4}.get(sys.argv[1] if sys.argv[1:] else "", main)()
