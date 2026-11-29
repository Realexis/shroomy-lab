"""Forest outline test, WHERE part: the Tournament of Maps again, OLD forest outline vs OURS (our tree map).

  round0  every candidate outline: squares, finds inside (gained / lost vs old: counts only), village-level finds
          inside; tuned and the 🥈 scored 3 ways; pick the cut-off on 2025-and-earlier finds (head-to-head score)
  rounds  Tournament of Maps rounds 0-4 (the same versions, tournament/versions.py) on OLD and the picked OURS, each
          scored 3 ways; the fair picks (rounds 2-4) re-done on OURS -> extra "picked on OURS" versions
  final   the finalists + forest x weather + the village-level finds, both outlines
THREE SCORES (each find's win rate vs 4,000 random circles; 50% = coin toss):
  own    finds and random circles inside that outline (the tournaments as before) -> "does the recipe change?"
  same   only finds inside BOTH outlines, random circles of the outline itself
  arena  head-to-head: finds and random circles on the SHARED ground (old OR ours 10%), the same for both
         outlines; a square outside the outline scores 0 (on the map it is not shown) -> "which outline wins?"
Run (from the lab folder): site/pipeline/.venv/bin/python experiments/forest-outline/run_where.py round0|rounds|final
Out: versions.csv (public: totals only), results/where_*.json (local).
"""
import csv, json, sys, time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C                    # noqa: E402
import outline as OL                  # noqa: E402

H = C.where()
_T = OL.LAB / "experiments/tournament"
RUN = C._load("run", _T / "run.py", _T)                # tournament/run.py (row maths, confidence labels)
TU = C._load("tune_t", _T / "tune.py", _T)             # tournament/tune.py (train_score, grid4, private_score)
ROUNDS = C._load("versions", _T / "versions.py", _T).ROUNDS

CSV = OL.HERE / "versions.csv"
W2 = dict(temperature=0.25, tree_cover=0.10, mixed=0.40)
MIXED = {"weights": W2}                                                   # 🥈, the lab's WHERE today
FXW = {"weights": W2, "mult": {"whenvar:season+first15": 0.5}}           # forest x weather (weather tournament final)
PICK_FILE = OL.RES / f"pick{OL.TAG}.json"
MODES = {"own": "own outline", "same": "same finds", "arena": "head-to-head"}
SPLIT = "exact + candidate"


def pr(x): return "" if x is None else f"{100 * x:.0f}"


def headline(r):
    c, e, w = r[f"{SPLIT}|month"], r["exact|month"], r[f"{SPLIT}|window"]
    return dict(n=c["n"], ec=c["win"][0], ec_lo=c["win"][1], ec_hi=c["win"][2], exact=e["win"][0], window=w["win"][0],
                train=(c["train"] + w["train"]) / 2, y2026=c["test2026"][0], height=c["same_height"][0],
                area=c["same_area"][0], access=c["same_access"][0])


def finds_in(ol, mode="own"):
    T = H.use(ol, mode)
    return {k: set(Fs["ids"]) for k, Fs in T.sets.items()}


def village_finds():
    """village-level finds as typical-forest near_test reads them (saprotrophs out): (x, y, radius)"""
    tf = C._load("tf", OL.LAB / "experiments/typical-forest/run.py", OL.LAB / "experiments/typical-forest")
    from pyproj import Transformer
    to = Transformer.from_crs("EPSG:4326", "EPSG:32636", always_xy=True)
    seen, out = set(), []
    for r in json.load(open(tf.NEAR_SRC))["records"]:
        if r.get("lq") != "near" or r.get("group") != "mushroom" or not r.get("month") or not r.get("acc_m"): continue
        k = ((r["date"] or "")[:10], round(r["lat"], 3), round(r["lon"], 3), r["name"])
        if k in seen: continue
        seen.add(k)
        if tf.GROW.get(r.get("grow"), "not sorted") == "saprotroph": continue
        x, y = to.transform(r["lon"], r["lat"]); out.append((x, y, float(min(max(r["acc_m"], 1000), 5000))))
    return tf, out


def village_inside(vf, ol):
    from scipy.spatial import cKDTree
    r, c = np.nonzero(OL.mask(ol))
    t = cKDTree(np.c_[H.X0 + (c + 0.5) * H.RESM, H.Y0 - (r + 0.5) * H.RESM])
    return sum(bool(t.query_ball_point([x, y], rad)) for x, y, rad in vf)


