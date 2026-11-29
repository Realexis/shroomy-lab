# 2026 simulation (29 Nov 2026)

Add-on experiment: load the Cyprus Mushroom Finds export, score every day of 2026 in four versions,
test against the 2026 finds. Nothing else in the lab is changed. Report: `reports/SIM-2026-REPORT.md`.

Run (from the lab folder, in this order; each step takes seconds):
1. Copy `finds_for_lab.csv` from the Cyprus Mushroom Finds project (`data/export/`) into `data/finds/` (git-ignored).
2. `site/pipeline/.venv/bin/python experiments/sim-2026/load_finds.py`: snap finds to 250 m squares and 10 m tree pixels → `data/finds/finds_sim2026.json`.
3. `site/pipeline/.venv/bin/python experiments/sim-2026/fetch_topup.py`: weather after the last saved day, up to yesterday (Open-Meteo historical-forecast API, same caps and cache as the back-test).
4. `cd experiments/sim-2026 && ../../site/pipeline/.venv/bin/python tune.py`: pick settings on finds from 2025 and earlier only → `results/tune.json`.
5. `../../site/pipeline/.venv/bin/python simulate.py`: every day of 2026, 4 versions → `results/days_<version>_2026-MM.npz`.
6. `../../site/pipeline/.venv/bin/python tests.py`: when / where / rain-rule tests → `results/summary.json` (totals), `results/tests.json` (per find; private).
7. Viewer, **this Mac only**: `site/pipeline/.venv/bin/python experiments/sim-2026/viewer/make_data.py`, then
   `site/pipeline/.venv/bin/python experiments/sim-2026/viewer/serve.py` and open http://127.0.0.1:5191/.
   It shows exact find spots: **never publish it**. It is not part of the lab site build.

8. `../../site/pipeline/.venv/bin/python access.py`: does the cold preference follow walkers? (roads / paths /
   altitude-matched WHERE test, and where people record anything) → `results/access.json`.

The lab MAP's own score is switched with `site/scripts/lab-score.py old|tuned` (git tag `lab-score-old`).
This experiment pins the live settings in `sim.py`, so the switch never changes its results.

Shared code: `sim.py` (versions, weather series, one day's score, events, win rates).
Git-ignored: `weather/`, `results/`, `viewer/data/` and everything in `data/finds/`.
