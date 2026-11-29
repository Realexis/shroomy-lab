"""Privacy check for anything that goes online: no real find spot that could be exact may be in it.

Looks at every point in every text file under the given folder and fails if one lies within 30 m of a real
spot (make_public_finds.secret_points(): the lab's download, the finds project's proven + candidate spots,
the full map files; public coordinates are rounded to ~10 m).
  - JSON / GeoJSON: every Point / MultiPoint coordinate, every {lat, lon} pair, every [lon, lat] pair in a list.
    Polygon and line edges (score hexes, rain areas) are shapes, not spots, and are skipped.
  - Other text (js, html, css, csv): any two numbers written next to each other ("33.1234, 34.5678").
Map tiles (.pmtiles) and images are binary and are made from score / tree rasters, not from finds.
Usage: python3 -I experiments/01-past-finds/check_public.py site/web/dist     (exit 1 = stop, do not publish)
"""
import json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_public_finds import Grid, NEAR_M, secret_points  # noqa: E402

PAIR = re.compile(r"(-?\d{2}\.\d{3,})\s*[,;\s]\s*(-?\d{2}\.\d{3,})")
SHAPES = {"Polygon", "MultiPolygon", "LineString", "MultiLineString"}


def points(x):
    """Every point-like coordinate in parsed JSON, as (a, b)."""
    if isinstance(x, dict):
        if x.get("type") in SHAPES: return
        if isinstance(x.get("lat"), (int, float)) and isinstance(x.get("lon"), (int, float)): yield (x["lon"], x["lat"])
        for k, v in x.items():
            if k == "ring": continue                                  # hotspot zone outlines (shapes)
            yield from points(v)
    elif isinstance(x, list):
        if len(x) == 2 and all(isinstance(v, (int, float)) for v in x): yield tuple(x)
        else:
            for v in x: yield from points(v)


def main():
    root = Path(sys.argv[1])
    secrets = secret_points()
    if not secrets: sys.exit("no real spots found to check against (private files missing?) - stopping")
    g = Grid(secrets)
    hits, files, pairs = [], 0, 0
    for f in sorted(root.rglob("*")):
        suf = f.suffix.lower()
        if suf in (".json", ".geojson"):
            try: pts = list(points(json.loads(f.read_text())))
            except ValueError: pts = [tuple(map(float, m)) for m in PAIR.findall(f.read_text(errors="ignore"))]
        elif suf in (".js", ".mjs", ".html", ".css", ".txt", ".csv", ".map", ".svg"):
            pts = [tuple(map(float, m)) for m in PAIR.findall(f.read_text(errors="ignore"))]
        else: continue
        files += 1
        for a, b in pts:
            for lon, lat in ((a, b), (b, a)):
                if 32.0 < lon < 34.8 and 34.4 < lat < 35.8:
                    pairs += 1
                    if g.near((lon, lat), NEAR_M): hits.append((f.relative_to(root), lat, lon))
    print(f"checked {files} files, {pairs:,} points, against {len(secrets):,} real spots")
    if hits:
        for h in hits[:10]: print("  REAL SPOT:", *h)
        sys.exit(f"✗ {len(hits)} real find spots in {root} - do not publish")
    print("✓ no real find spot in these files")


if __name__ == "__main__":
    main()