def pick_rule(rows):
    """best head-to-head train score (2025-and-earlier finds; mean of tuned and the 🥈); ties (within 1 point):
    simpler wins = any trees before 'no orchards', then the cut-off nearest 15% (the one already tested)"""
    best = max(r["pick_score"] for r in rows)
    tied = [r for r in rows if r["pick_score"] >= best - 0.01]
    return min(tied, key=lambda r: (r["outline"].endswith("w"), abs(int(r["outline"][4:6]) - 15)))["outline"], tied


def round0():
    t0 = time.time()
    _, vf = village_finds()
    old_ids = finds_in("old")
    rows, out = [], {}
    for ol in ["old"] + OL.CANDIDATES:
        ids = finds_in(ol)
        row = dict(outline=ol, name=OL.NAMES[ol], squares=int(OL.mask(ol).sum()),
                   squares_also_old=int((OL.mask(ol) & OL.mask("old")).sum()),
                   exact=len(ids["exact"]), ec=len(ids[SPLIT]),
                   ec_gained=len(ids[SPLIT] - old_ids[SPLIT]), ec_lost=len(old_ids[SPLIT] - ids[SPLIT]),
                   village=village_inside(vf, ol))
        for name, spec in (("tuned", {}), ("mixed", MIXED)):
            for mode in ("own", "same", "arena"):
                if ol == "old" and mode == "same": continue
                H.use(ol, mode); r, _ = H.evaluate(spec)
                row[f"{name}|{mode}"] = headline(r)
        row["pick_score"] = (row["tuned|arena"]["train"] + row["mixed|arena"]["train"]) / 2 if ol != "old" else None
        rows.append(row)
        a, b = row["mixed|own"], row["mixed|arena"]
        print(f"  {ol:8s} squares {row['squares']:6,d} finds e+c {row['ec']:3d} (+{row['ec_gained']} -{row['ec_lost']}) exact {row['exact']:3d} "
              f"village {row['village']:3d} | 🥈 own {pr(a['ec'])}% head-to-head {pr(b['ec'])}% (train {pr(b['train'])}) "
              f"tuned h2h {pr(row['tuned|arena']['ec'])}%", flush=True)
    pick, tied = pick_rule([r for r in rows if r["outline"] != "old"])
    print(f"picked: {pick} ({OL.NAMES[pick]}); tied within 1 point: {[r['outline'] for r in tied]}  ({time.time() - t0:.0f} s)")
    PICK_FILE.write_text(json.dumps(dict(pick=pick, tied=[r["outline"] for r in tied]), indent=1))
    (OL.RES / f"where_round0{OL.TAG}.json").write_text(json.dumps(rows, indent=1, default=float))
    return rows, pick


def picked():
    return json.loads(PICK_FILE.read_text())["pick"]


