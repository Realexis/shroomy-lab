"""Tournament of Maps: score any version of the map and run THE TEST on it (same test for every version).

A VERSION is a small dict of settings (see DEFAULT = the lab's "tuned" score). Only what differs from DEFAULT
is written down, so versions.csv stays short and any version can be rebuilt from its settings.

THE TEST (Real's brief, 29 Nov 2026): typical year inside the forest.
  - Finds of every year squeezed into ONE year: only place and date-in-year count.
  - Map: every day 1 Dec 2025 - 28 Nov 2026 scored with real weather, then averaged per MONTH (12 maps) and per
    TWO-WEEK window (26 maps; window k = day-of-year 14k .. 14k+13, the last one takes 31 Dec too).
  - Each find = a 25 m circle; its value = the best forest square the circle touches, in its month / window.
    It is ranked against 4,000 random forest circles measured the same way (cached by typical-forest/run.py).
    Win rate: 50% = coin toss. Top 10% = the find beats 90% of the random circles (chance 10%).
  - Months / windows with fewer than 5 finds (in the full set of that tier) are left out of everything.
  - Ranges: re-sampling outing DAYS 1,000 times (finds on one day are not independent).
  - Fair-fight splits: 2025-and-earlier (tuning) vs 2026 (held out); leave one year out; leave one area out.
Finds: exact (main, 65 spots) and exact + candidate (second check, 104), saprotrophs out, same day + same 250 m
square = one spot. Forest = the lab's 2018 forest. Everything here stays on this Mac except totals.
"""
import json, sys
from collections import defaultdict
from datetime import date
from functools import lru_cache
from pathlib import Path

import numpy as np

LAB = Path(__file__).resolve().parents[2]
HERE = LAB / "experiments/tournament"
RES = HERE / "results"
sys.path.insert(0, str(LAB / "experiments/sim-2026"))
from sim import S as LIVE_S, finds as all_finds                       # noqa: E402
from shroomy.score import factors as F                                # noqa: E402

