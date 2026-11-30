"""Re-score check: EVERY tournament version, settings FROZEN (no re-tuning), on the bigger finds database. Lab only.

Forest outline: OUR tree map at 15% tree cover (experiments/forest-outline, "ours15"; what staging uses now).
Tests (the same maths as the tournaments):
  PRECISE  typical-year WHERE test: exact + likely-exact finds, 25 m circles, month and two-week maps, 4,000 random
           circles inside the outline, saprotrophs out (tournament/harness.py)
  ROUGH    village / area records: a circle as wide as the place uncertainty (1-5 km), mean month score of the
           forest squares inside, vs random circles of the same size; saprotrophs out (typical-forest near_test)
  WHEN     real dates from 2022, two-week windows, effort-weighted, busy windows (3+ spots), saprotrophs in as the
           weather tournament did (weather-tournament/when.py)
  NEW ONLY each test again on the records the tournaments never saw
Columns: "old" = as published (2018 forest outline), "old data, ours15" = the same old finds on ours15 (the bridge:
only the outline changed), "new" = the bigger database on ours15.
The calendar versions keep the calendar learned from the OLD finds (frozen).
Run: site/pipeline/.venv/bin/python experiments/rescore/rescore.py where|rough|when|summary
Out: experiments/rescore/versions.csv (public totals), results/*.json (local)
"""
import contextlib, csv, io, json, sys
from datetime import date
from pathlib import Path

import numpy as np

LAB = Path(__file__).resolve().parents[2]
HERE = LAB / "experiments/rescore"; RES = HERE / "results"
sys.path.insert(0, str(LAB / "experiments/forest-outline"))
import common as C            # noqa: E402
import outline as OL          # noqa: E402

OUT = "ours15"
PRE = json.loads((RES / "precise.json").read_text())
_T, _WT = LAB / "experiments/tournament", LAB / "experiments/weather-tournament"


def p(x): return "" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{100 * x:.0f}"
def rg(v): return "" if v is None or v[0] is None else f"{100 * v[1]:.0f}-{100 * v[2]:.0f}"


def old_table(path, key="id"):
    return {r[key]: r for r in csv.DictReader(open(path))} if Path(path).exists() else {}


# ------------------------------------------------------------------ WHERE versions (Tournament of Maps + finals)
def where_versions():
    ROUNDS = C._load("versions", _T / "versions.py", _T).ROUNDS
    seen, out = set(), []
    for rnd in sorted(ROUNDS):
        for vid, name, q, spec, tuned_on in ROUNDS[rnd]:
            if vid not in seen: seen.add(vid); out.append((vid, rnd, name, spec))
    fp = json.loads((OL.RES / "where_fairpicks_ours15.json").read_text())["versions"]
    for vid, sp in zip(["r2-temp-fair-ours15", "r2-temp-fair-dj-ours15", "r3-win-fair-weights-ours15", "r3-win-fair-ramps-ours15",
                        "r4-wide-fair-ours15", "r4-notemp-fair-ours15"], fp):
        out.append((vid, "outline", vid.replace("-", " "), sp))
    W2 = dict(temperature=0.25, tree_cover=0.10, mixed=0.40)
    out.append(("fxw-first", "combined", "Forest x weather, first try (x WHEN3)", {"weights": W2, "mult": {"when3": 0.0}}))
    out.append(("fxw", "combined", "FINAL forest x weather", {"weights": W2, "mult": {"whenvar:season+first15": 0.5}}))
    return out


def where_sets(H, recs):
    H.all_finds = lambda: recs
    H._TESTS.clear()
    return H.use(OUT, "own")


