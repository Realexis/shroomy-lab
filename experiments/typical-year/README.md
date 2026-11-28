# Typical-year test (28 Nov 2026)

Add-on experiment: nothing else in the lab is changed. Pools every year's finds into one year of
two-week windows and tests them on a simulated year of score maps. Report: `reports/TYPICAL-YEAR-REPORT.md`.

Run (from the lab folder, in this order; heavy steps one at a time):
1. `site/pipeline/.venv/bin/python experiments/typical-year/fetch_summer.py`: May–Aug weather (about 1,450 calls, cached, same caps as the back-test).
2. `site/pipeline/.venv/bin/python experiments/typical-year/simulate.py`: 24 window maps × 3 years × 2 scores (about 1 minute).
3. `site/pipeline/.venv/bin/python experiments/typical-year/test.py`: the test; prints the table and writes `results/test_<tag>.json`.
4. `site/pipeline/.venv/bin/python experiments/typical-year/export_web.py`: the lab map's "Typical year" button data (last year's weather only).

**Swap the forest layer** (e.g. the canopy-atlas tree map): build a habitat GeoTIFF with the same bands as
`site/data/processed/habitat_250m.tif`, then add `--forest=PATH --tag=canopy` to steps 2–4.
The 2018 results (`tag=forest2018`) stay as they are.

Kept on this Mac only (git-ignored): `weather/`, `results/*.npz`, `results/test_*.json`.
