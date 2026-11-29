"""Weather tournament ("WHEN"): score any weather-readiness version and run the WHEN test on it. Lab only.

The idea (Real, 29 Nov 2026): map = FOREST (where) x WEATHER READINESS (when). The forest part is fixed (the
tournament's 🥈, site/pipeline/shroomy/score/where.py). This file tests only the WHEN part.

DATA
  Weather: the map's own model (ECMWF IFS ~9 km, Open-Meteo archive), 128 points ~0.1 degree apart, every day
    31 Aug 2022 - 28 Nov 2026 except 1 May - 30 Jul 2023 (saved files, no new calls). Spread to 250 m squares with
    the map's own interpolation, so Troodos, Paphos, Akamas... each get their own rain and temperature.
  Finds: GPS finds (exact + candidate), ALL mushrooms (saprotrophs too: timing matters for all), real dates
    2022-2026. Same day + same 250 m square = one find spot.
  Effort: iNaturalist outings of the 261 Cyprus fungi recorders (any living thing; experiment 06, effort.json):
    one person + one day = one outing. Says when people were OUT, found mushrooms or not.
THE TEST
  Time unit = real two-week windows (window k of a year = day-of-year 14k .. 14k+13; the last takes 31 Dec).
  A window counts if it and the 60 days before it have weather.
  For each find spot: its square's readiness in its window (mean of the daily readiness) is ranked against the SAME
  square in every other window. 50% = coin toss, 100% = its window was the square's best.
    plain    : every window counts the same
    effort   : windows weighted by how many outings people made then (corrects for "finds follow when people go
               out": a window when many people were out but found nothing counts more)       <- MAIN
    in-season: only Oct-Apr windows (does it pick the good weeks INSIDE the season, not just winter vs summer?)
  MAIN SCORE: finds in BUSY windows (3+ find spots island-wide in that window).
  SIDE CHECK (light): island forest readiness (4,000 random forest squares) per window, ranked among all windows.
    Busy windows should rank high; EMPTY windows (no finds, but people out) should stay low.
  Fair fight: picks on 2025-and-earlier only; 2026 held out; ranges = re-sampling outing days.
Everything with find spots stays in results/ (git-ignored).
"""
import json, sys
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import numpy as np

LAB = Path(__file__).resolve().parents[2]
HERE = LAB / "experiments/weather-tournament"
RES = HERE / "results"; RES.mkdir(exist_ok=True)
sys.path.insert(0, str(LAB / "experiments/sim-2026"))
import sim                                                     # noqa: E402
from sim import S as LIVE_S                                    # noqa: E402
from shroomy import config                                     # noqa: E402
from shroomy.score import factors as F                         # noqa: E402
from shroomy.score import where as WH                          # noqa: E402
from shroomy.score.downscale import Interpolator               # noqa: E402

X0, Y0, RESM = 426500.0, 3957500.0, 250.0
D0, D1 = date(2022, 8, 31), date(2026, 11, 28)
LOOKBACK = 60
BUSY = 3
N_BOOT = 1000
LAPSE = LIVE_S["temperature"]["lapse_rate_c_per_km"]
INSEASON = {10, 11, 12, 1, 2, 3, 4}