def where():
    H = C.where()
    V = where_versions()
    pub = old_table(_T / "versions.csv"); fo = {r["id"]: r for r in csv.DictReader(open(OL.HERE / "versions.csv"))
                                                if r["part"] in ("where rounds", "where final") and r["outline"] == OUT and r["score"] == "own"}
    scen = {"old data": [r for r in PRE if r["seen"]],
            "new": [dict(r, tier="candidate" if r["tier"] == "any_mushroom" else r["tier"]) for r in PRE],
            "new only": [dict(r, tier="exact") for r in PRE if not r["seen"]]}     # (both sets = the same 40 rows)
    res, priv = {}, {}
    for sname, recs in scen.items():
        T = where_sets(H, recs)
        Fs = T.sets["exact + candidate"]
        print(f"{sname}: {Fs['n']} find spots in the forest (exact {T.sets['exact']['n']}); months with 5+: {int(Fs['ok_month'].sum())}", flush=True)
        for vid, rnd, name, spec in V:
            r, pv = H.evaluate(spec)
            c = r["exact + candidate|month"]
            res.setdefault(vid, {})[sname] = dict(n=c["n"], win=c["win"], window=r["exact + candidate|window"]["win"][0],
                                                  exact=r["exact|month"]["win"][0] if r["exact|month"]["n"] else None,
                                                  y2026=c["test2026"][0], height=c["same_height"][0], access=c["same_access"][0])
            priv.setdefault(sname, {})[vid] = pv["exact + candidate|month"]["all"]
        priv[sname]["_Fs"] = dict(ok=Fs["ok_month"], bootw=Fs["bootw"])
    rows = []
    for vid, rnd, name, spec in V:
        a, b, n = res[vid]["old data"], res[vid]["new"], res[vid]["new only"]
        rows.append(dict(test="precise (WHERE)", id=vid, round=rnd, name=name, settings=json.dumps(H.short(spec), separators=(",", ":")),
                         old_published=pub.get(vid, {}).get("ec_month", ""), old_data_ours15=p(a["win"][0]), old_range=rg(a["win"]),
                         new=p(b["win"][0]), new_range=rg(b["win"]), new_n=b["n"], new_2026=p(b["y2026"]), new_same_height=p(b["height"]),
                         new_only=p(n["win"][0]), new_only_range=rg(n["win"]), new_only_n=n["n"]))
    save(rows, "precise (WHERE)")
    (RES / "where.json").write_text(json.dumps(res, default=float))
    np.savez_compressed(RES / "where_wins.npz", **{f"{s}|{k}": v if not isinstance(v, dict) else np.array([]) for s, d in priv.items() for k, v in d.items() if k != "_Fs"},
                        **{f"{s}|_ok": d["_Fs"]["ok"] for s, d in priv.items()}, **{f"{s}|_bootw": d["_Fs"]["bootw"] for s, d in priv.items()})
    show(rows)


# ------------------------------------------------------------------ ROUGH (village / area records)
def rough():
    H = C.where()
    V = where_versions()
    tf = C._load("tf", LAB / "experiments/typical-forest/run.py", LAB / "experiments/typical-forest")
    zero = H.CUBE.z[f"ol_{OUT}"].astype("float32")
    maps = {vid: H.maps(spec)["month"] * zero[None] for vid, _, _, spec in V}
    tf.VERSIONS = [(vid, "x") for vid in maps]
    res = {}
    for sname, src in (("old data", "rough_old.json"), ("new", "rough.json"), ("new only", "rough_new.json")):
        tf.NEAR_SRC = RES / src
        with contextlib.redirect_stdout(io.StringIO()):
            near = tf.near_test(maps, H.CUBE.z["rows"], H.CUBE.z["cols"], {"x": OL.mask(OUT)}, H.CUBE.z["band"].astype(int))
        near.pop("_finds")
        for vid in maps:
            res.setdefault(vid, {})[sname] = {g: near[g][f"{vid} / forest x"] for g in near}
        print(f"rough {sname}: n (not saprotrophs) = {near['not saprotrophs'][f'{V[0][0]} / forest x']['n']}", flush=True)
    rows = []
    for vid, rnd, name, spec in V:
        g = lambda s: res[vid][s]["not saprotrophs"]
        rows.append(dict(test="rough (village / area)", id=vid, round=rnd, name=name, settings=json.dumps(H.short(spec), separators=(",", ":")),
                         old_data_ours15=p(g("old data")["win"][0]), old_range=rg(g("old data")["win"]),
                         new=p(g("new")["win"][0]), new_range=rg(g("new")["win"]), new_n=g("new")["n"],
                         new_tree_mushrooms=p(res[vid]["new"]["tree mushrooms"]["win"][0]),
                         new_only=p(g("new only")["win"][0]), new_only_range=rg(g("new only")["win"]), new_only_n=g("new only")["n"]))
    save(rows, "rough (village / area)")
    (RES / "rough_scores.json").write_text(json.dumps(res, default=float))
    show(rows)


