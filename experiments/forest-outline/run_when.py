"""Forest outline test, WHEN part + COMBINED (forest x weather). Lab only.

The WHEN test (weather-tournament/when.py) does not use the forest outline to score: a find's weather readiness is
the same whatever the outline. The outline only decides WHICH find spots count (25 m circle touching the outline)
and which random squares the side check uses. So each WHEN round is run three times:
  all     every find spot, as in the weather tournament (the same for OLD and OURS)
  old     find spots inside the OLD 2018 forest
  <pick>  find spots inside OUR outline (the cut-off picked in the WHERE Round 0)
Main = effort-weighted win in busy windows (3+ spots of that group), saprotrophs IN as before; "no sapro" = the same
without the saprotroph (dead wood / litter) spots.
  rounds   WHEN rounds 0-4 (weather-tournament/versions.py) + the Round 3 fair pick re-done on each group's finds
  combine  Round 5 again (WHEN shape x strength, picked on 2025-and-earlier, both tests) on OLD and OURS, then the
           final forest x weather vs forest only / weather only / tuned / live on both tests
Run (from the lab folder): site/pipeline/.venv/bin/python experiments/forest-outline/run_when.py rounds|combine
Out: versions.csv (public totals), results/when_*.json (local).
"""
import csv, json, sys, time
from itertools import combinations, product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C                    # noqa: E402
import outline as OL                  # noqa: E402

W = C.when()
_WT = OL.LAB / "experiments/weather-tournament"
V = C._load("wversions", _WT / "versions.py", _WT)
CSV = OL.HERE / "versions.csv"
PICK = json.loads((OL.RES / f"pick{OL.TAG}.json").read_text())["pick"]
GROUPS = ["all", "old", PICK]
POOL = {"rain30": ["rain", 30, 20, 80], "pulse": ["pulse", 10, 25], "temp": ["temp", V.TUNED_T], "soil": ["soil", 20, 80],
        "season": ["season"], "first15": ["first_soak", 15, 7, 75, 30], "rain14": ["rain", 14, 10, 50],
        "rain60": ["rain", 60, 40, 160], "frostfree": ["frostfree", 7, 3]}       # = weather-tournament/tune.py


def use(g):
    return W.use(g, None if g == "all" else OL.mask(g))


def p(x): return "" if x is None else f"{100 * x:.0f}"
def pts(v): return "" if not v or v[0] is None else f"{100 * v[0]:+.0f} ({100 * v[1]:+.0f}..{100 * v[2]:+.0f})"


def score(spec, ref_w=None):
    r, w, _ = W.evaluate(spec, ref_w)
    F = W.FINDS
    ns = F["busy"] & (F["grows"] != "saprotroph")
    r["no_sapro"] = W.stat(w["effort"], ns)
    r["no_sapro_2026"] = W.stat(w["effort"], ns & (F["year"] == 2026))[0]
    return r, w


def row(g, rnd, vid, name, spec, tuned_on, r, ref):
    e, s = r["effort"], r["side"]
    yb = [sum(1 for y in e["years"] if e["years"][y] is not None and ref["effort"]["years"].get(y) is not None and e["years"][y] > ref["effort"]["years"][y]),
          sum(1 for y in e["years"] if e["years"][y] is not None)]
    return dict(part="when rounds", outline=g, score="finds inside" if g != "all" else "all finds", n_ec=r["n_busy"],
                id=vid, round=rnd, name=name, settings=json.dumps({k: [[list(a), b] for a, b in d.items()] for k, d in spec.items()}, separators=(",", ":")),
                tuned_on=tuned_on, when_effort=p(e["all"][0]), when_range=f"{p(e['all'][1])}-{p(e['all'][2])}",
                when_in_season=p(r["in_season"]["all"][0]), when_2026=p(e["test2026"][0]), when_no_sapro=p(r["no_sapro"][0]),
                vs_tuned_when=pts(e.get("vs_ref")), when_years_beat_tuned=f"{yb[0]}/{yb[1]}",
                side_busy=p(s["busy"]), side_empty=p(s["empty"]), side_summer=p(s["summer"]))


WCOLS = ["when_effort", "when_range", "when_in_season", "when_2026", "when_no_sapro", "vs_tuned_when", "when_years_beat_tuned",
         "side_busy", "side_empty", "side_summer", "village", "village_n"]


def save(rows, part):
    old = list(csv.DictReader(CSV.open())) if CSV.exists() else []
    head = list(old[0].keys()) if old else ["part", "outline", "score", "n_ec", "id", "round", "name", "settings", "tuned_on"]
    cols = head + [c for c in WCOLS if c not in head]
    allr = [o for o in old if o.get("part") != part] + rows
    with CSV.open("w", newline="") as f:
        w = csv.DictWriter(f, cols, extrasaction="ignore"); w.writeheader(); w.writerows(allr)


def counts():
    use("all"); allf = W.FINDS
    key = lambda F: set(zip(F["day"], F["sq"]))
    a = key(allf)
    out = {}
    for g in ["old"] + OL.CANDIDATES:
        use(g); F = W.FINDS; k = key(F)
        use("old"); ko = key(W.FINDS)
        use(g)
        out[g] = dict(spots=len(F["sq"]), busy=int(F["busy"].sum()), busy_2026=int((F["busy"] & (F["year"] == 2026)).sum()),
                      gained=len(k - ko), lost=len(ko - k), of_all=len(a))
    print("WHEN find spots inside each outline:", json.dumps(out))
    return out


