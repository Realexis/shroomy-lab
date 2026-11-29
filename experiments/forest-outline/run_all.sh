#!/bin/zsh
# Forest outline test: re-run EVERYTHING (WHERE rounds + final, WHEN rounds, combined, picture). Lab only.
# One setting for a new tree map (e.g. the multi-year one): make its 250 m summary first
#   (experiments/tree-mix/summarise.py, same bands), then:
#     SHROOMY_TREEMAP=/path/to/its_250m.tif experiments/forest-outline/run_all.sh
# Results of another tree map are kept apart (file names get the map's name). About 5 minutes in all.
set -e
cd "$(dirname "$0")/../.."
PY=site/pipeline/.venv/bin/python
R=experiments/forest-outline/results; mkdir -p $R
T=${SHROOMY_TREEMAP:+_$(basename ${SHROOMY_TREEMAP%.*})}
$PY experiments/tournament/cube.py --arena                                          # shared-ground cube
$PY experiments/forest-outline/run_where.py round0  | tee $R/where_round0$T.log     # outlines, counts, cut-off pick
$PY experiments/forest-outline/run_where.py rounds   > $R/where_rounds$T.log         # Tournament of Maps rounds 0-4
$PY experiments/forest-outline/run_where.py final    > $R/where_final$T.log          # finalists + village finds
$PY experiments/forest-outline/run_where.py compare  | tee $R/where_compare$T.log    # paired OURS - OLD, head-to-head
$PY experiments/forest-outline/run_where.py round6   | tee $R/where_round6$T.log     # OLD or OURS together
$PY experiments/forest-outline/run_when.py rounds    > $R/when_rounds$T.log          # weather tournament rounds 0-4
$PY experiments/forest-outline/run_when.py combine   | tee $R/when_combine$T.log     # Round 5 + forest x weather
$PY experiments/forest-outline/table.py                                             # outlines.csv
$PY experiments/forest-outline/picture.py
echo "done: logs in $R, totals in experiments/forest-outline/versions.csv"