# ------------------------------------------------------------------ WHEN
def when_setup():
    W = C._load("when", _WT / "when.py", _WT)
    V = C._load("wversions", _WT / "versions.py", _WT)
    W.WH.TREES = OL.TREEMAP
    W.DATA_PATH = RES / "when_data.npz"
    fr, fc = np.nonzero(OL.mask("arena"))
    pick = np.random.default_rng(31).integers(0, len(fr), 4000)
    W.EXTRA_RC = [(int(fr[i]), int(fc[i])) for i in pick]
    from pyproj import Transformer
    to = Transformer.from_crs("EPSG:4326", "EPSG:32636", always_xy=True)
    rough_ = [r for r in json.loads((RES / "rough.json").read_text())["records"] if r["date"] and r["year"] >= 2022]
    allrecs = [dict(r, tier="candidate" if r["tier"] == "any_mushroom" else r["tier"], kind="precise") for r in PRE]
    for r in rough_:
        x, y = to.transform(r["lon"], r["lat"])
        allrecs.append(dict(id=r["id"], date=r["date"], year=r["year"], month=r["month"], x=x, y=y, row=int((3957500.0 - y) // 250),
                            col=int((x - 426500.0) // 250), tier="candidate", kind="rough", seen=r["seen"],
                            grows={"tree": "tree mushroom", "sapro": "saprotroph", "unsorted": "not sorted"}[r["grow"]]))
    W.sim.finds = lambda: allrecs
    W.setup()
    kinds = {r["id"]: r for r in allrecs}
    # freeze the calendars: learned from the OLD finds, as in the tournament
    W.FINDS = W.load_finds(lambda r: r["kind"] == "precise" and r["seen"])
    W.calendar(); W.calendar_loyo()
    return W, V, kinds


def when():
    W, V, kinds = when_setup()
    pub = old_table(_WT / "versions.csv")
    fo = {r["id"]: r for r in csv.DictReader(open(OL.HERE / "versions.csv")) if r["part"] == "when rounds" and r["outline"] == "all"}
    r5 = json.loads((_WT / "results/combine_r5.json").read_text())["rows"] if (_WT / "results/combine_r5.json").exists() else []
    cmb = json.loads((_WT / "results/combine.json").read_text())["B_when_test"] if (_WT / "results/combine.json").exists() else {}
    vs = [(v[0], rnd, v[1], v[3]) for rnd in sorted(V.ROUNDS) for v in V.ROUNDS[rnd]]
    for k, sp in {"forest only (🥈)": V.T({"add": [(["where"], 1)]}), "weather only (WHEN winner)": V.T({"add": [(["simple3"], 1)]}),
                  "forest x weather (first try)": V.T({"add": [(["where"], 1)], "mult": [(["simple3"], 0.0)]}),
                  "FINAL forest x weather": V.T({"add": [(["where"], 1)], "mult": [(["when_var", ("season", "first15")], 0.5)]})}.items():
        vs.append((k, "combined", k, sp))
    for v_ in ("temp+season+first15", "temp+first15", "season+first15", "first15"):
        for fl in (0.0, 0.3, 0.5, 0.7):
            vs.append((f"r5-{v_}-{fl}", 5, f"forest x ({fl} + {1 - fl:.1f} x {v_})", V.T({"add": [(["where"], 1)], "mult": [(["when_var", v_.split("+")], fl)]})))
    old_of = {**{k: p(v["effort"]["all"][0]) for k, v in cmb.items()},
              **{f"r5-{r['when']}-{r['floor']}": p(r["when_all"]) for r in r5}}
    scen = {"old data": lambda r: r["kind"] == "precise" and r["seen"],
            "new": lambda r: True,
            "new only": lambda r: not r["seen"]}
    res, rows = {}, []
    for sname, keep in scen.items():
        W.FINDS = W.load_finds(keep); W.SIDE_RAND = None
        F = W.FINDS
        print(f"WHEN {sname}: {len(F['sq'])} spots, busy {int(F['busy'].sum())} (2026 {int((F['busy'] & (F['year'] == 2026)).sum())})", flush=True)
        for vid, rnd, name, spec in vs:
            r, w, _ = W.evaluate(spec)
            ns = F["busy"] & (F["grows"] != "saprotroph")
            res.setdefault(vid, {})[sname] = dict(n=r["n_busy"], win=r["effort"]["all"], in_season=r["in_season"]["all"][0],
                                                  y2026=r["effort"]["test2026"][0], no_sapro=W.stat(w["effort"], ns)[0],
                                                  years=r["effort"]["years"], side=r["side"])
    for vid, rnd, name, spec in vs:
        a, b, n = (res[vid][s] for s in ("old data", "new", "new only"))
        rows.append(dict(test="WHEN", id=vid, round=rnd, name=name,
                         settings=json.dumps({k: [[list(x), y] for x, y in d.items()] for k, d in spec.items()}, separators=(",", ":")),
                         old_published=pub.get(vid, {}).get("effort_busy", old_of.get(vid, "")), old_data_ours15=p(a["win"][0]), old_range=rg(a["win"]),
                         new=p(b["win"][0]), new_range=rg(b["win"]), new_n=b["n"], new_2026=p(b["y2026"]), new_no_sapro=p(b["no_sapro"]),
                         new_in_season=p(b["in_season"]), new_only=p(n["win"][0]), new_only_range=rg(n["win"]), new_only_n=n["n"]))
    save(rows, "WHEN")
    (RES / "when.json").write_text(json.dumps(res, default=float))
    show(rows, calendar_out=True)


# ------------------------------------------------------------------ output
COLS = ["test", "id", "round", "name", "settings", "old_published", "old_data_ours15", "old_range", "new", "new_range", "new_n",
        "new_2026", "new_same_height", "new_tree_mushrooms", "new_no_sapro", "new_in_season", "new_only", "new_only_range", "new_only_n",
        "rank_old", "rank_new", "rank_new_only"]


def save(rows, test):
    f = HERE / "versions.csv"
    old = [r for r in (csv.DictReader(open(f)) if f.exists() else []) if r["test"] != test]
    for key, rk in (("old_data_ours15", "rank_old"), ("new", "rank_new"), ("new_only", "rank_new_only")):
        order = sorted([r for r in rows if r[key] != "" and not str(r["id"]).startswith(("calendar", "r1-cal", "r2-cal"))], key=lambda r: -float(r[key]))
        for i, r in enumerate(order): r[rk] = i + 1
    with open(f, "w", newline="") as fh:
        w = csv.DictWriter(fh, COLS, extrasaction="ignore"); w.writeheader(); w.writerows(old + rows)


def show(rows, calendar_out=False):
    rr = sorted(rows, key=lambda r: r.get("rank_new") or 999)
    for r in rr[:12] + [r for r in rr if r["id"] in ("tuned", "live", "r3-win-fair-weights", "fxw", "FINAL forest x weather")]:
        print(f"  {str(r.get('rank_new', '-')):>3} {r['id']:30s} published {r.get('old_published', ''):>3}  old data {r['old_data_ours15']:>3} ({r['old_range']})"
              f"  NEW {r['new']:>3} ({r['new_range']}, n {r['new_n']})  new only {r['new_only']:>3} ({r['new_only_range']}, n {r['new_only_n']})"
              f"  ranks old {r.get('rank_old', '-')} new {r.get('rank_new', '-')} new-only {r.get('rank_new_only', '-')}")


if __name__ == "__main__":
    {"where": where, "rough": rough, "when": when}[sys.argv[1]]()