X0, Y0, RESM, R = 426500.0, 3957500.0, 250.0, 25.0
SCORE_START, SCORE_END = date(2025, 12, 1), date(2026, 11, 28)
MONTHS = [12, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
LAPSE = LIVE_S["temperature"]["lapse_rate_c_per_km"]
SEASON_TABLE = LIVE_S["season_altitude"]
MIN_FINDS = 5
N_BOOT = 1000

# The lab's "tuned" score = the reference everyone plays against (site/scripts/lab-score.py "tuned").
DEFAULT = dict(
    weights=dict(rain_total=0.20, rain_pulse=0.15, temperature=0.25, soil_moisture=0.15, season_altitude=0.15, shade=0.20),
    temp=[1, 4, 10, 16],          # 7-day mean temperature trapezoid: 0 at 1, best 4-10, 0 at 16 C
    temp_days=7, frost_pen=0.1,   # frost day = daily min <= 0 C, -0.1 per frost day in the last 7
    temp_dec_jan=None,            # optional other band for December and January
    rain_days=30, rain_mm=[20, 80],
    pulse=[3, 7, 20, 10, 25],     # biggest 3-day rain 7-20 days ago: 0 below 10 mm, full at 25 mm
    soil=[20, 80],                # soil moisture percentile: 0 at 20th, full at 80th
    gate=False,                   # live's water gate (multiplies the score)
    tree_cover=[0.10, 0.60],      # extra layer (only used if it has a weight): 250 m tree cover ramp
    mixed=[0.0, 0.4],             # extra layer: share of NON-pine trees in the canopy, ramp
    rain_rule=[14, 22, 75],
    oak=[0.0, 0.3], other=[0.0, 0.3],
    not_calabrian=[0.0, 0.4], black_pine=[0.0, 0.5], golden_oak=[0.0, 0.3],   # Round 4    # Round 3: oak / other-broadleaf share of the canopy, ramp
    res50=False,                  # Round 3: tree layers from the 50 m tree map (weather stays 250 m)       # extra layer: days since the season's first soaking rain: 0 before 14, full 22-75
    season_table=None,            # optional other season x altitude table
    mult={},                      # layers that MULTIPLY the score: {layer: floor}; score x (floor + (1-floor) x f)
)
LIVE = dict(weights=dict(DEFAULT["weights"], shade=0.10), temp=[3, 8, 18, 24], gate=True)


def full(spec):
    out = json.loads(json.dumps(DEFAULT))
    for k, v in (spec or {}).items():
        if k == "weights": out["weights"] = dict(v)       # weights are always given in full
        else: out[k] = v
    return out


def short(spec):
    """Only the settings that differ from DEFAULT (what versions.csv stores)."""
    f, d = full(spec), DEFAULT
    return {k: v for k, v in f.items() if v != d[k]}


# ------------------------------------------------------------------ the cube (weather + fixed layers)
CUBE_PATH = RES / "cube.npz"      # the forest outline test sets this to its shared-ground cube (forest-outline/outline.py)


class Cube:
    def __init__(self):
        z = np.load(CUBE_PATH)
        self.z = {k: z[k] for k in z.files}
        self.dates = [str(d) for d in self.z["dates"]]
        self.d0 = self.dates.index(SCORE_START.isoformat())
        self.days = [date.fromisoformat(d) for d in self.dates[self.d0:]]
        self.n = len(self.z["rows"])
        self.month = np.array([d.month for d in self.days])
        self.doy = np.array([doy(d.month, d.day) for d in self.days])
        self.ords = np.array([d.toordinal() for d in self.days])
        self.ok = ~((self.z["burn_ord"][:, None] > 0) & (self.z["burn_ord"][:, None] < self.ords[None, :]))

    def interp(self, pts):                     # (points, days) -> (squares, days), the map's own interpolation
        v, w = self.z["verts"], self.z["wts"].astype("float32")
        return np.einsum("ijk,ij->ik", pts[v], w, optimize=True).astype("float32")

    @lru_cache(None)
    def P(self): return self.interp(self.z["precip_pt"])

    @lru_cache(None)
    def Pcum(self):
        p = self.P(); return np.concatenate([np.zeros((self.n, 1), "float64"), np.cumsum(p, axis=1, dtype="float64")], axis=1)

    @lru_cache(None)
    def TM(self): return self.interp(self.z["tmean0_pt"]) + (LAPSE * self.z["elev"] / 1000.0)[:, None]

    @lru_cache(None)
    def TN(self): return self.interp(self.z["tmin0_pt"]) + (LAPSE * self.z["elev"] / 1000.0)[:, None]


def doy(m, d):
    """day of the year in a non-leap year (29 Feb -> 28 Feb), 0-based"""
    return date(2026, m, min(d, 28) if m == 2 else d).timetuple().tm_yday - 1


def window_of(m, d):
    return min(doy(m, d) // 14, 25)


def wlabel(k):
    a = date.fromordinal(date(2026, 1, 1).toordinal() + 14 * k)
    return f"{a.day} {MON[a.month - 1]}"


# ------------------------------------------------------------------ layers (each: squares x score days, 0..1)
@lru_cache(None)
def L_rain_total(days, z, f):
    c = CUBE.Pcum(); t = np.arange(CUBE.d0, len(CUBE.dates))
    tot = c[:, t + 1] - c[:, t + 1 - days]
    return F.ramp(tot, z, f).astype("float32")


@lru_cache(None)
def L_rain_pulse(win, a, b, z, f):
    p = CUBE.z["precip_pt"].astype("float64")
    c = np.concatenate([np.zeros((p.shape[0], 1)), np.cumsum(p, axis=1)], axis=1)
    sums = c[:, win:] - c[:, :-win]                       # sums[:, e - win + 1] = rain of days e-win+1..e
    T = np.arange(CUBE.d0, len(CUBE.dates))
    best = np.full((p.shape[0], len(T)), -1.0)
    for ago in range(a, b - win + 2):
        e = T - ago
        best = np.maximum(best, sums[:, e - win + 1])
    return F.ramp(CUBE.interp(np.maximum(best, 0).astype("float32")), z, f).astype("float32")


@lru_cache(None)
def L_t7(days):
    tm, tn = CUBE.TM(), CUBE.TN()
    c = np.concatenate([np.zeros((CUBE.n, 1)), np.cumsum(tm, axis=1, dtype="float64")], axis=1)
    fr = np.concatenate([np.zeros((CUBE.n, 1)), np.cumsum(tn <= LIVE_S["temperature"]["frost_threshold_c"], axis=1)], axis=1)
    T = np.arange(CUBE.d0, len(CUBE.dates))
    return ((c[:, T + 1] - c[:, T + 1 - days]) / days).astype("float32"), (fr[:, T + 1] - fr[:, T + 1 - days]).astype("float32")


@lru_cache(None)
def L_temperature(band, days, pen, band_dj=None):
    t7, frost = L_t7(days)
    def one(b):
        return np.clip(F.trapezoid(t7, *b) - pen * frost, 0, 1).astype("float32")
    out = one(band)
    if band_dj:
        dj = np.isin(CUBE.month, [12, 1])
        out[:, dj] = one(band_dj)[:, dj]
    return out


@lru_cache(None)
def L_soil(z, f):
    return F.ramp(CUBE.interp(CUBE.z["soil_pct_pt"])[:, CUBE.d0:], z, f).astype("float32")


@lru_cache(None)
def L_season(table_json):
    tab = json.loads(table_json) if table_json else SEASON_TABLE
    out = np.zeros((CUBE.n, len(CUBE.days)), "float32")
    for m in range(1, 13):
        sel = CUBE.month == m
        out[:, sel] = F.season_factor(m, CUBE.z["band"], tab)[:, None]
    return out


@lru_cache(None)
def L_gate():
    """live's water gate, per square per day (recent_soak on the squares' own rain, 30 days, fade after 20)."""
    P = CUBE.P().astype("float64")
    c = np.concatenate([np.zeros((CUBE.n, 1)), np.cumsum(P, axis=1)], axis=1)
    s3 = np.zeros_like(P); s3[:, 2:] = c[:, 3:] - c[:, :-3]
    v = np.where(P >= LIVE_S["mushroom_clock"]["wet_day_mm"], s3, 0.0)
    T = np.arange(CUBE.d0, len(CUBE.dates))
    faded = np.zeros((CUBE.n, len(T)))
    for age in range(0, 31):
        wgt = 1.0 if age <= 20 else max(0.0, (30 - age) / 10)
        faded = np.maximum(faded, v[:, T - age] * wgt)
    return np.clip(faded / LIVE_S["water_gate"]["full_at_mm"], 0, 1).astype("float32")


@lru_cache(None)
def soak_age():
    """days since the season's FIRST soaking rain (3-day sum >= 20 mm ending on a wet day; season from 1 Sep), -1 = none yet"""
    P = CUBE.P().astype("float64")
    c = np.concatenate([np.zeros((CUBE.n, 1)), np.cumsum(P, axis=1)], axis=1)
    s3 = np.zeros_like(P); s3[:, 2:] = c[:, 3:] - c[:, :-3]
    soak = (s3 >= 20) & (P >= 1.0)
    dts = [date.fromisoformat(d) for d in CUBE.dates]
    out = np.full((CUBE.n, len(CUBE.days)), -1, "int32")
    first = np.full(CUBE.n, -1)
    for i, d in enumerate(dts):
        if d.month == 9 and d.day == 1: first[:] = -1                 # a new season starts
        new = (first < 0) & soak[:, i]; first[new] = i
        if i >= CUBE.d0:
            out[:, i - CUBE.d0] = np.where(first >= 0, i - first, -1)
    return out


@lru_cache(None)
def first_soak_age(mm):
    """weather tournament: days since the season's first soaking rain (3-day sum >= mm ending on a wet day; season
    from 1 Sep), per square per score day; -1 = none yet"""
    P = CUBE.P().astype("float64")
    c = np.concatenate([np.zeros((CUBE.n, 1)), np.cumsum(P, axis=1)], axis=1)
    s3 = np.zeros_like(P); s3[:, 2:] = c[:, 3:] - c[:, :-3]
    soak = (s3 >= mm) & (P >= 1.0)
    dts = [date.fromisoformat(d) for d in CUBE.dates]
    out = np.full((CUBE.n, len(CUBE.days)), -1, "int32"); first = np.full(CUBE.n, -1)
    for i, d in enumerate(dts):
        if d.month == 9 and d.day == 1: first[:] = -1
        new = (first < 0) & soak[:, i]; first[new] = i
        if i >= CUBE.d0: out[:, i - CUBE.d0] = np.where(first >= 0, i - first, -1)
    return out


@lru_cache(None)
def L_when3():
    """weather tournament WHEN winner: (temperature + season x altitude + first 15 mm autumn rain growing window) / 3"""
    age = first_soak_age(15).astype("float64")
    bump = np.where(age < 0, 0.0, np.minimum(np.clip((age - 7) / 7.0, 0, 1), np.clip(1 - (age - 75) / 30.0, 0, 1)))
    return ((L_temperature((1, 4, 10, 16), 7, 0.1) + L_season("") + bump) / 3).astype("float32")


@lru_cache(None)
def L_rain_rule(a, b, c):
    age = soak_age()
    up = F.ramp(age, a, b); down = np.where(age > c, np.clip(1 - (age - c) / 30.0, 0, 1), 1.0)
    return np.where(age < 0, 0, up * down).astype("float32")


def L_static(name, z=None, f=None):
    zz = CUBE.z
    if name == "shade": v = zz["shade"]
    elif name == "tree_cover": v = F.ramp(zz["tm_tree_cover"], z, f)
    elif name == "mixed":
        tc = zz["tm_pine"] + zz["tm_oak"] + zz["tm_other"]
        v = F.ramp(np.where(tc > 0, (zz["tm_oak"] + zz["tm_other"]) / np.maximum(tc, 1e-9), 0), z, f)
    elif name in ("oak", "other"):           # Round 3: share of the canopy that is oak / other broadleaf
        tc = zz["tm_pine"] + zz["tm_oak"] + zz["tm_other"]
        v = F.ramp(np.where(tc > 0, zz[f"tm_{name}"] / np.maximum(tc, 1e-9), 0), z, f)
    elif name in ("not_calabrian", "black_pine", "golden_oak"):   # Round 4: which pine / which oak
        tc = zz["tm_pine"] + zz["tm_oak"] + zz["tm_other"]
        sh = lambda b: np.where(tc > 0, zz[b] / np.maximum(tc, 1e-9), 0)
        x = {"not_calabrian": lambda: 1 - sh("tm_pine_calabrian"), "black_pine": lambda: sh("tm_pine_black"),
             "golden_oak": lambda: sh("tm_oak_golden")}[name]()
        v = F.ramp(np.where(tc > 0, x, 0), z, f)
    elif name in ("facing", "valley", "low_sun"): v = zz[name]
    elif name == "altitude": v = F.ramp(zz["elev"], z, f)
    elif name == "flat": v = np.zeros(CUBE.n)
    else: raise KeyError(name)
    return np.asarray(v, "float32")[:, None]


def layer(name, s):
    if name == "rain_total": return L_rain_total(s["rain_days"], *s["rain_mm"])
    if name == "rain_pulse": return L_rain_pulse(*s["pulse"])
    if name == "temperature":
        return L_temperature(tuple(s["temp"]), s["temp_days"], s["frost_pen"], tuple(s["temp_dec_jan"]) if s["temp_dec_jan"] else None)
    if name == "soil_moisture": return L_soil(*s["soil"])
    if name == "season_altitude": return L_season(json.dumps(s["season_table"]) if s["season_table"] else "")
    if name == "rain_rule": return L_rain_rule(*s["rain_rule"])
    if name == "when3": return L_when3()
    if name.startswith("whenvar:"):                # weather tournament Round 5: WHEN variants, e.g. "whenvar:temp+first15"
        age = first_soak_age(15).astype("float64")
        bump = np.where(age < 0, 0.0, np.minimum(np.clip((age - 7) / 7.0, 0, 1), np.clip(1 - (age - 75) / 30.0, 0, 1)))
        parts = {"temp": lambda: L_temperature((1, 4, 10, 16), 7, 0.1), "season": lambda: L_season(""), "first15": lambda: bump}
        ps = name.split(":")[1].split("+")
        return (sum(parts[p]() for p in ps) / len(ps)).astype("float32")
    if name in ("tree_cover", "mixed", "altitude", "oak", "other", "not_calabrian", "black_pine", "golden_oak"): return L_static(name, *s[name] if name in s else (None, None))
    return L_static(name)


def daily(spec):
    """The version's score for every square and every score day (squares x days, 0..100)."""
    s = full(spec)
    ws = {k: v for k, v in s["weights"].items() if v}
    tot = sum(ws.values()) or 1.0
    out = np.zeros((CUBE.n, len(CUBE.days)), "float32")
    for k, wk in ws.items():
        out += (wk / tot) * layer(k, s)
    out *= 100.0
    for k, floor in s["mult"].items():
        out *= floor + (1 - floor) * layer(k, s)
    if s["gate"]: out *= L_gate()
    out *= CUBE.ok
    return out


TREE_LAYERS = ("tree_cover", "mixed", "oak", "other")


def static50(spec, tm):
    """the tree layers' part of the score (0..100 scale, already weighted) for 50 m cells; tm = their tree values"""
    s = full(spec); ws = {k: v for k, v in s["weights"].items() if v}; tot = sum(ws.values())
    tc = tm["pine"] + tm["oak"] + tm["other"]
    sh = {k: np.where(tc > 0, tm[k] / np.maximum(tc, 1e-9), 0) for k in ("oak", "other")}
    f = {"tree_cover": lambda: F.ramp(tm["tree_cover"], *s["tree_cover"]),
         "mixed": lambda: F.ramp(sh["oak"] + sh["other"], *s["mixed"]),
         "oak": lambda: F.ramp(sh["oak"], *s["oak"]), "other": lambda: F.ramp(sh["other"], *s["other"])}
    out = np.zeros_like(tm["tree_cover"])
    for k in TREE_LAYERS:
        if k in ws: out = out + 100 * ws[k] / tot * f[k]()
    return out


def maps(spec):
    s = full(spec)
    if s["res50"]:                     # 250 m maps WITHOUT the tree layers (their weight still counts in the total)
        ws = dict(s["weights"]); tot = sum(v for v in ws.values() if v)
        rest = {k: (0.0 if k in TREE_LAYERS else v) for k, v in ws.items()}
        rt = sum(v for v in rest.values() if v)
        spec = {**s, "weights": rest, "res50": False}
        scale = rt / tot
    else: scale = 1.0
    d = daily(spec) * scale
    mi = np.array([MONTHS.index(m) for m in CUBE.month])
    wi = np.minimum(CUBE.doy // 14, 25)
    M = np.stack([d[:, mi == g].mean(axis=1) for g in range(12)])
    W = np.stack([d[:, wi == g].mean(axis=1) for g in range(26)])
    return {"month": M, "window": W}


# ------------------------------------------------------------------ finds and the random circles
def touched(x, y):
    r0, c0 = int((Y0 - y) // RESM), int((x - X0) // RESM)
    out = []
    for r in (r0 - 1, r0, r0 + 1):
        for c in (c0 - 1, c0, c0 + 1):
            cx0, cx1, cy1, cy0 = X0 + c * RESM, X0 + (c + 1) * RESM, Y0 - r * RESM, Y0 - (r + 1) * RESM
            dx = max(cx0 - x, 0, x - cx1); dy = max(cy0 - y, 0, y - cy1)
            if dx * dx + dy * dy <= R * R: out.append((r, c))
    return out


AREAS = None     # set by setup(): name -> (x, y) centre; each find goes to the nearest centre


class Test:
    """outline=None: the tournaments as they were (2018 forest). Forest outline test (experiments/forest-outline):
    outline = old / ours15 / ..., mode = "own" (finds and random circles inside that outline, as before),
    "same" / "same:<other>" (only finds inside BOTH this outline and old / <other>), "arena" (finds and random circles on the shared ground,
    the same for every outline; squares outside the outline score 0, as on the map where they are not shown)."""
    def __init__(self, outline=None, mode="own"):
        z = CUBE.z
        self.outline, self.mode = outline, mode
        self.grid = np.full((560, 901), -1, "int64"); self.grid[z["rows"], z["cols"]] = np.arange(CUBE.n)
        G = lambda v: (lambda g: (g.__setitem__((z["rows"], z["cols"]), v), g)[1])(np.zeros((560, 901), bool))
        self.zero = None
        if outline is None:
            self.fm = G(z["forest_2018"])
        else:
            partner = mode.split(":")[1] if mode.startswith("same:") else "old"     # "same:ours15" = inside old AND ours15
            self.om, self.oldm = G(z[f"ol_{outline}"]), G(z[f"ol_{partner}"])
            self.fm = G(z["ol_arena"]) if mode == "arena" else self.om
            self.zero = z[f"ol_{outline}"].astype("float32")
        if outline is None or (outline == "old" and mode != "arena"):
            rand = json.loads((LAB / "experiments/typical-forest/results/random_circles.json").read_text())["2018"]
            rx, ry = rand["x"], rand["y"]
        else:                                   # 4,000 random circles: a random square of the pool, a random point in it
            import zlib
            rng = np.random.default_rng(29 if mode == "arena" else zlib.crc32(outline.encode()))
            fr, fc = np.nonzero(self.fm)
            pick = rng.integers(0, len(fr), 4000)
            rx = (X0 + (fc[pick] + rng.random(4000)) * RESM).tolist(); ry = (Y0 - (fr[pick] + rng.random(4000)) * RESM).tolist()
        circ = [self.circle(x, y) for x, y in zip(rx, ry)]
        keep = [i for i, c in enumerate(circ) if c]
        self.rx, self.ry = [rx[i] for i in keep], [ry[i] for i in keep]
        rc = [circ[i] for i in keep]
        self.rc = self._pad(rc)
        self.r_band = np.array([self._band(x, y, c) for x, y, c in zip(self.rx, self.ry, rc)])
        self.r_elev = np.array([self._band(x, y, c, "elev") for x, y, c in zip(self.rx, self.ry, rc)])
        self.r_area = np.array([nearest_area(x, y) for x, y in zip(self.rx, self.ry)])
        # Round 4: how far each square is from a road or a track / footpath (experiments/sim-2026/access.py, OSM)
        if "d_access" in z: d = z["d_access"]
        else:
            q = np.load(LAB / "experiments/sim-2026/results/squares.npz"); a = np.load(LAB / "experiments/sim-2026/results/access_lines.npz")
            g = np.full((560, 901), -1); g[q["rows"], q["cols"]] = np.arange(len(q["rows"]))
            d = np.minimum(a["d_road"], a["d_path"])[g[CUBE.z["rows"], CUBE.z["cols"]]]
        CUBE.z["access"] = np.digitize(d, [100, 250, 500, 1000]).astype("int8")     # 0: <100 m ... 4: >1 km
        self.r_access = np.array([self._band(x, y, c, "access") for x, y, c in zip(self.rx, self.ry, rc)])
        self.sets = {}
        spots = sorted([r for r in all_finds() if r["tier"] in ("exact", "candidate") and r["grows"] != "saprotroph"],
                       key=lambda r: (r["tier"] != "exact", r["date"], r["id"]))
        for name, tiers in (("exact", ("exact",)), ("exact + candidate", ("exact", "candidate"))):
            seen, sel = set(), []
            for r in spots:
                if r["tier"] not in tiers: continue
                k = (r["date"], r["row"], r["col"])
                if k in seen: continue
                seen.add(k)
                c = self.circle(r["x"], r["y"])
                if c and mode.startswith("same"):                       # inside BOTH outlines
                    tt = [(a, b) for a, b in touched(r["x"], r["y"]) if 0 <= a < 559 and 0 <= b < 900]
                    if not (any(self.om[a, b] for a, b in tt) and any(self.oldm[a, b] for a, b in tt)): c = []
                if c: sel.append(dict(r, circ=c))
            self.sets[name] = self._prep(sel)

    def circle(self, x, y):
        return [int(self.grid[r, c]) for r, c in touched(x, y) if 0 <= r < 559 and 0 <= c < 900 and self.fm[r, c]]

    def _band(self, x, y, circ, what="band"):
        """altitude band (or height in m) of the circle's own square (centre square, else the first touched)"""
        g = self.grid[int((Y0 - y) // RESM), int((x - X0) // RESM)]
        v = CUBE.z[what][g if g in circ else circ[0]]
        return int(v) if what in ("band", "access") else float(v)

    def cells50(self, xs, ys):
        """50 m cells inside each 25 m circle whose 250 m square is 2018 forest: (parent index, row50, col50), 6 per circle"""
        P, RR, CC = [], [], []
        for x, y in zip(xs, ys):
            r0, c0 = int((Y0 - y) // 50), int((x - X0) // 50)
            cs = []
            for r in range(r0 - 1, r0 + 2):
                for c in range(c0 - 1, c0 + 2):
                    cx0, cx1, cy1, cy0 = X0 + c * 50, X0 + (c + 1) * 50, Y0 - r * 50, Y0 - (r + 1) * 50
                    dx = max(cx0 - x, 0, x - cx1); dy = max(cy0 - y, 0, y - cy1)
                    if dx * dx + dy * dy < R * R and self.fm[r // 5, c // 5]: cs.append((int(self.grid[r // 5, c // 5]), r, c))
            if not cs:                                          # (the circle only grazes forest): its forest squares' centres
                cs = [(g, int(CUBE.z["rows"][g]) * 5 + 2, int(CUBE.z["cols"][g]) * 5 + 2) for g in self.circle(x, y)]
            cs = (cs * 6)[:6]
            P.append([a for a, _, _ in cs]); RR.append([b for _, b, _ in cs]); CC.append([c for _, _, c in cs])
        return np.array(P), np.array(RR), np.array(CC)

    @lru_cache(None)
    def trees50(self):
        """tree values at the 50 m cells of the random circles and of every find set (read once)"""
        import rasterio
        out = {"rand": self.cells50(self.rx, self.ry)}
        for k, Fs in self.sets.items(): out[k] = self.cells50(Fs["x"], Fs["y"])
        with rasterio.open(LAB / "experiments/tree-mix/results/treemix_50m.tif") as src:
            band = {d: i + 1 for i, d in enumerate(src.descriptions)}
            for b in ("tree_cover", "pine", "oak", "other"):
                a = np.nan_to_num(src.read(band[b]))
                for k in [k for k in out if "|" not in k]:
                    out[k + "|" + b] = a[out[k][1], out[k][2]]
        return out

    @staticmethod
    def _pad(circs):
        return np.array([(c * 4)[:4] for c in circs])            # repeat squares so max() over 4 is the same

    def _prep(self, sel):
        n = len(sel)
        F_ = dict(n=n, circ=self._pad([r["circ"] for r in sel]),
                  band=np.array([self._band(r["x"], r["y"], r["circ"]) for r in sel]),
                  elev=np.array([self._band(r["x"], r["y"], r["circ"], "elev") for r in sel]),
                  access=np.array([self._band(r["x"], r["y"], r["circ"], "access") for r in sel]),
                  month=np.array([MONTHS.index(r["month"]) for r in sel]),
                  window=np.array([window_of(r["month"], int(r["date"][8:10])) for r in sel]),
                  year=np.array([r["year"] for r in sel]), day=np.array([r["date"] for r in sel]),
                  tier=np.array([r["tier"] for r in sel]), grows=np.array([r["grows"] for r in sel]),
                  x=np.array([r["x"] for r in sel]), y=np.array([r["y"] for r in sel]),
                  ids=[r["id"] for r in sel])
        F_["area"] = np.array([nearest_area(x, y) for x, y in zip(F_["x"], F_["y"])])
        for g, k in (("month", 12), ("window", 26)):
            cnt = np.bincount(F_[g], minlength=k)
            F_[f"ok_{g}"] = cnt[F_[g]] >= MIN_FINDS              # month / window has 5+ finds in this tier
        # cluster bootstrap by outing day: weights (N_BOOT x n)
        ud, inv = np.unique(F_["day"], return_inverse=True)
        rng = np.random.default_rng(7)
        draws = rng.integers(0, len(ud), (N_BOOT, len(ud)))
        cnt = np.zeros((N_BOOT, len(ud)))
        np.add.at(cnt, (np.repeat(np.arange(N_BOOT), len(ud)), draws.ravel()), 1)
        F_["bootw"] = cnt[:, inv]
        return F_

    # ------------------------------------------------------------ one version, one tier, one grouping
    def wins(self, M, Fs, g, s50=None):
        """per find: win vs all random circles; vs random circles at the same altitude band; at the same height
        (+-150 m); in the same area (nearest landmark). The last two came in Round 2 (lesson 5 of Round 1)."""
        Z = self.zero
        if s50 is None:
            if Z is not None: M = M * Z[None]                  # outside the outline: 0 (not on the map)
            RB = M[:, self.rc].max(axis=2)                     # groups x random circles
            fv = M[Fs[g][:, None], Fs["circ"]].max(axis=1)     # each find in its own group
        else:                                                  # 50 m: weather of the parent square + trees of the cell
            (rP, rS), (fP, fS) = s50
            zr, zf = (1, 1) if Z is None else (Z[rP][None], Z[fP])
            RB = ((M[:, rP] + rS[None]) * zr).max(axis=2)
            fv = ((M[Fs[g][:, None], fP] + fS) * zf).max(axis=1)
        out = {k: np.empty(Fs["n"]) for k in ("all", "band", "height", "area", "access")}
        for i in range(Fs["n"]):
            pool = RB[Fs[g][i]]
            for k, sel in (("all", slice(None)), ("band", self.r_band == Fs["band"][i]),
                           ("height", np.abs(self.r_elev - Fs["elev"][i]) <= 150), ("area", self.r_area == Fs["area"][i]),
                           ("access", self.r_access == Fs["access"][i])):
                p = pool[sel]
                out[k][i] = ((p < fv[i]).sum() + 0.5 * (p == fv[i]).sum()) / max(len(p), 1)
        return out


def stat(v, Fs, mask):
    """mean and 95% range (outing-day bootstrap) of v over the finds in mask"""
    v = np.asarray(v, float)
    if mask.sum() == 0: return [None, None, None]
    W = Fs["bootw"][:, mask]
    ok = W.sum(1) > 0
    bs = (W[ok] @ v[mask]) / W[ok].sum(1)
    return [float(v[mask].mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def evaluate(spec, ref_wins=None):
    """THE TEST for one version. Returns totals only (safe to save in versions.csv) + per-find wins (private)."""
    mp = maps(spec)
    out, private = {}, {}
    for tier, Fs in TEST.sets.items():
        for g in ("month", "window"):
            M = mp[g]
            s50 = None
            if full(spec)["res50"]:
                t5 = TEST.trees50()
                val = lambda k: static50(spec, {b: t5[f"{k}|{b}"] for b in ("tree_cover", "pine", "oak", "other")})
                s50 = ((t5["rand"][0], val("rand")), (t5[tier][0], val(tier)))
            ww = TEST.wins(M, Fs, g, s50)
            w, wa = ww["all"], ww["band"]
            ok = Fs[f"ok_{g}"]
            key = f"{tier}|{g}"
            private[key] = ww
            r = dict(n=int(ok.sum()), days=int(len(set(Fs["day"][ok]))), win=stat(w, Fs, ok),
                     top10=stat(w >= 0.9, Fs, ok), top25=stat(w >= 0.75, Fs, ok), same_alt=stat(wa, Fs, ok),
                     same_height=stat(ww["height"], Fs, ok), same_area=stat(ww["area"], Fs, ok),
                     same_access=stat(ww["access"], Fs, ok))
            r["train"] = stat(w, Fs, ok & (Fs["year"] <= 2025))[0]
            r["test2026"] = stat(w, Fs, ok & (Fs["year"] == 2026))
            r["n2026"] = int((ok & (Fs["year"] == 2026)).sum())
            labels = [MON[m - 1] for m in MONTHS] if g == "month" else [wlabel(k) for k in range(26)]
            r["groups"] = {labels[k]: dict(n=int(((Fs[g] == k) & ok).sum()), win=float(w[(Fs[g] == k) & ok].mean()))
                           for k in range(len(labels)) if ((Fs[g] == k) & ok).any()}
            r["years"] = {y: float(w[ok & yr].mean()) for y, yr in year_folds(Fs).items() if (ok & yr).any()}
            r["areas"] = {a: float(w[ok & (Fs["area"] == a)].mean()) for a in AREAS if (ok & (Fs["area"] == a)).any()}
            if ref_wins is not None:
                rw, rwa = ref_wins[key]["all"], ref_wins[key]["band"]
                r["vs_ref"] = stat(w - rw, Fs, ok)
                r["vs_ref_same_alt"] = stat(wa - rwa, Fs, ok)
                r["vs_ref_same_height"] = stat(ww["height"] - ref_wins[key]["height"], Fs, ok)
                r["vs_ref_same_area"] = stat(ww["area"] - ref_wins[key]["area"], Fs, ok)
                r["vs_ref_same_access"] = stat(ww["access"] - ref_wins[key]["access"], Fs, ok)
                r["vs_ref_2026"] = stat(w - rw, Fs, ok & (Fs["year"] == 2026))
                yrs = year_folds(Fs)
                r["folds_year"] = [int(sum(w[ok & m].mean() > rw[ok & m].mean() for m in yrs.values() if (ok & m).any())),
                                   int(sum((ok & m).any() for m in yrs.values()))]
                r["folds_area"] = [int(sum(w[ok & (Fs["area"] == a)].mean() > rw[ok & (Fs["area"] == a)].mean()
                                           for a in AREAS if (ok & (Fs["area"] == a)).any())),
                                   int(sum((ok & (Fs["area"] == a)).any() for a in AREAS))]
            out[key] = r
    return out, private


def year_folds(Fs):
    return {"2012-22": Fs["year"] <= 2022, "2023": Fs["year"] == 2023, "2024": Fs["year"] == 2024,
            "2025": Fs["year"] == 2025, "2026": Fs["year"] == 2026}


def nearest_area(x, y):
    return min(AREAS, key=lambda a: (AREAS[a][0] - x) ** 2 + (AREAS[a][1] - y) ** 2)


CUBE = TEST = None


def setup():
    global CUBE, TEST, AREAS
    if CUBE is None:
        CUBE = Cube()
        AREAS = json.loads((HERE / "areas.json").read_text())["centres"]
        AREAS = {k: tuple(v) for k, v in AREAS.items()}
        TEST = Test()
    return CUBE, TEST


_TESTS = {}


def use(outline, mode="own"):
    """forest outline test: switch THE TEST to an outline and a scoring mode (cached)"""
    global TEST
    if (outline, mode) not in _TESTS: _TESTS[(outline, mode)] = Test(outline, mode)
    TEST = _TESTS[(outline, mode)]
    return TEST