# ------------------------------------------------------------------ fair picks re-done on OURS (own outline, <=2025)
def fair_picks(ol):
    H.use(ol, "own")
    from itertools import product
    only_t = {"weights": {"temperature": 1.0}}
    grid = [[b0 - 3, b0, b0 + w, b0 + w + 3] for b0, w in product(range(0, 11, 2), range(4, 11, 2))]
    band = max(grid, key=lambda g: TU.train_score({**only_t, "temp": g}))
    band_dj = max(grid, key=lambda g: TU.train_score({**only_t, "temp": band, "temp_dec_jan": g}))
    ws = max(product((0.1, 0.25, 0.4, 0.6), (0.05, 0.15, 0.25, 0.4)),
             key=lambda tm: TU.train_score({"weights": dict(temperature=0.25, tree_cover=tm[0], mixed=tm[1])}))
    WIN = dict(temperature=0.25, tree_cover=0.25, mixed=0.15)
    rs = max(product(([0, 0.4], [0.1, 0.6], [0.2, 0.8], [0.3, 1.0]), ([0, 0.2], [0, 0.4], [0, 0.6], [0.1, 0.5])),
             key=lambda tm: TU.train_score({"weights": WIN, "tree_cover": tm[0], "mixed": tm[1]}))
    train = lambda Fs: Fs["year"] <= 2025
    g4 = max(TU.grid4(True), key=lambda sp: TU.private_score(sp, train))
    g4n = max(TU.grid4(False), key=lambda sp: TU.private_score(sp, train))
    loao = {}
    for area in H.AREAS:                     # leave one area out: pick without the area, score the area
        best = max(TU.grid4(True, small=True), key=lambda sp: TU.private_score(sp, lambda Fs: (Fs["year"] <= 2025) & (Fs["area"] != area)))
        inside = lambda Fs: Fs["area"] == area
        loao[area] = dict(picked=best, area_win=TU.private_score(best, inside), tuned_area_win=TU.private_score({}, inside),
                          mixed_area_win=TU.private_score(MIXED, inside))
    tag = f" (picked on {ol})"
    V = [("r2-temp-fair-" + ol, "Temperature only, band picked fairly" + tag, f"Band picked on 2025-and-earlier finds inside {ol}.",
          {**only_t, "temp": band}, "<=2025"),
         ("r2-temp-fair-dj-" + ol, "Temperature only, fair band + own Dec-Jan band" + tag, "Both bands picked fairly.",
          {**only_t, "temp": band, "temp_dec_jan": band_dj}, "<=2025"),
         ("r3-win-fair-weights-" + ol, "Winner, weights picked fairly" + tag, f"trees {ws[0]}, mixed {ws[1]} (with temperature 0.25).",
          {"weights": dict(temperature=0.25, tree_cover=ws[0], mixed=ws[1])}, "<=2025"),
         ("r3-win-fair-ramps-" + ol, "Winner, tree settings picked fairly" + tag, f"tree cover ramp {rs[0]}, mixed ramp {rs[1]}.",
          {"weights": WIN, "tree_cover": rs[0], "mixed": rs[1]}, "<=2025"),
         ("r4-wide-fair-" + ol, "Wider fair pick (with temperature)" + tag, "Weights + ramps picked together (tune.py 4 grid).", g4, "<=2025"),
         ("r4-notemp-fair-" + ol, "Trees + mixed, picked fairly (no temperature)" + tag, "No weather at all (tune.py 4 grid).", g4n, "<=2025")]
    (OL.RES / f"where_fairpicks_{ol}{OL.TAG}.json").write_text(json.dumps(dict(versions=[v[3] for v in V], loao=loao), indent=1, default=float))
    print("fair picks on", ol, json.dumps({v[0]: H.short(v[3]) for v in V}))
    print("leave one area out:", {a: f"{100 * d['area_win']:.0f}% (tuned {100 * d['tuned_area_win']:.0f}, 🥈 {100 * d['mixed_area_win']:.0f})" for a, d in loao.items()})
    return V, loao


EXTRA_ROUND = {"r2": 2, "r3": 3, "r4": 4}


def csv_rows(ol, mode, rnd, vers, ref_w, pairs=None):
    H.use(ol, mode)
    rows, res = [], {}
    for vid, name, q, spec, tuned_on in vers:
        r, _ = H.evaluate(spec, ref_w)
        row = RUN.row(vid, rnd, name, q, spec, tuned_on, r)
        row = dict(outline=ol, score=mode, n_ec=r[f"{SPLIT}|month"]["n"], **row)
        rows.append(row); res[vid] = r
    return rows, res


def save(rows, part):
    old = list(csv.DictReader(CSV.open())) if CSV.exists() else []
    keep = [o for o in old if o.get("part") != part]
    allr = keep + [dict(part=part, **r) for r in rows]
    cols = ["part", "outline", "score", "n_ec"] + RUN.COLS
    with CSV.open("w", newline="") as f:
        w = csv.DictWriter(f, cols, extrasaction="ignore"); w.writeheader(); w.writerows(allr)


def modes_for(ol, other):
    return [("own", "own"), (f"same:{other}", "same"), ("arena", "arena")]


def rounds():
    t0 = time.time()
    pk = picked()
    extra, loao = fair_picks(pk)
    by_round = {r: list(v) for r, v in ROUNDS.items()}
    for v in extra: by_round[EXTRA_ROUND[v[0][:2]]].append(v)
    rows, out = [], {}
    for ol, other in (("old", pk), (pk, "old")):
        for mode, label in modes_for(ol, other):
            H.use(ol, mode)
            _, ref_w = H.evaluate({}); _, ref_w = H.evaluate({}, ref_w)
            for rnd in sorted(by_round):
                rr, res = csv_rows(ol, mode, rnd, by_round[rnd], ref_w)
                for x in rr: x["score"] = label
                rows += rr; out[f"{ol}|{label}|{rnd}"] = res
            print(f"  {ol:8s} {label:6s} done ({time.time() - t0:.0f} s)", flush=True)
    save(rows, "where rounds")
    (OL.RES / f"where_rounds{OL.TAG}.json").write_text(json.dumps(out, default=float))
    show(rows)