def window_of(d):
    return d.year, min((date(2026, d.month, min(d.day, 28) if d.month == 2 else d.day).timetuple().tm_yday - 1) // 14, 25)


def wlabel(w):
    y, k = w; a = date(2026, 1, 1) + timedelta(days=14 * k)
    return f"{a.day} {a.strftime('%b')} {y}"


# ------------------------------------------------------------------ data (built once, cached in results/data.npz)
DATA_PATH = RES / "data.npz"      # the forest outline test sets its own (with 4,000 extra random squares on the shared ground)
EXTRA_RC = None                   # forest outline test: extra random squares [(row, col), ...] -> saved as arena_rc


def build():
    days = [D0 + timedelta(days=i) for i in range((D1 - D0).days + 1)]
    files = sim.WX_FILES
    ref = np.load(files[0])
    got = {}
    for f in files:
        p = np.load(f)
        for i, d in enumerate(p["dates"]):
            if str(d) not in got and np.isfinite(p["precip"][:, i]).all(): got[str(d)] = (f, i)
    have = np.array([d.isoformat() in got for d in days])
    arr = {k: np.full((len(ref["x"]), len(days)), np.nan, "float32") for k in ("precip", "tmean", "tmin", "soil")}
    cache = {}
    for j, d in enumerate(days):
        if not have[j]: continue
        f, i = got[d.isoformat()]
        p = cache.setdefault(f, np.load(f))
        for k in arr: arr[k][:, j] = p[k][:, i]
    # soil percentile at the points (as the map: vs the nearest climatology point)
    from scipy.spatial import cKDTree
    clim = dict(np.load(config.PROCESSED / "weather" / "soil_climatology.npz"))
    _, nn = cKDTree(np.c_[clim["x"], clim["y"]]).query(np.c_[ref["x"], ref["y"]])
    sp = np.full_like(arr["soil"], np.nan)
    for j in np.nonzero(have)[0]:
        q = F.percentile_in(arr["soil"][:, j], clim["sorted_values"][nn]); sp[:, j] = np.nan_to_num(q, nan=np.nanmedian(q))
    # squares: every find spot's square + 4,000 random forest squares (the tournament's random circles' centres)
    recs = [r for r in sim.finds() if r["tier"] in ("exact", "candidate") and date.fromisoformat(r["date"]) >= D0]
    hab = sim.load_hab(sim.FOREST_LAB)
    rand = json.loads((LAB / "experiments/typical-forest/results/random_circles.json").read_text())["2018"]
    rr = [(int((Y0 - y) // RESM), int((x - X0) // RESM)) for x, y in zip(rand["x"], rand["y"])]
    sq = sorted({(r["row"], r["col"]) for r in recs} | set(rr) | set(map(tuple, EXTRA_RC or [])))
    rows, cols = np.array([a for a, _ in sq]), np.array([b for _, b in sq])
    elev0 = F.to_sea_level  # noqa
    tm0 = F.to_sea_level(arr["tmean"], ref["elev_om"][:, None], LAPSE)
    tn0 = F.to_sea_level(arr["tmin"], ref["elev_om"][:, None], LAPSE)
    interp = Interpolator(np.c_[ref["x"], ref["y"]], np.c_[X0 + (cols + 0.5) * RESM, Y0 - (rows + 0.5) * RESM])
    elev = np.nan_to_num(hab["elevation_m"][rows, cols])
    I = lambda a: interp(np.nan_to_num(a)).astype("float32")
    P, SP = I(arr["precip"]), I(sp)
    TM = I(tm0) + (LAPSE * elev / 1000)[:, None]; TN = I(tn0) + (LAPSE * elev / 1000)[:, None]
    for a in (P, SP, TM, TN): a[:, ~have] = np.nan
    # live's rain pulse: computed at the points, then spread (as the map does)
    pulse = np.full_like(arr["precip"], np.nan)
    pp = arr["precip"].astype("float64")
    for t in range(LOOKBACK, len(days)):
        if have[t - 20: t + 1].all(): pulse[:, t], _ = F.rain_pulse(pp, t, 3, 7, 20)
    PULSE = I(pulse); PULSE[:, ~np.isfinite(pulse[0])] = np.nan
    trees = WH.tree_layers(rows, cols)
    np.savez_compressed(DATA_PATH, **({"arena_rc": np.array(EXTRA_RC)} if EXTRA_RC else {}), rows=rows, cols=cols, rand_rc=np.array(rr), dates=np.array([d.isoformat() for d in days]),
                        have=have, P=P, SP=SP, TM=TM, TN=TN, PULSE=PULSE, elev=elev.astype("float32"),
                        band=hab["altitude_band"][rows, cols].astype("int8"), shade=np.nan_to_num(hab["shade_score"][rows, cols]).astype("float32"),
                        forest=sim.forest_mask(hab)[rows, cols], **{f"tr_{k}": v.astype("float32") for k, v in trees.items()})
    print(f"data: {len(rows):,} squares x {len(days)} days ({have.sum()} with weather)")


class Data:
    def __init__(self):
        z = np.load(DATA_PATH); self.z = {k: z[k] for k in z.files}
        self.days = [date.fromisoformat(d) for d in self.z["dates"]]
        self.n, self.D = self.z["P"].shape
        self.month = np.array([d.month for d in self.days])
        self.win = [window_of(d) for d in self.days]
        have = self.z["have"]
        # valid windows: every day of the window and the LOOKBACK days before it have weather
        ws = sorted(set(self.win))
        first = {w: min(i for i, x in enumerate(self.win) if x == w) for w in ws}
        self.windows = [w for w in ws if first[w] >= LOOKBACK and all(have[i] for i in range(first[w] - LOOKBACK, len(self.win)) if self.win[i] == w or i < first[w])]
        self.widx = {w: i for i, w in enumerate(self.windows)}
        self.day_w = np.array([self.widx.get(w, -1) for w in self.win])
        self.w_month = np.array([date(2026, 1, 1).replace(month=1).month for _ in self.windows])
        self.w_month = np.array([self.days[int(np.nonzero(self.day_w == i)[0][7])].month for i in range(len(self.windows))])
        sq = {(r, c): i for i, (r, c) in enumerate(zip(self.z["rows"], self.z["cols"]))}
        self.sq = sq
        self.rand = np.array([sq[tuple(rc)] for rc in self.z["rand_rc"]])


DATA = None


def setup():
    global DATA, FINDS, EFFORT
    if DATA is None:
        if not DATA_PATH.exists(): build()
        DATA = Data(); FINDS = load_finds(); EFFORT = load_effort()
    return DATA


# ------------------------------------------------------------------ finds and effort
def load_finds(keep=None):
    """keep(record) -> bool: forest outline test, only finds inside an outline (default: every find, as before)"""
    D = DATA
    recs = sorted([r for r in sim.finds() if r["tier"] in ("exact", "candidate")], key=lambda r: (r["tier"] != "exact", r["date"], r["id"]))
    seen, out = set(), []
    for r in recs:
        d = date.fromisoformat(r["date"])
        k = (r["date"], r["row"], r["col"])
        if k in seen or window_of(d) not in D.widx or (keep is not None and not keep(r)): continue
        seen.add(k); out.append(dict(sq=D.sq[(r["row"], r["col"])], w=D.widx[window_of(d)], year=r["year"], day=r["date"],
                                     tier=r["tier"], grows=r["grows"], forest=bool(D.z["forest"][D.sq[(r["row"], r["col"])]])))
    cnt = np.bincount([f["w"] for f in out], minlength=len(D.windows))
    for f in out: f["busy"] = cnt[f["w"]] >= BUSY
    F_ = {k: np.array([f[k] for f in out]) for k in out[0]}
    F_["count_per_window"] = cnt
    ud, inv = np.unique(F_["day"], return_inverse=True)
    rng = np.random.default_rng(11)
    draws = rng.integers(0, len(ud), (N_BOOT, len(ud)))
    c = np.zeros((N_BOOT, len(ud))); np.add.at(c, (np.repeat(np.arange(N_BOOT), len(ud)), draws.ravel()), 1)
    F_["bootw"] = c[:, inv]
    return F_


def load_effort():
    """outings (person + day) per window, of the 261 fungi recorders, anywhere in Cyprus"""
    e = json.load(open(LAB / "data/finds/raw/effort.json"))
    outs = {(x["u"], x["d"]) for x in e}
    eff = np.zeros(len(DATA.windows))
    for _, d in outs:
        w = window_of(date.fromisoformat(d))
        if w in DATA.widx: eff[DATA.widx[w]] += 1
    return eff


SIDE_RAND = None      # forest outline test: the side check's random squares (default DATA.rand, the 2018 forest)


def use(outline, grid_mask=None):
    """forest outline test: score only find spots whose 25 m circle touches the outline (grid_mask, 560 x 901), and
    take the side check's random squares from it. outline "all" = every find, as before."""
    global FINDS, SIDE_RAND
    setup()
    calendar.cache_clear(); calendar_loyo.cache_clear()          # the calendars are learned from the finds in use
    if outline == "all": FINDS, SIDE_RAND = load_finds(), None; return FINDS
    def keep(r):
        c0, r0 = int((r["x"] - X0) // RESM), int((Y0 - r["y"]) // RESM)
        for rr in (r0 - 1, r0, r0 + 1):
            for cc in (c0 - 1, c0, c0 + 1):
                cx0, cx1, cy1, cy0 = X0 + cc * RESM, X0 + (cc + 1) * RESM, Y0 - rr * RESM, Y0 - (rr + 1) * RESM
                dx = max(cx0 - r["x"], 0, r["x"] - cx1); dy = max(cy0 - r["y"], 0, r["y"] - cy1)
                if dx * dx + dy * dy <= 625 and grid_mask[rr, cc]: return True
        return False
    FINDS = load_finds(keep)
    if outline == "old": SIDE_RAND = None
    else:
        a = DATA.z["arena_rc"]
        SIDE_RAND = np.array([DATA.sq[(int(r), int(c))] for r, c in a if grid_mask[r, c]])
    return FINDS


# ------------------------------------------------------------------ readiness layers (squares x days, 0..1)
def roll(a, n):
    """sum of the last n days ending on each day (NaN if any day is missing)"""
    c = np.concatenate([np.zeros((a.shape[0], 1)), np.cumsum(np.nan_to_num(a, nan=0.0), axis=1, dtype="float64")], axis=1)
    m = np.concatenate([np.zeros((a.shape[0], 1)), np.cumsum(np.isnan(a), axis=1)], axis=1)
    out = np.full(a.shape, np.nan)
    out[:, n - 1:] = c[:, n:] - c[:, :-n]
    bad = np.zeros(a.shape, bool); bad[:, n - 1:] = (m[:, n:] - m[:, :-n]) > 0; bad[:, : n - 1] = True
    out[bad] = np.nan
    return out


@lru_cache(None)
def rain(n, z, f): return F.ramp(roll(DATA.z["P"], n), z, f)


@lru_cache(None)
def t_mean(n): return roll(DATA.z["TM"], n) / n


@lru_cache(None)
def frost(n): return roll((DATA.z["TN"] <= 0).astype("float32") * np.where(np.isnan(DATA.z["TN"]), np.nan, 1), n)


@lru_cache(None)
def temperature(band, n=7, pen=0.1):
    return np.clip(F.trapezoid(t_mean(n), *band) - pen * frost(n), 0, 1)


@lru_cache(None)
def soil(z, f): return F.ramp(DATA.z["SP"], z, f)


@lru_cache(None)
def pulse(z, f): return F.ramp(DATA.z["PULSE"], z, f)


@lru_cache(None)
def season_table():
    tab = LIVE_S["season_altitude"]
    out = np.zeros((DATA.n, DATA.D), "float32")
    for m in range(1, 13):
        out[:, DATA.month == m] = F.season_factor(m, DATA.z["band"], tab)[:, None]
    return out


@lru_cache(None)
def soak3():
    """3-day rain sums ending on a wet day (>= 1 mm) (the map's soaking-rain rule)"""
    s3 = roll(DATA.z["P"], 3)
    return np.where(DATA.z["P"] >= 1.0, s3, 0.0)


@lru_cache(None)
def first_soak_age(mm):
    """days since the season's FIRST soaking rain (3-day sum >= mm; season starts 1 Sep). -1: none yet / unknown"""
    s = soak3(); out = np.full((DATA.n, DATA.D), -1, "int32"); first = np.full(DATA.n, -1)
    for t, d in enumerate(DATA.days):
        if d.month == 9 and d.day == 1: first[:] = -1
        new = (first < 0) & (s[:, t] >= mm); first[new] = t
        out[:, t] = np.where(first >= 0, t - first, -1)
    return out


@lru_cache(None)
def last_soak_age(mm):
    """days since the most RECENT soaking rain (3-day sum >= mm). -1: none in the data yet"""
    s = soak3(); out = np.full((DATA.n, DATA.D), -1, "int32"); last = np.full(DATA.n, -1)
    for t in range(DATA.D):
        new = s[:, t] >= mm; last[new] = t
        out[:, t] = np.where(last >= 0, t - last, -1)
    return out


@lru_cache(None)
def last_wet_age(mm):
    P = DATA.z["P"]; out = np.zeros((DATA.n, DATA.D)); last = np.zeros(DATA.n)
    for t in range(DATA.D):
        wet = np.nan_to_num(P[:, t]) >= mm; last = np.where(wet, 0, last + 1); out[:, t] = last
    return out


def bump(age, wait, peak_to, fade):
    """growing window: 0 until `wait` days, full from wait+7 to peak_to, then fades to 0 over `fade` days"""
    a = age.astype("float64")
    up = np.clip((a - wait) / 7.0, 0, 1)
    down = np.clip(1 - (a - peak_to) / fade, 0, 1)
    return np.where(age < 0, 0.0, np.minimum(up, down))


# ------------------------------------------------------------------ versions
def daily(spec):
    """readiness 0..1 per square per day. spec = {"add": {layer: weight}, "mult": {layer: floor}} with layer specs
    as tuples, e.g. ("rain", 30, 20, 80)."""
    out, tot = 0.0, 0.0
    for lay, w in spec.get("add", {}).items():
        out = out + w * L(lay); tot += w
    out = out / tot if tot else np.ones((DATA.n, DATA.D))
    for lay, floor in spec.get("mult", {}).items():
        out = out * (floor + (1 - floor) * L(lay))
    return out


def L(lay):
    k, *a = lay
    if k == "rain": return rain(*a)
    if k == "temp": return temperature(tuple(a[0]), *a[1:])
    if k == "soil": return soil(*a)
    if k == "pulse": return pulse(*a)
    if k == "season": return season_table()
    if k == "shade": return np.broadcast_to(DATA.z["shade"][:, None], (DATA.n, DATA.D))
    if k == "first_soak": return bump(first_soak_age(a[0]), *a[1:])
    if k == "last_soak": return bump(last_soak_age(a[0]), *a[1:])
    if k == "first_soak_island":                  # Round 4: the same date for the whole island (no local weather)
        age = first_soak_age(a[0])[DATA.rand]
        med = np.round(np.median(np.where(age >= 0, age, np.nan), axis=0))
        med = np.where(np.isfinite(med), med, -1).astype("int32")
        return np.broadcast_to(bump(med[None, :], *a[1:]), (DATA.n, DATA.D))
    if k == "where":                              # the lab's WHERE (🥈): its temperature part moves with time
        W = config.load("scoring")["where"]
        ff = WH.forest_factors({kk: DATA.z[f"tr_{kk}"] for kk in ("tree_cover", "pine", "oak", "other")}, W)
        return WH.where_score(temperature((1, 4, 10, 16)), {kk: v[:, None] for kk, v in ff.items()}, W)
    if k == "simple3":                            # the WHEN winner: (temperature + season table + first 15 mm rain) / 3
        return (temperature((1, 4, 10, 16)) + season_table() + bump(first_soak_age(15), 7, 75, 30)) / 3
    if k == "when_var":                           # Round 5: WHEN variants for combining (a[0] = which parts)
        parts = {"temp": lambda: temperature((1, 4, 10, 16)), "season": season_table, "first15": lambda: bump(first_soak_age(15), 7, 75, 30)}
        return sum(parts[p]() for p in a[0]) / len(a[0])
    if k == "calendar": return calendar()
    if k == "calendar_loyo": return calendar_loyo()
    if k == "frostfree": return 1 - np.clip(frost(a[0]) / a[1], 0, 1)          # no frost days in the last n days
    if k == "dryspell":                                                         # days since the last wet day (>= mm)
        age = last_wet_age(a[0]); return np.clip(1 - (age - a[1]) / (a[2] - a[1]), 0, 1)
    if k == "mild": return F.trapezoid(t_mean(a[0]), *a[1])                       # mean temperature over n days
    if k == "gate":                               # live's water gate (biggest 3-day soak of the last 30 days, fading)
        s = soak3(); best = np.zeros((DATA.n, DATA.D))
        for age in range(31):
            wgt = 1.0 if age <= 20 else (30 - age) / 10
            sh = np.zeros_like(best); sh[:, age:] = s[:, : DATA.D - age]; best = np.maximum(best, sh * wgt)
        return np.clip(best / 20.0, 0, 1)
    raise KeyError(k)


@lru_cache(None)
def calendar():
    """the 'usual season' with no weather: share of 2025-and-earlier finds in each two-week slot of the year"""
    cnt = np.zeros(26)
    for w, y in zip(FINDS["w"], FINDS["year"]):
        if y <= 2025: cnt[DATA.windows[w][1]] += 1
    k = np.array([window_of(d)[1] for d in DATA.days])
    v = (cnt / cnt.max())[k]
    return np.broadcast_to(v[None, :], (DATA.n, DATA.D)).astype("float32")


@lru_cache(None)
def calendar_loyo():
    """the usual season learned from the OTHER years only (each year scored by a calendar that never saw it)"""
    k = np.array([window_of(d)[1] for d in DATA.days]); yr = np.array([d.year for d in DATA.days])
    out = np.zeros(DATA.D, "float32")
    for y in np.unique(yr):
        cnt = np.zeros(26)
        for w, fy in zip(FINDS["w"], FINDS["year"]):
            if fy != y: cnt[DATA.windows[w][1]] += 1
        out[yr == y] = (cnt / cnt.max())[k[yr == y]]
    return np.broadcast_to(out[None, :], (DATA.n, DATA.D))


def window_means(spec):
    d = daily(spec)
    R = np.full((DATA.n, len(DATA.windows)), np.nan)
    for i in range(len(DATA.windows)):
        R[:, i] = np.nanmean(d[:, DATA.day_w == i], axis=1)
    return R


# ------------------------------------------------------------------ the test
def wpct(x, pool, wts):
    ok = np.isfinite(pool)
    p, w = pool[ok], wts[ok]
    if w.sum() == 0: return np.nan
    return float(((p < x) * w).sum() + 0.5 * ((p == x) * w).sum()) / w.sum()


def stat(v, mask):
    v = np.asarray(v, float); m = mask & np.isfinite(v)
    if m.sum() == 0: return [None, None, None]
    W = FINDS["bootw"][:, m]; ok = W.sum(1) > 0
    bs = (W[ok] @ v[m]) / W[ok].sum(1)
    return [float(v[m].mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def evaluate(spec, ref=None):
    R = window_means(spec)
    Fs = FINDS; n = len(Fs["sq"])
    ones = np.ones(len(DATA.windows)); ins = np.isin(DATA.w_month, list(INSEASON)).astype(float)
    wins = {k: np.array([wpct(R[Fs["sq"][i], Fs["w"][i]], R[Fs["sq"][i]], wt) for i in range(n)])
            for k, wt in (("plain", ones), ("effort", EFFORT), ("in_season", ins * EFFORT))}
    busy = Fs["busy"]
    out = {}
    for k, w in wins.items():
        out[k] = dict(all=stat(w, busy), train=stat(w, busy & (Fs["year"] <= 2025))[0], test2026=stat(w, busy & (Fs["year"] == 2026)),
                      tree=stat(w, busy & (Fs["grows"] == "tree mushroom"))[0], sapro=stat(w, busy & (Fs["grows"] == "saprotroph"))[0],
                      forest=stat(w, busy & Fs["forest"])[0], every_find=stat(w, np.ones(n, bool))[0],
                      years={y: stat(w, busy & (Fs["year"] == y))[0] for y in (2022, 2023, 2024, 2025, 2026)})
        if ref is not None: out[k]["vs_ref"] = stat(w - ref[k], busy); out[k]["vs_ref_2026"] = stat(w - ref[k], busy & (Fs["year"] == 2026))
    out["n_busy"] = int(busy.sum()); out["n_all"] = n; out["n_busy_2026"] = int((busy & (Fs["year"] == 2026)).sum())
    # side check: island forest readiness per window, ranked among all windows
    isl = np.nanmean(R[DATA.rand if SIDE_RAND is None else SIDE_RAND], axis=0)
    rk = np.array([wpct(x, isl, ones) for x in isl])
    cnt = Fs["count_per_window"]
    empty = (cnt == 0) & (EFFORT >= 10)
    out["side"] = dict(busy=float(rk[cnt >= BUSY].mean()), empty=float(rk[empty].mean()), n_empty=int(empty.sum()),
                       empty_in_season=float(rk[empty & np.isin(DATA.w_month, list(INSEASON))].mean()) if (empty & np.isin(DATA.w_month, list(INSEASON))).any() else None,
                       summer=float(rk[np.isin(DATA.w_month, [6, 7, 8, 9])].mean()))
    return out, wins, R