def fair_pick(g):
    """weather-tournament Round 3 again, on this group's 2025-and-earlier finds"""
    use(g)
    train = lambda sp: W.evaluate(sp)[0]["effort"]["train"]
    spec_of = lambda ws: V.T({"add": [(POOL[k], float(v)) for k, v in ws.items() if v > 0]})
    rng = np.random.default_rng(3); res = []
    for _ in range(250):
        ws = {k: float(rng.choice([0, 0, 0.1, 0.2, 0.3])) for k in POOL}
        if sum(ws.values()): res.append((train(spec_of(ws)), ws))
    res.sort(key=lambda x: -x[0])
    simple = sorted(((train(spec_of({k: 1 for k in c})), list(c)) for c in combinations(POOL, 3)), key=lambda x: -x[0])
    print(f"  fair pick on {g}: random best {res[0][0] * 100:.1f} {dict((k, v) for k, v in res[0][1].items() if v)};"
          f" best 3-layer {[(round(a * 100, 1), b) for a, b in simple[:3]]}", flush=True)
    return res[:5], simple[:5]


def rounds():
    t0 = time.time()
    cnt = counts()
    picks = {g: fair_pick(g) for g in GROUPS}
    rows, out = [], {}
    for g in GROUPS:
        use(g)
        ref, ref_w = score(V.TUNED)
        extra = [(f"r3-simple3-{g}", f"Best 3-layer mix picked on {g} finds", V.T({"add": [(POOL[k], 1) for k in picks[g][1][0][1]]}), "<=2025")]
        for rnd in sorted(V.ROUNDS):
            vs = [(v[0], v[1], v[3], v[4]) for v in V.ROUNDS[rnd]] + ([(a, b, c, d) for a, b, c, d in extra] if rnd == 3 else [])
            for vid, name, spec, tuned_on in vs:
                r, _ = score(spec, ref_w)
                rows.append(row(g, rnd, vid, name, spec, tuned_on, r, ref)); out[f"{g}|{vid}"] = r
        print(f"  {g} done ({time.time() - t0:.0f} s)", flush=True)
    save(rows, "when rounds")
    (OL.RES / f"when_rounds{OL.TAG}.json").write_text(json.dumps(dict(counts=cnt, picks=picks, results=out), default=float))
    for g in GROUPS:
        rr = sorted([r for r in rows if r["outline"] == g and not r["id"].startswith(("calendar", "r1-cal", "r2-cal"))], key=lambda r: -float(r["when_effort"] or 0))
        print(f"\nWHEN, {g} (busy spots {rr[0]['n_ec']}):")
        for r in rr[:6] + [r for r in rr if r["id"] in ("tuned", "live")]:
            print(f"   {r['id']:22s} {r['when_effort']:>3s}% ({r['when_range']})  in-season {r['when_in_season']}%  2026 {r['when_2026']}%  no-sapro {r['when_no_sapro']}%  "
                  f"vs tuned {r['vs_tuned_when']}  yrs {r['when_years_beat_tuned']}  side busy {r['side_busy']} empty {r['side_empty']} summer {r['side_summer']}")


def combine():
    """Round 5 (WHEN shape x strength) on OLD and OURS, then forest x weather on both tests"""
    H = C.where()
    W2 = dict(temperature=0.25, tree_cover=0.10, mixed=0.40)
    VARS = ["temp+season+first15", "temp+first15", "season+first15", "first15"]; FLOORS = [0.0, 0.3, 0.5, 0.7]
    out = {}
    for ol in ("old", PICK):
        use(ol); _, ref_b = score(V.TUNED)
        H.use(ol, "own"); _, ref_a = H.evaluate({})
        rows5 = []
        for v, fl in product(VARS, FLOORS):
            ra, _ = H.evaluate({"weights": W2, "mult": {f"whenvar:{v}": fl}}, ref_a)
            rb, _ = score(V.T({"add": [(["where"], 1)], "mult": [(["when_var", v.split("+")], fl)]}), ref_b)
            a, b = ra["exact + candidate|month"], rb["effort"]
            rows5.append(dict(when=v, floor=fl, pick=(a["train"] + b["train"]) / 2, where=a["win"][0], when_=b["all"][0]))
        best = max(rows5, key=lambda r: r["pick"])
        top = sorted(rows5, key=lambda r: -r["pick"])[:5]
        print(f"  Round 5 on {ol}: picked {best['when']} floor {best['floor']}; top 5 (train): "
              f"{[(r['when'], r['floor'], round(r['pick'] * 100, 1)) for r in top]}", flush=True)
        out[f"r5|{ol}"] = dict(best=best, top=top)
    # forest x weather etc. on the WHEN test, each group
    VV = {"live": V.LIVE, "tuned": V.TUNED, "forest only (🥈)": V.T({"add": [(["where"], 1)]}),
          "weather only (WHEN winner)": V.T({"add": [(["simple3"], 1)]}),
          "FINAL forest x weather": V.T({"add": [(["where"], 1)], "mult": [(["when_var", ("season", "first15")], 0.5)]})}
    rows = []
    for g in GROUPS:
        use(g); ref, ref_w = score(V.TUNED)
        for k, sp in VV.items():
            r, _ = score(sp, ref_w); out[f"{g}|{k}"] = r
            x = row(g, 9, k, k, sp, "", r, ref); x["part"] = "combined when"; rows.append(x)
            print(f"  WHEN {g:7s} {k:28s} {x['when_effort']:>3s}% ({x['when_range']}) in-season {x['when_in_season']}% 2026 {x['when_2026']}% "
                  f"no-sapro {x['when_no_sapro']}% vs tuned {x['vs_tuned_when']} side empty {x['side_empty']} summer {x['side_summer']}", flush=True)
    save(rows, "combined when")
    (OL.RES / f"when_combine{OL.TAG}.json").write_text(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    {"rounds": rounds, "combine": combine}[sys.argv[1]]()
