"""2026 simulation, Part C: test the simulated 2026 maps against the 2026 finds.

Find groups (never merged into one another): exact / exact + candidate / any_mushroom,
plus a side line: exact + candidate, tree mushrooms only (the lab's back-test KEEP list).
One event = finds on the same day within 1 km. 95% ranges: re-sampling the events 1,000 times.
Win rate: chance the find beats the comparison (50% = coin toss).

1. WHEN: score on the find day (find vs median random forest square), the mean of the 14 days before
   (win rate vs random forest squares over the same 14 days), and the same square on its day vs its own
   other days of the 2026 season (Jan-Apr, Sep-Nov).
2. WHERE: the find square's rank among all of the version's forest squares that day
   (median rank, share in the top 10% and top 25%).
3. RAIN RULE (LOI19, scoring.yaml mushroom_clock): first flush 18-20 days after the season's first 20 mm
   rain. For every Sep-Dec find (autumns 2022-2026): days between the first soaking rain since 1 Sep at its
   square (3-day rain >= 20 mm ending on a wet day, the map's own clock rule) and the find.
Out: experiments/sim-2026/results/tests.json (git-ignored; per-find rows) and results/summary.json
     (only group totals; safe to share). Prints the tables.
Run: site/pipeline/.venv/bin/python experiments/sim-2026/tests.py
"""
import json, sys
from collections import Counter
from datetime import date, timedelta

import numpy as np

from sim import (LAB, RESULTS, S, TIERS, all_versions, boot, boot_diff, events, finds, weather, weather_days, win)
from shroomy.score import factors as F
from shroomy.score.downscale import Interpolator

sys.path.insert(0, str(LAB / "experiments/02-backtest"))
KEEP = __import__("backtest").KEEP
SEASON26 = {1, 2, 3, 4, 9, 10, 11}
V = list(all_versions())
POOL = 3000


def load_maps():
    sq = np.load(RESULTS / "squares.npz")
    maps, dates = {}, None
    for v in V:
        parts = [np.load(RESULTS / f"days_{v}_2026-{m:02d}.npz") for m in range(1, 13)
                 if (RESULTS / f"days_{v}_2026-{m:02d}.npz").exists()]
        maps[v] = np.concatenate([p["score"] for p in parts])
        dates = [str(d) for p in parts for d in p["dates"]]
    return sq, maps, dates


def groups(recs):
    g = {name: [r for r in recs if r["tier"] in tiers] for name, tiers in TIERS.items()}
    # tree mushrooms only (saprotrophs left out, Real 29 Nov), and the saprotrophs on their own as a side line
    g["tree mushrooms (exact + candidate)"] = [r for r in g["exact + candidate"] if r["grows"] == "tree mushroom"]
    g["saprotrophs (exact + candidate)"] = [r for r in g["exact + candidate"] if r["grows"] == "saprotroph"]
    return g


def fmt(m):
    return f"{m[0] * 100:.0f}% ({m[1] * 100:.0f}-{m[2] * 100:.0f})"


def when_where(sq, maps, dates, ev):
    """Per version: per-event values for every test."""
    idx = {(r, c): i for i, (r, c) in enumerate(zip(sq["rows"], sq["cols"]))}
    rng = np.random.default_rng(14)
    out = {}
    season_days = [t for t, d in enumerate(dates) if int(d[5:7]) in SEASON26]
    for v in V:
        forest = np.nonzero(sq[f"forest_{v}"])[0]
        pool = rng.choice(forest, POOL, replace=False)
        M = maps[v]
        r = dict(inside=[], day=[], day_rand=[], win14=[], same_sq=[], rank=[])
        for e in ev:
            t = dates.index(e["date"]); i = idx[(e["row"], e["col"])]
            x = float(M[t, i])
            r["inside"].append(bool(sq[f"forest_{v}"][i]))
            r["day"].append(x)
            r["day_rand"].append(float(np.median(M[t, pool])))
            a = max(0, t - 14)
            mine = M[a:t, i].astype(float).mean() if t > a else np.nan
            rand = M[a:t][:, pool].astype(float).mean(axis=0) if t > a else None
            r["win14"].append(win(mine, rand) if t > a else np.nan)
            r["same_sq"].append(win(x, M[[u for u in season_days if u != t], i]) if int(e["date"][5:7]) in SEASON26 else np.nan)
            r["rank"].append(win(x, M[t, forest]))
        out[v] = r
    return out


