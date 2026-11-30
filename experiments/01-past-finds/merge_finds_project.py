"""Job 1, step 3: add the "Cyprus Mushroom Finds" project's records to the lab map's Past finds layer.

Reads (both read-only, both private, never committed):
  - the lab's own records:      data/finds/finds.json                      (2,356, from fetch_finds.py + enrich_finds.py)
  - the finds project's file:   ../cyprus-mushroom-finds/data/finds.json   (972, lab format + extra fields)
Writes the FULL map file (exact spots) to site/data/web-private/finds_full.json: local only, served only by
the local dev server, never built into the site. Then make_public_finds.py writes the PUBLIC copy
site/web/public/data/finds.json (spots that could be exact moved up to 1 km). Both git-ignored; the public
copy reaches the phone copy only with PUBLISH_FINDS=1 in publish.sh, after Real's OK.

What it adds
  - (30 Nov 2026) reads the project's main table data/main.json when it exists: + 1,581 records from research papers,
    + records with no point (listed apart under "unplaced", never placed on the map).
  - New records (ids the lab does not have): museum specimens without GPS, GenBank DNA records, papers,
    Mushroom Observer, Wikimedia Commons, a few new iNaturalist records. Most have a village-level or
    rough point set by the finds project's place-name rules (never invented: see its NOTES.md, step 2).
  - Better labels on records both have: "likely exact" (no accuracy value but own point, step 7) and
    "photo checked: a mushroom" for records named only "Fungi" (step 12).
Every record gets these short extra keys for the map:
  lq    location: exact (within 500 m, the lab's rule) / likely (no accuracy value, own point, likely exact,
        not proven) / near (point within 5 km, e.g. a named village) / rough (worse than 5 km, or no accuracy
        value and not checked) / blurred (blurred on purpose by the source)
  kg    photo (photo observation) / specimen (museum, DNA, paper or other record)
  grow  tree / sapro / unsorted   (experiments/sim-2026/sim.py growth_group(): the lab's own genus lists)
  new   true = came from the finds project (not in the lab's own download)
  note, place, idc, pchk: the finds project's location note, place name as written, name confidence,
        photo-checked flag (only when present)
Photos: only reuse-licensed ones are linked (with credit), exactly as the lab's own rule; "all rights
reserved" photos stay link only. No photo file is copied.

Run after enrich_finds.py (which rewrites the map file):
  site/pipeline/.venv/bin/python experiments/01-past-finds/merge_finds_project.py
"""
import json, re, sys
from collections import Counter
from pathlib import Path

LAB = Path(__file__).resolve().parents[2]
PROJECT = LAB.parent / "cyprus-mushroom-finds"
sys.path.insert(0, str(LAB / "experiments/sim-2026"))
from sim import growth_group  # noqa: E402  (the lab's own tree-mushroom / saprotroph grouping)
sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_public_finds  # noqa: E402

KEEP = ["id", "name", "common", "date", "year", "month", "lat", "lon", "acc_m", "loc", "group", "kind",
        "source", "link", "observer", "licence", "photo", "has_photo", "district"]
FINE = {"genus", "subgenus", "section", "species", "subspecies", "variety", "form", "complex", "hybrid"}
GROW = {"tree mushroom": "tree", "saprotroph": "sapro", "not sorted": "unsorted"}
# The finds project's precision tag -> the map's location group ("lq")
LQ = {"exact": "exact", "likely_exact": "likely", "~1 km": "km1", "village": "village", "area": "area", "none": "none"}
SG = {"inaturalist": "inat", "gbif": "gbif", "genbank": "genbank", "papers": "paper", "mushroomobserver": "other", "wikimedia": "other"}


def lab_location(r):
    """The lab's own records (lichens and other fungi too): the same groups, from the source's accuracy."""
    if r["loc"] == "obscured": return "blurred"
    if r["loc"] == "good": return "exact"
    a = r["acc_m"]
    return "area" if a is None else "km1" if a <= 1000 else "village" if a <= 5000 else "area"