def show(rows):
    """leaderboard: top versions per outline x score (exact + candidate, months)"""
    key = lambda r: -float(r["ec_month"] or 0)
    for ol in dict.fromkeys(r["outline"] for r in rows):
        for sc in dict.fromkeys(r["score"] for r in rows):
            rr = sorted([r for r in rows if r["outline"] == ol and r["score"] == sc], key=key)
            if not rr: continue
            print(f"\n{ol} / {sc} (n={rr[0]['n_ec']}):")
            for r in rr[:8] + [r for r in rr if r["id"] in ("tuned", "live", "r3-win-fair-weights")]:
                print(f"   {r['id']:28s} e+c {r['ec_month']:>3s}% ({r['ec_month_range']})  exact {r['exact_month']:>3s}%  window {r['ec_window']:>3s}%  "
                      f"height {r['same_height_ec_month']}  area {r['same_area_ec_month']}  access {r['same_access_ec_month']}  "
                      f"2026 {r['held_out_2026_ec']:>3s}%  vs tuned {r['vs_tuned_ec_month']}  {r['confidence']}")


FINALISTS = ["live", "tuned", "r3-win-fair-weights", "r4-not-calabrian", "r4-notemp-fair"]


def final():
    """finalists (+ the OURS-picked leaders) + forest x weather, every score, + the village-level finds"""
    pk = picked()
    allv = {v[0]: v for r in ROUNDS.values() for v in r}
    extra, _ = (json.loads((OL.RES / f"where_fairpicks_{pk}{OL.TAG}.json").read_text()), None)
    vs = [allv[v] for v in FINALISTS]
    vs.append(("r3-win-fair-weights-" + pk, f"Mixed forest, weights picked on {pk}", "", extra["versions"][2], "<=2025"))
    vs.append(("fxw", "Forest x weather (weather tournament final)", "", FXW, "<=2025"))
    tf, _ = village_finds()
    rows, out = [], {}
    for ol, other in (("old", pk), (pk, "old")):
        for mode, label in modes_for(ol, other):
            H.use(ol, mode)
            _, ref_w = H.evaluate({}); _, ref_w = H.evaluate({}, ref_w)
            rr, res = csv_rows(ol, mode, 9, vs, ref_w)
            for x in rr: x["score"] = label
            if label != "same":       # village-level finds: own outline, or head-to-head on the shared ground (0 outside)
                grid = OL.mask("arena" if label == "arena" else ol)
                zero = H.CUBE.z[f"ol_{ol}"].astype("float32")
                maps = {vid: H.maps(spec)["month"] * zero[None] for vid, _, _, spec, _ in vs}
                tf.VERSIONS = [(vid, "x") for vid in maps]
                near = tf.near_test(maps, H.CUBE.z["rows"], H.CUBE.z["cols"], {"x": grid}, H.CUBE.z["band"].astype(int))
                near.pop("_finds")                 # private places: never saved
                for x in rr:
                    v = near["not saprotrophs"][f"{x['id']} / forest x"]
                    x["village"], x["village_n"] = pr(v["win"][0]), v["n"]
                    res[x["id"]]["village"] = {g: near[g][f"{x['id']} / forest x"] for g in near}
            rows += rr; out[f"{ol}|{label}"] = res
    save(rows, "where final")
    (OL.RES / f"where_final{OL.TAG}.json").write_text(json.dumps(out, default=float))
    for r in rows:
        print(f"  {r['outline']:8s} {r['score']:6s} {r['id']:28s} n {r['n_ec']:>3} e+c {r['ec_month']:>3s}% ({r['ec_month_range']}) exact {r['exact_month']:>3s}% "
              f"window {r['ec_window']:>3s}% 2026 {r['held_out_2026_ec']:>3s}% village {r.get('village', '-')}% (n {r.get('village_n', '-')}) "
              f"height {r['same_height_ec_month']} area {r['same_area_ec_month']} access {r['same_access_ec_month']} vs tuned {r['vs_tuned_ec_month']}")




