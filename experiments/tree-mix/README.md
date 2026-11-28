# Tree-mix test (29 Nov 2026)

Add-on experiment: the 2025 "Likely tree mix" 10 m map (canopy-atlas) as the forest layer instead of the
2018 Copernicus forest type. Nothing existing is replaced. Report: `reports/TREE-MIX-REPORT.md`.

Input (git-ignored, stays on this Mac): `data/tree_mix/**/shroomy_tree_mix_10m_2025.tif` (1.37 GB) + its README.

Run (from the lab folder; heavy steps one at a time):
1. `site/pipeline/.venv/bin/python experiments/tree-mix/summarise.py`: reads the big file once → `results/treemix_250m.tif`, `treemix_50m.tif`, `treemix_summary.json` (about 40 s).
2. `site/pipeline/.venv/bin/python experiments/tree-mix/make_habitat.py --min=0.15` (and `--min=0.25`): new habitat layers `results/habitat_250m_treemix15.tif` / `25.tif`, same bands as the lab one.
3. Back-test: `experiments/02-backtest/backtest.py --habitat=PATH --tag=treemix15` (also `--habitat=live --tag=rerun` and `--tag=rerun` for the old layers), then `compare_backtest.py`.
4. Typical year: `experiments/typical-year/simulate.py` and `test.py` with `--forest=PATH --tag=treemix15`, then `compare_year.py`.
5. `export_web.py`: the lab map's "Trees 50 m" picture → `site/web/public/data/lab_trees50.pmtiles` (11 MB, WebP tiles z11–13).

Small add-ons to existing scripts (defaults unchanged): `backtest.py` takes `--habitat=PATH` and `--tag=`, and saves
per-find results; `typical-year/test.py` saves per-find results.