def plain_note(note):
    """The finds project's location note in plain words; None when the card already says the same."""
    m = re.match(r".+? -> GeoNames '(.+?)'(.*)", note)
    if m: return f"Dot = the named place ({m.group(1)}), not the exact spot" + (" (picked by the height the paper gives)" if "height" in m.group(2) else "")
    if "share exactly this point" in note: return "Several records share this exact point: it may be one pin for a whole outing"
    if "collecting site coordinates" in note: return "Dot = the collecting site given in the paper; the spot is somewhere at that site"
    if note.startswith(("only a region", "only the", "site gives only")): return note
    return None                      # accuracy / blurred / likely-exact notes: the card's location line says it


def genus(r):
    """Genus = first word of the name, only when the name is a genus or finer (not "Fungi", a family...)."""
    return r["name"].split()[0] if r["name"] and r.get("rank") in FINE else None


def main():
    lab = json.load(open(LAB / "data/finds/finds.json"))
    main_f = PROJECT / "data/main.json"                      # the finds project's main table (30 Nov 2026), else its 29 Nov build
    proj = json.load(open(main_f if main_f.exists() else PROJECT / "data/finds.json"))["records"]
    by_id = {r["id"]: r for r in proj}
    lab_ids = {r["id"] for r in lab["records"]}

    out, unplaced, log = [], [], Counter()
    for r in lab["records"] + [p for p in proj if p["id"] not in lab_ids]:
        extra = by_id.get(r["id"], {})
        is_new = r["id"] not in lab_ids
        rec = {k: r.get(k) for k in KEEP}
        if extra.get("test_group") == "any mushroom" and rec["group"] != "mushroom":
            rec["group"] = "mushroom"; log["relabelled: photo-checked mushroom"] += 1
        sub = extra.get("substrate") if extra.get("substrate") in ("wood", "ground") else None
        if "precision" in extra:
            rec["lq"] = "blurred" if extra["precision"] == "area" and r.get("obscured") else LQ[extra["precision"]]
        else:
            rec["lq"] = "likely" if extra.get("where_set") == "candidate" else lab_location(r)
        rec["kg"] = "photo" if r["kind"] in ("photo observation", "observation") else "specimen"
        rec["sg"] = SG.get(extra.get("source_tag") or ("inaturalist" if r["id"].startswith("inat:") else "gbif"), "other")
        rec["grow"] = (GROW.get(extra["growth"]) if extra.get("growth") else GROW[growth_group(genus(r), sub)]) if rec["group"] == "mushroom" else "unsorted"
        if is_new: rec["new"] = True
        note = plain_note(extra.get("location_note") or "")
        if note and rec["lq"] != "exact": rec["note"] = note
        for key, src in (("place", "place_as_written"), ("idc", "id_confidence"), ("alt", "altitude_m"), ("pg", "paper_page"), ("season", "season"),
                         ("hab", "habitat_note")):
            if extra.get(src): rec[key] = extra[src]
        if extra.get("host_plants"): rec["hosts"] = "; ".join(extra["host_plants"])
        if extra.get("test_group") == "any mushroom": rec["pchk"] = True
        if rec["lat"] is None or rec["lon"] is None:
            unplaced.append(rec); log["no point (listed apart)"] += 1; continue
        log[f"{'new' if is_new else 'lab'} · {rec['lq']}"] += 1
        out.append(rec)

    web = make_public_finds.FULL
    web.parent.mkdir(parents=True, exist_ok=True)
    json.dump(dict(fetched=lab["fetched"], privacy="FULL: exact find spots, local only", records=out, unplaced=unplaced),
              open(web, "w"), ensure_ascii=False, separators=(",", ":"))
    for k, v in sorted(log.items()): print(f"  {k}: {v}")
    print(f"  sources: {dict(Counter(o['sg'] for o in out + unplaced))}")
    print(f"✓ {len(out)} records on the map + {len(unplaced)} with no point -> {web.relative_to(LAB)} ({web.stat().st_size // 1024} kB, local only)")
    make_public_finds.main()


if __name__ == "__main__":
    main()