def compare(outlines=None):
    """head-to-head, PAIRED: each outline minus OLD on the SAME finds and the SAME random circles (shared ground)"""
    pk = picked()
    outlines_default = outlines is None
    outlines = outlines or [pk] + [o for o in ("ours10", "ours20", "ours25", "ours15w") if o != pk]
    allv = {v[0]: v for r in ROUNDS.values() for v in r}
    recipes = {"tuned": {}, "mixed forest (🥈)": MIXED, "not Calabrian (🥇)": allv["r4-not-calabrian"][3],
               "forest only": allv["r4-notemp-fair"][3], "forest x weather": FXW, "live": H.LIVE}
    T0 = H.use("old", "arena"); Fs = T0.sets[SPLIT]
    pv_old = {k: H.evaluate(sp)[1] for k, sp in recipes.items()}
    out = {}
    for ol in outlines:
        T1 = H.use(ol, "arena"); assert T1.sets[SPLIT]["ids"] == Fs["ids"]
        res = {}
        for k, sp in recipes.items():
            pv = H.evaluate(sp)[1]
            r = {}
            for tier in ("exact", SPLIT):
                F_ = T1.sets[tier]
                for g in ("month", "window"):
                    d = pv[f"{tier}|{g}"]["all"] - pv_old[k][f"{tier}|{g}"]["all"]
                    ok = F_[f"ok_{g}"]
                    r[f"{tier}|{g}"] = dict(diff=H.stat(d, F_, ok), train=H.stat(d, F_, ok & (F_["year"] <= 2025)),
                                            y2026=H.stat(d, F_, ok & (F_["year"] == 2026)),
                                            ours=float(pv[f"{tier}|{g}"]["all"][ok].mean()), old=float(pv_old[k][f"{tier}|{g}"]["all"][ok].mean()),
                                            years_better=[int(sum(d[ok & m].mean() > 0 for m in H.year_folds(F_).values() if (ok & m).any())),
                                                          int(sum((ok & m).any() for m in H.year_folds(F_).values()))],
                                            areas_better=[int(sum(d[ok & (F_["area"] == a)].mean() > 0 for a in H.AREAS if (ok & (F_["area"] == a)).any())),
                                                          int(sum((ok & (F_["area"] == a)).any() for a in H.AREAS))],
                                            by_year={y: float(d[ok & m].mean()) for y, m in H.year_folds(F_).items() if (ok & m).any()},
                                            by_area={a: float(d[ok & (F_["area"] == a)].mean()) for a in H.AREAS if (ok & (F_["area"] == a)).any()})
            res[k] = r
            c = r[f"{SPLIT}|month"]
            f = lambda v: f"{100 * v[0]:+.0f} ({100 * v[1]:+.0f}..{100 * v[2]:+.0f})"
            print(f"  {ol:8s} {k:20s} OURS {100 * c['ours']:.0f}% vs OLD {100 * c['old']:.0f}%: {f(c['diff'])}  <=2025 {f(c['train'])}  2026 {f(c['y2026'])}  "
                  f"exact {f(r['exact|month']['diff'])}  2-week {f(r[f'{SPLIT}|window']['diff'])}  years {c['years_better']} areas {c['areas_better']}", flush=True)
        out[ol] = res
    # where the arena finds sit (counts only, no spots)
    t = OL.trees(); big = np.argmax(np.stack([t["pine"], t["oak"], t["other"]]), axis=0)
    grp = {0: "pine", 1: "oak", 2: "other trees (olive, carob, plane...)"}
    om, pm = OL.mask("old"), OL.mask(pk)
    cnt = {}
    for i in range(Fs["n"]):
        sq = Fs["circ"][i]
        rr, cc = H.CUBE.z["rows"][sq], H.CUBE.z["cols"][sq]
        io, ip = om[rr, cc].any(), pm[rr, cc].any()
        where = "both" if io and ip else "old only" if io else f"{pk} only" if ip else "neither (10-15% trees)"
        key = (where, "2026" if Fs["year"][i] == 2026 else "<=2025")
        cnt.setdefault(where, {"<=2025": 0, "2026": 0, "trees": {}})[key[1]] += 1
        if where != "both":
            j = int(np.argmax(H.CUBE.z["tm_tree_cover"][sq])); g = grp[int(big[rr[j], cc[j]])]
            cnt[where]["trees"][g] = cnt[where]["trees"].get(g, 0) + 1
    print("arena finds (exact + candidate):", json.dumps(cnt))
    out["_counts"] = cnt
    name = "where_compare" if outlines_default else "where_compare_" + "_".join(outlines).replace("+", "-")
    (OL.RES / f"{name}{OL.TAG}.json").write_text(json.dumps(out, indent=1, default=float))
    return out


def round6():
    """Round 6 (lesson of the rounds: OURS gains in new squares, loses a little in dropped ones): OLD or OURS together"""
    return compare(["old+ours15"])


if __name__ == "__main__":
    {"round0": round0, "rounds": rounds, "final": final, "compare": compare, "round6": round6}[sys.argv[1]]()
