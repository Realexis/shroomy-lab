"""Make the PUBLIC copy of the lab's finds files: exact find spots never leave this Mac.

Full versions (local only, git-ignored, served only by the local dev server, never built into the site):
  site/data/web-private/finds_full.json              (written by merge_finds_project.py)
  site/data/web-private/lab_year_finds_full.geojson  (moved here from public/ the first time this runs
                                                      after experiments/typical-year/export_web.py)
Public versions (what a build and the phone copy can carry):
  site/web/public/data/finds.json
  site/web/public/data/lab_year_finds.geojson

Rule (Real, 29 Nov 2026): a find spot that could be exact is MOVED before it goes public:
  - "could be exact" = exact (within 500 m) or likely exact, or any point the source says is within 1 km,
    or a point with no accuracy value (unless it is a named place from the finds project, or blurred by
    the source); plus any other record within 150 m of such a spot (same pin, rougher accuracy, or a
    'blurred' record that sits on a real spot).
  - Moved to a fixed point inside its 1 km grid square (square centre + a small fixed shift, at most ~0.9 km
    from the real spot). Every find in the same square lands on the same point, so averaging many moved
    finds cannot find the real spot. Drawn as a ring with a 1 km shaded area, never as a dot.
  - Its link, photo, record id, observer name, place text and exact day are dropped (month kept): each of
    those leads back to the original record, which shows the real spot.
Rings (named village, rough area) and spots the source already blurred stay as they are.

Run: python3 -I experiments/01-past-finds/make_public_finds.py      (merge_finds_project.py runs it too)
Check a built site: python3 -I experiments/01-past-finds/check_public.py site/web/dist
"""
import hashlib, json, math, shutil
from pathlib import Path

LAB = Path(__file__).resolve().parents[2]
PRIV = LAB / "site/data/web-private"
PUB = LAB / "site/web/public/data"
FULL, YEAR_FULL = PRIV / "finds_full.json", PRIV / "lab_year_finds_full.geojson"
OUT, YEAR_OUT = PUB / "finds.json", PUB / "lab_year_finds.geojson"
CELL_M, SHIFT_M = 1000, 250    # square size; largest shift from its centre (707 + 250 m < 1 km)
SAME_PIN_M = 150                # a rougher record this close to a could-be-exact spot is moved too
NEAR_M = 30                     # a public point this close to a real spot counts as that spot (4-decimal rounding ~ 10 m)
AVOID_M = 60                    # a moved point never lands this close to any real spot
KX, KY = 111320 * math.cos(math.radians(35)), 110540        # metres per degree around Cyprus
PRIVACY = "public: find spots that could be exact moved up to 1 km (make_public_finds.py)"


def metres(a, b):
    return math.hypot((a[0] - b[0]) * KX, (a[1] - b[1]) * KY)