def summarise(res):
    tab = {}
    base = res["live"]
    for v, r in res.items():
        row = {"inside_forest": int(sum(r["inside"])), "events": len(r["inside"]),
               "median_score_find_day": float(np.median(r["day"])), "median_score_random_forest": float(np.median(r["day_rand"]))}
        for k in ("win14", "same_sq", "rank"):
            a = np.asarray(r[k], float); b = np.asarray(base[k], float); ok = np.isfinite(a) & np.isfinite(b)
            row[k] = boot(a[ok]); row[k + "_n"] = int(ok.sum())
            row[k + "_vs_live"] = boot_diff(a[ok], b[ok]) if v != "live" else (0.0, 0.0, 0.0)
        rk = np.asarray(r["rank"])
        row["median_rank"] = float(np.median(rk))
        row["top10"] = float((rk >= 0.9).mean()); row["top25"] = float((rk >= 0.75).mean())
        ins = np.asarray(r["inside"])
        row["median_rank_inside"] = float(np.median(rk[ins])) if ins.any() else float("nan")
        # the same tests on the events inside this version's own forest only
        ins = np.asarray(r["inside"])
        row["inside"] = {k: boot(np.asarray(r[k], float)[ins & np.isfinite(np.asarray(r[k], float))]) for k in ("win14", "same_sq", "rank")}
        row["inside"]["median_score_find_day"] = float(np.median(np.asarray(r["day"])[ins])) if ins.any() else float("nan")
        row["inside"]["median_score_random_forest"] = float(np.median(np.asarray(r["day_rand"])[ins])) if ins.any() else float("nan")
        row["inside"]["top10"] = float((rk[ins] >= 0.9).mean()) if ins.any() else float("nan")
        row["inside"]["top25"] = float((rk[ins] >= 0.75).mean()) if ins.any() else float("nan")
        tab[v] = row
    return tab


# ------------------------------------------------------------------ rain rule
def first_soak(p, start_t, mm=20.0, window=3, wet=1.0):
    """Index of the first day >= start_t whose `window`-day rain (ending that day, on a wet day) is >= mm."""
    for t in range(start_t, p.shape[-1]):
        if p[t] >= wet and np.nansum(p[max(0, t - window + 1): t + 1]) >= mm:
            return t
    return None


def rain_rule(recs):
    """Per Sep-Dec find: days from the first soaking rain (since 1 Sep) at its square to the find."""
    have = weather_days()
    rows = []
    for y in (2022, 2023, 2024, 2025, 2026):
        end = min(date(y, 12, 31), max(date.fromisoformat(d) for d in have if d.startswith(str(y))))
        mine = [r for r in recs if r["year"] == y and r["month"] >= 9 and date.fromisoformat(r["date"]) <= end]
        if not mine: continue
        if y == 2022:   # the 2022-23 weather file starts 31 Aug 2022
            w = weather(date(2022, 8, 31), min(end, date(2022, 12, 31)))
        else:
            w = weather(date(y, 8, 31), end)
        xy = np.c_[[r["x"] for r in mine], [r["y"] for r in mine]]
        pc = Interpolator(np.c_[w["x"], w["y"]], xy)(w["precip"])             # finds x days
        d0 = [str(d) for d in w["dates"]].index(f"{y}-09-01")
        for k, r in enumerate(mine):
            s = first_soak(pc[k], d0)
            s1 = next((t for t in range(d0, pc.shape[1]) if pc[k, t] >= 20), None)   # one day >= 20 mm
            soak = date.fromisoformat(str(w["dates"][s])) if s is not None else None
            one = date.fromisoformat(str(w["dates"][s1])) if s1 is not None else None
            fd = date.fromisoformat(r["date"])
            rows.append(dict(id=r["id"], tier=r["tier"], genus=r["genus"], autumn=y, date=r["date"],
                             soak=str(soak) if soak else None, gap=(fd - soak).days if soak else None,
                             gap_1day=(fd - one).days if one else None))
    return rows


def rain_table(rows):
    def stats(rs, key="gap"):
        g = [r[key] for r in rs]
        no = sum(x is None for x in g); g = np.array([x for x in g if x is not None])
        return dict(n=len(rs), no_soak_yet=no, before_rain=int((g < 0).sum()), d0_17=int(((g >= 0) & (g < 18)).sum()),
                    d18_30=int(((g >= 18) & (g <= 30)).sum()), d31_plus=int((g > 30).sum()),
                    earliest_after=int(g[g >= 0].min()) if (g >= 0).any() else None,
                    median_gap=float(np.median(g)) if len(g) else None)
    out = {}
    for name, sel in (("2022-2025", lambda r: r["autumn"] <= 2025), ("2026", lambda r: r["autumn"] == 2026)):
        rs = [r for r in rows if sel(r)]
        out[name] = {"3-day 20 mm": stats(rs), "1 day 20 mm": stats(rs, "gap_1day")}
        out[name]["per_autumn"] = {}
        for y in sorted({r["autumn"] for r in rs}):
            ry = [r for r in rs if r["autumn"] == y]
            soaks = Counter(r["soak"] for r in ry if r["soak"])
            out[name]["per_autumn"][y] = dict(stats(ry), first_find=min(r["date"] for r in ry),
                                              usual_first_soak=soaks.most_common(1)[0][0] if soaks else None)
    return out


