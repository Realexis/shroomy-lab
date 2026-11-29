"""Weather tournament: fair picks on 2025-and-earlier finds only (2026 never seen).
Round 3: weights of the WHEN layers (random search), the best simple 3-layer mix, and a season-start gate.
Goal (train only) = effort-weighted win rate of busy-window find spots dated 2025 or earlier.
Run: site/pipeline/.venv/bin/python experiments/weather-tournament/tune.py 3     Out: results/tune_r3.json
"""
import json, sys
from itertools import combinations

import numpy as np

import when as W
from versions import T, TUNED_T

POOL = {"rain30": ["rain", 30, 20, 80], "pulse": ["pulse", 10, 25], "temp": ["temp", TUNED_T], "soil": ["soil", 20, 80],
        "season": ["season"], "first15": ["first_soak", 15, 7, 75, 30], "rain14": ["rain", 14, 10, 50],
        "rain60": ["rain", 60, 40, 160], "frostfree": ["frostfree", 7, 3]}


def train(spec):
    r, _, _ = W.evaluate(spec)
    return r["effort"]["train"]


def spec_of(ws, mult=None):
    return T({"add": [(POOL[k], float(v)) for k, v in ws.items() if v > 0], **({"mult": mult} if mult else {})})


def round3():
    W.setup()
    rng = np.random.default_rng(3)
    res = []
    for _ in range(250):                              # random weight mixes over all 9 layers
        ws = {k: float(rng.choice([0, 0, 0.1, 0.2, 0.3])) for k in POOL}
        if sum(ws.values()) == 0: continue
        res.append((train(spec_of(ws)), ws))
    res.sort(key=lambda x: -x[0])
    print("random search, best 5 (train):", [(round(a * 100, 1), {k: v for k, v in b.items() if v}) for a, b in res[:5]])
    simple = sorted(((train(spec_of({k: 1 for k in c})), list(c)) for c in combinations(POOL, 3)), key=lambda x: -x[0])
    print("best 3-layer mixes (equal weights):", [(round(a * 100, 1), b) for a, b in simple[:5]])
    gate = sorted(((train(spec_of({k: 1 for k in c}, [(tuple(["first_soak", mm, 7, 150, 30]), 0.2)])), list(c), mm)
                   for c in [tuple(simple[0][1]), ("rain30", "temp", "soil")] for mm in (10, 15, 20)), key=lambda x: -x[0])
    print("x season-start gate:", [(round(a * 100, 1), b, mm) for a, b, mm in gate[:4]])
    print("tuned (train):", round(train(__import__("versions").TUNED) * 100, 1))
    (W.RES / "tune_r3.json").write_text(json.dumps(dict(random=res[:10], simple=simple[:10], gate=gate), indent=1))


if __name__ == "__main__":
    round3()