class Grid:
    """Points bucketed by ~1 km for quick 'anything within N m?' checks."""
    def __init__(self, pts):
        self.b = {}
        for p in pts: self.b.setdefault(self.key(p), []).append(p)
    @staticmethod
    def key(p): return (int(p[0] * KX // 1000), int(p[1] * KY // 1000))
    def near(self, p, m):
        kx, ky = self.key(p)
        return any(metres(p, q) < m for dx in (-1, 0, 1) for dy in (-1, 0, 1) for q in self.b.get((kx + dx, ky + dy), ()))


def could_be_exact(r):
    if r["lq"] in ("exact", "likely"): return True
    if r["lq"] == "blurred" or r.get("place"): return False          # blurred by the source / a named place
    return r["acc_m"] is None or r["acc_m"] < CELL_M


def moved(lon, lat, avoid):
    """Fixed point in the 1 km square: centre + a shift from the square's number; never within 60 m of a real spot."""
    cx, cy = math.floor(lon * KX / CELL_M), math.floor(lat * KY / CELL_M)
    for salt in range(200):
        h = hashlib.sha256(f"{cx},{cy},{salt}".encode()).digest()
        a, d = h[0] / 255 * 2 * math.pi, h[1] / 255 * SHIFT_M
        p = (round(((cx + 0.5) * CELL_M + d * math.cos(a)) / KX, 4), round(((cy + 0.5) * CELL_M + d * math.sin(a)) / KY, 4))
        if not avoid.near(p, AVOID_M): return p
    raise SystemExit(f"no safe point for square {cx},{cy}")


def secret_points():
    """Every real spot that must not appear in a public file (also used by check_public.py)."""
    pts = []
    if FULL.exists():
        recs = json.load(open(FULL))["records"]
        hard = [(r["lon"], r["lat"]) for r in recs if could_be_exact(r)]
        g = Grid(hard)
        pts += hard + [(r["lon"], r["lat"]) for r in recs if r["lq"] != "blurred" and not r.get("place")
                       and g.near((r["lon"], r["lat"]), SAME_PIN_M)]          # a named place's point is not taken from a find
    if YEAR_FULL.exists():
        pts += [tuple(f["geometry"]["coordinates"]) for f in json.load(open(YEAR_FULL))["features"]]
    raw = LAB / "data/finds/finds.json"                               # the lab's own download
    if raw.exists():
        pts += [(r["lon"], r["lat"]) for r in json.load(open(raw))["records"]
                if r["loc"] != "obscured" and (r["acc_m"] is None or r["acc_m"] < CELL_M)]
    proj = LAB.parent / "cyprus-mushroom-finds/data/finds.json"       # the finds project (read-only)
    if proj.exists():
        pts += [(r["lon"], r["lat"]) for r in json.load(open(proj))["records"] if r.get("where_set") in ("proven", "candidate")]
    return list(set(pts))


def main():
    PRIV.mkdir(parents=True, exist_ok=True)
    # The typical-year export writes its full file into public/: move it to the private folder first.
    if YEAR_OUT.exists() and json.load(open(YEAR_OUT)).get("privacy") != PRIVACY:
        shutil.copyfile(YEAR_OUT, YEAR_FULL)
    secrets = secret_points()
    avoid = Grid(secrets)

    d = json.load(open(FULL))
    recs = d["records"]
    hard = Grid([(r["lon"], r["lat"]) for r in recs if could_be_exact(r)])
    out, n_moved = [], 0
    for r in recs:
        r = dict(r)
        # A named place (village centre from GeoNames, a paper's site) is not taken from any find, so it only moves when it
        # happens to sit right on a real spot; any other rougher record moves when it is within 150 m of one (same pin).
        pin = NEAR_M if r.get("place") else SAME_PIN_M
        if could_be_exact(r) or hard.near((r["lon"], r["lat"]), pin):
            r["lon"], r["lat"] = moved(r["lon"], r["lat"], avoid)
            r.update(id="", link=None, photo=None, has_photo=False, observer=None, acc_m=CELL_M, lq="blurred", moved=True,
                     date=f"{r['year']}-{r['month']:02d}" if r["year"] and r["month"] else None)
            for k in ("place", "note", "hab"): r.pop(k, None)
            n_moved += 1
        out.append(r)
    out.sort(key=lambda r: (r["lat"], r["lon"], r["name"] or "", r["date"] or ""))   # no tell-tale order
    json.dump(dict(fetched=d["fetched"], privacy=PRIVACY, records=out, unplaced=d.get("unplaced", [])),
              open(OUT, "w"), ensure_ascii=False, separators=(",", ":"))
    print(f"✓ public finds: {len(out)} records, {n_moved} moved up to 1 km -> {OUT.relative_to(LAB)}")

    if YEAR_FULL.exists():
        y = json.load(open(YEAR_FULL))
        feats = []
        for f in y["features"]:
            lon, lat = moved(*f["geometry"]["coordinates"], avoid)
            feats.append({"type": "Feature", "geometry": {"type": "Point", "coordinates": [lon, lat]},
                          "properties": {k: f["properties"][k] for k in ("w", "grp", "n") if k in f["properties"]}})
        feats.sort(key=lambda f: f["geometry"]["coordinates"])
        YEAR_OUT.write_text(json.dumps({"type": "FeatureCollection", "privacy": PRIVACY, "features": feats}, separators=(",", ":")))
        print(f"✓ public typical-year finds: {len(feats)} events moved up to 1 km -> {YEAR_OUT.relative_to(LAB)}")


if __name__ == "__main__":
    main()
