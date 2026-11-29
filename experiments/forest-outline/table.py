"""Forest outline test: outlines.csv = one row per outline (public totals: squares, finds inside as counts, scores).
Run after run_where.py round0 / compare / round6 and run_when.py rounds."""
import csv, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import outline as OL  # noqa: E402

R = OL.RES; T = OL.TAG
p = lambda x: "" if x is None else f"{100 * x:.0f}"
f = lambda v: f"{100 * v[0]:+.0f} ({100 * v[1]:+.0f}..{100 * v[2]:+.0f})"
r0 = json.loads((R / f"where_round0{T}.json").read_text()); cmp = json.loads((R / f"where_compare{T}.json").read_text())
c6 = json.loads((R / f"where_compare_old-ours15{T}.json").read_text()); wc = json.loads((R / f"when_rounds{T}.json").read_text())["counts"]
rows = []
for r in r0:
    ol = r["outline"]; m, t = r["mixed|arena"], r["tuned|arena"]
    d = (cmp.get(ol) or {}).get("mixed forest (🥈)", {}).get("exact + candidate|month")
    w = wc.get(ol, {})
    rows.append(dict(outline=ol, name=r["name"], squares=r["squares"], squares_also_old=r["squares_also_old"],
                     where_finds_exact=r["exact"], where_finds_ec=r["ec"], ec_gained_vs_old=r["ec_gained"], ec_lost_vs_old=r["ec_lost"],
                     village_finds_inside=r["village"], when_spots=w.get("spots", ""), when_spots_gained=w.get("gained", ""),
                     when_spots_lost=w.get("lost", ""), mixed_own=p(r["mixed|own"]["ec"]), mixed_head_to_head=p(m["ec"]),
                     mixed_h2h_train=p(m["train"]), mixed_h2h_2026=p(m["y2026"]), tuned_head_to_head=p(t["ec"]),
                     pick_score_train=p(r["pick_score"]), mixed_h2h_vs_old_paired=f(d["diff"]) if d else "",
                     vs_old_train=f(d["train"]) if d else "", vs_old_2026=f(d["y2026"]) if d else ""))
d = c6["old+ours15"]["mixed forest (🥈)"]["exact + candidate|month"]
rows.append(dict(outline="old+ours15", name="OLD or OURS 15% (Round 6)", squares=int(OL.mask("old+ours15").sum()),
                 mixed_head_to_head=p(d["ours"]), mixed_h2h_vs_old_paired=f(d["diff"]), vs_old_train=f(d["train"]), vs_old_2026=f(d["y2026"])))
with (OL.HERE / f"outlines{T}.csv").open("w", newline="") as fh:
    wr = csv.DictWriter(fh, list(rows[0].keys())); wr.writeheader(); wr.writerows(rows)
print("✓ outlines.csv")
