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


if __name__ == "__main__":
    round3() if sys.argv[1:] == ["3"] else main()
