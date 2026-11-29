"""Shroomy Lab: switch the LAB map's score between "old" and "tuned" with one command. Lab only, never live.

  old   = the live settings: best 7-day temperature 8-18 C (0 at 3 and 24 C), water gate on, shade weight 0.10.
          (= git tag lab-score-old)
  tuned = picked on finds from 2025 and earlier only (experiments/sim-2026/tune.py, reports/SIM-2026-REPORT.md):
          best 4-10 C (0 at 1 and 16 C), no water gate, shade weight 0.20 (2x).

It edits the lab's own site/config/scoring.yaml (these lines only), then rebuilds the lab map data from the
SAVED weather run (no new weather calls): the 250 m squares and cards (web.build), the 50 m heat map
(lab-heat50.py) and the "new trees" squares (experiments/tree-mix/export_score_new.py).
Then publish by hand as usual:  PUBLISH_FINDS=1 bash publish.sh
Run (from the lab folder):  site/pipeline/.venv/bin/python site/scripts/lab-score.py tuned|old [--no-build]
"""
import re, subprocess, sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[2]
CFG = LAB / "site/config/scoring.yaml"
PY = str(LAB / "site/pipeline/.venv/bin/python")
SETTINGS = {
    "old": {"zero_at_c": 3, "best_from_c": 8, "best_to_c": 18, "zero_again_c": 24, "gate": "true", "shade": "0.10"},
    "tuned": {"zero_at_c": 1, "best_from_c": 4, "best_to_c": 10, "zero_again_c": 16, "gate": "false", "shade": "0.20"},
}
TAG = "  # LAB SCORE: set by site/scripts/lab-score.py"


def set_config(mode):
    s, v = CFG.read_text(), SETTINGS[mode]
    sub = lambda pat, new, text: re.subn(pat, new, text, count=1, flags=re.M)
    n_total = 0
    for k in ("zero_at_c", "best_from_c", "best_to_c", "zero_again_c"):
        s, n = sub(rf"^(    {k}: )\S+.*$", rf"\g<1>{v[k]}{TAG} ({mode})", s); n_total += n
    s, n = sub(r"^(    shade: )0\.\d+.*$", rf"\g<1>{v['shade']}{TAG} ({mode})", s); n_total += n
    # the water gate's "enabled" is the first "    enabled:" line after "  water_gate:"
    s, n = re.subn(r"(  water_gate:\n(?:.*\n)*?    enabled: )\S+.*", rf"\g<1>{v['gate']}{TAG} ({mode})", s, count=1); n_total += n
    assert n_total == 6, f"expected 6 lines to change, found {n_total}: check scoring.yaml"
    CFG.write_text(s)
    print(f"✓ scoring.yaml set to '{mode}':", v)
    # the card's help line names the temperature band: change only its numbers (English and Greek wording unchanged)
    for f, pat in ((LAB / "site/web/src/i18n/en.ts", r"(Best )\d+-\d+( °C\. No points at )\d+( °C or )\d+( °C)"),
                   (LAB / "site/web/src/i18n/el.ts", r"(Ιδανική: )\d+-\d+( °C\. Κανένας βαθμός στους )\d+( °C ή στους )\d+( °C)")):
        t, n = re.subn(pat, rf"\g<1>{v['best_from_c']}-{v['best_to_c']}\g<2>{v['zero_at_c']}\g<3>{v['zero_again_c']}\g<4>", f.read_text())
        assert n == 1, f"temperature help line not found in {f.name}"
        f.write_text(t)
    print("✓ card help text: best", f"{v['best_from_c']}-{v['best_to_c']} °C, no points at {v['zero_at_c']} or {v['zero_again_c']} °C")


def rebuild():
    run = sorted((LAB / "site/data/processed/weather").glob("run_*.npz"))[-1]
    print(f"rebuilding the lab map from {run.name} (saved weather, no new calls)")
    code = f"from pathlib import Path; from shroomy.export import web; web.build(Path({str(run)!r}))"
    subprocess.run([PY, "-c", code], cwd=LAB / "site/pipeline", check=True)
    subprocess.run([PY, "../scripts/lab-heat50.py"], cwd=LAB / "site/pipeline", check=True)
    subprocess.run([PY, "experiments/tree-mix/export_score_new.py"], cwd=LAB, check=True)
    print("✓ lab map data rebuilt. Publish with:  PUBLISH_FINDS=1 bash publish.sh")


if __name__ == "__main__":
    mode = next((a for a in sys.argv[1:] if a in SETTINGS), None)
    if not mode: raise SystemExit("say which: tuned or old")
    set_config(mode)
    if "--no-build" not in sys.argv: rebuild()
