"""Re-score check, step 1: read the bigger finds database with the SAME filters as the tournaments. Private output.

In (read only, the finds project's export of 30 Nov 2026):
  ../cyprus-mushroom-finds/data/export/main_for_lab.json   records with a point; "where+when" = exact / likely exact
  ../cyprus-mushroom-finds/data/export/rings_for_lab.csv   village / area / ~1 km records with a day or month
  ../cyprus-mushroom-finds/data/export/finds_for_lab.csv   the precise rows with the tiers the lab always used
Same rules as before:
  precise  tier exact / candidate from finds_for_lab (exact = accuracy <= 250 m), "any mushroom" tier left out of
           the main set (it never was in), grows = the lab's own growth_group(genus, substrate), saprotrophs out of
           WHERE, in WHEN (as the weather tournament did)
  rough    typical-forest near_test rules: month known, accuracy known, radius = accuracy clamped to 1-5 km,
           same date + place + name = one record, saprotrophs out
  "seen"   = the record was in the data the tournaments used (finds_sim2026.json / finds_full.json "near")
Out (git-ignored): experiments/rescore/results/precise.json, rough.json, rough_new.json
Run: site/pipeline/.venv/bin/python experiments/rescore/finds_new.py
"""
import csv, json, sys
from collections import Counter
from pathlib import Path

from pyproj import Transformer

LAB = Path(__file__).resolve().parents[2]
SRC = LAB.parent / "cyprus-mushroom-finds/data/export"
RES = LAB / "experiments/rescore/results"; RES.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(LAB / "experiments/sim-2026"))
from sim import growth_group   # noqa: E402

X0, Y0, RESM = 426500.0, 3957500.0, 250.0
GROW_BACK = {"tree mushroom": "tree", "saprotroph": "sapro", "not sorted": "unsorted"}


def main():
    to = Transformer.from_crs("EPSG:4326", "EPSG:32636", always_xy=True)
    main_ = json.load(open(SRC / "main_for_lab.json"))["records"]
    tiers = {r["id"]: r["tier"] for r in csv.DictReader(open(SRC / "finds_for_lab.csv", newline=""))}
    old = {r["id"]: r for r in json.load(open(LAB / "data/finds/finds_sim2026.json"))["records"]}
    # ---- precise
    pre, why = [], Counter()
    for r in main_:
        if r["use"] != "where+when": continue
        t = tiers.get(r["id"], "any_mushroom" if r["test_group"] == "any mushroom" else None)
        if t is None: why["not in the precise export"] += 1; continue
        x, y = to.transform(r["lon"], r["lat"])
        grows = growth_group(r.get("name", "").split(" ")[0] if r.get("rank") in ("species", "genus") else "", r.get("substrate"))
        if r["id"] in old: grows = old[r["id"]]["grows"]          # exactly as the tournaments had it
        seen = r["id"] in old and old[r["id"]]["tier"] in ("exact", "candidate")
        pre.append(dict(id=r["id"], date=r["date"], year=r["year"], month=r["month"], x=x, y=y,
                        row=int((Y0 - y) // RESM), col=int((x - X0) // RESM), tier=t, grows=grows, seen=seen))
    print("precise (where+when):", len(pre), dict(Counter((p["tier"], p["seen"]) for p in pre)), dict(why))
    # ---- rough (village / area)
    old_near = {r["id"] for r in json.load(open(LAB / "site/data/web-private/finds_full.json"))["records"] if r.get("lq") == "near"}
    rough = []
    for r in csv.DictReader(open(SRC / "rings_for_lab.csv", newline="")):
        if not r["month"] or not r["accuracy_m"]: continue
        rough.append(dict(id=r["id"], lq="near", group="mushroom", month=int(r["month"]), year=int(r["year"]),
                          date=r["date"] if r["date_precision"] == "day" else None, date_precision=r["date_precision"],
                          lat=float(r["lat"]), lon=float(r["lon"]), acc_m=float(r["accuracy_m"]),
                          name=r["species"] or r["genus"] or "", grow=GROW_BACK[r["growth"]], place=r["place_as_written"],
                          seen=r["id"] in old_near))
    print("rough (rings):", len(rough), "seen before", sum(r["seen"] for r in rough), dict(Counter((r["grow"], r["seen"]) for r in rough)))
    (RES / "precise.json").write_text(json.dumps(pre))
    (RES / "rough.json").write_text(json.dumps({"records": rough}))
    (RES / "rough_new.json").write_text(json.dumps({"records": [r for r in rough if not r["seen"]]}))
    (RES / "rough_old.json").write_text(json.dumps({"records": [r for r in rough if r["seen"]]}))


if __name__ == "__main__":
    main()