def main():
    sq, maps, dates = load_maps()
    last = dates[-1]
    all_recs = finds()
    recs26 = [r for r in all_recs if r["year"] == 2026 and r["date"] <= last]
    G = groups(recs26)
    out, per = {"last_day": last, "versions": V}, {}
    for name, rs in G.items():
        ev = events(rs)
        res = when_where(sq, maps, dates, ev)
        out[name] = dict(finds=len(rs), events=len(ev), table=summarise(res))
        per[name] = dict(events=[dict(date=e["date"], n=e["n"], ids=e["ids"]) for e in ev], values=res)
    # rain rule, every autumn 2022-2026 (2026 = the clean check)
    rain = {}
    for name, tiers in TIERS.items():
        rows = rain_rule([r for r in all_recs if r["tier"] in tiers])
        rain[name] = rain_table(rows); per[f"rain {name}"] = rows
    for name, grows in (("tree mushrooms (exact + candidate)", "tree mushroom"), ("saprotrophs (exact + candidate)", "saprotroph")):
        rows = rain_rule([r for r in all_recs if r["tier"] in ("exact", "candidate") and r["grows"] == grows])
        rain[name] = rain_table(rows)
    out["rain_rule"] = rain
    (RESULTS / "summary.json").write_text(json.dumps(out, indent=1, default=float))
    (RESULTS / "tests.json").write_text(json.dumps(per, indent=0, default=float))

    print(f"2026 finds up to {last}")
    for name in G:
        o = out[name]; print(f"\n=== {name}: {o['finds']} finds, {o['events']} events")
        print(f"{'version':7s} {'in forest':>9s} {'find-day score':>15s} {'14 days before':>20s} {'same square, other days':>26s} {'median rank':>11s} {'top10':>6s} {'top25':>6s}")
        for v, t in o["table"].items():
            star = lambda k: (f" {t[k + '_vs_live'][0] * 100:+.0f}{'*' if t[k + '_vs_live'][1] > 0 or t[k + '_vs_live'][2] < 0 else ''}" if v != "live" else "")
            print(f"{v:7s} {t['inside_forest']:4d}/{t['events']:<4d} {t['median_score_find_day']:5.0f} vs {t['median_score_random_forest']:3.0f}"
                  f"   {fmt(t['win14']):>14s}{star('win14'):5s} {fmt(t['same_sq']):>14s}{star('same_sq'):5s} n={t['same_sq_n']:<3d}"
                  f" {t['median_rank'] * 100:6.0f}%   {t['top10'] * 100:4.0f}%  {t['top25'] * 100:4.0f}%")
        print("  inside each version's own forest:")
        for v, t in o["table"].items():
            i = t["inside"]
            print(f"  {v:7s} n={t['inside_forest']:3d}  find day {i['median_score_find_day']:4.0f} vs {i['median_score_random_forest']:3.0f}"
                  f"  rank (win vs forest) {fmt(i['rank']):>14s}  14 days {fmt(i['win14']):>14s}  same square {fmt(i['same_sq']):>14s}"
                  f"  top10 {i['top10'] * 100:3.0f}%  top25 {i['top25'] * 100:3.0f}%")
    print("\n=== rain rule (days from first soaking rain since 1 Sep to each Sep-Dec find)")
    for name, r in rain.items():
        for per_name in ("2022-2025", "2026"):
            s = r[per_name]["3-day 20 mm"]; s1 = r[per_name]["1 day 20 mm"]
            print(f"{name:36s} {per_name}: n={s['n']:3d} no rain yet {s['no_soak_yet']:2d} before rain {s['before_rain']:2d}"
                  f" | 0-17 d {s['d0_17']:3d} | 18-30 d {s['d18_30']:3d} | 31+ d {s['d31_plus']:3d} | earliest {s['earliest_after']} | median {s['median_gap']}"
                  f"   [1-day rule: before {s1['before_rain']}, 0-17 {s1['d0_17']}, 18-30 {s1['d18_30']}, 31+ {s1['d31_plus']}, none {s1['no_soak_yet']}]")
    print("\nper autumn (exact + candidate):")
    for per_name in ("2022-2025", "2026"):
        for y, a in rain["exact + candidate"][per_name]["per_autumn"].items():
            print(f"  {y}: usual first soak {a['usual_first_soak']}, first find {a['first_find']}, n={a['n']}, before rain {a['before_rain']}, 0-17 d {a['d0_17']}, 18-30 d {a['d18_30']}, 31+ {a['d31_plus']}, earliest {a['earliest_after']}")


if __name__ == "__main__":
    main()
