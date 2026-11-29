# Forest outline: OLD 2018 forest map vs OUR tree map (29 Nov 2026)

**Main point: switch to OUR tree map, at 15% tree cover, any trees. Keep the recipe as it is.**
- Head-to-head (the same finds and the same random spots for both): **OURS 66% vs OLD 59%** for the 🥈 forest map,
  **+7 points**. Forest × weather: **65% vs 58%**.
- **How sure:** medium.
  - On the **2026 blind check** the gain is big and real: **+21** (range +4..+37).
  - On **2025-and-earlier finds** it's only **+2, probably luck**.
  - Most of the gain is in **Akamas and the west**.
- **The winning recipe does not change.** Forest × weather, mixed forest and "not Calabrian pine" stay on top on both
  outlines. The WHEN part (first autumn rain) is the same.

Lab only: **staging and live are unchanged**. You decide. Exact find spots stayed on this Mac; everything here is a
count or a total.

## Why we did this
- Until now, the **2018 forest map** decided which squares are "forest". That decides which finds count, what they're
  compared with, and what gets a score.
- Our 2025 tree map only coloured squares **inside** that old outline.
- The 2018 map has **9,999 squares** with under 15% trees in 2025. It also misses **7,004 squares** that have trees now.
  Picture: `experiments/forest-outline/visuals/outlines_troodos.png`.

## Side-by-side leaderboard
Head-to-head = finds and random spots on the shared ground (OLD or OURS 10%). A square outside the outline scores 0,
as on the map. Village = the 185 village-level finds (189 on the shared ground), never used for picking.

| | WHERE head-to-head OLD → OURS | WHERE 2026 OLD → OURS | WHEN (finds inside) OLD → OURS | village OLD → OURS |
|---|---|---|---|---|
| 🏆 **Forest × weather** | 58% → **65%** | 52% → **73%** | 80% → 80% | 62% → 64% |
| 🥇 Not Calabrian pine | 60% → **67%** | 51% → 71% | – | 63% → 65% |
| 🥈 Mixed forest | 59% → **66%** | 51% → 72% | 74% → 71% | 62% → 64% |
| Tuned (lab today) | 54% → 60% | 47% → 62% | 73% → 74% | 55% → 59% |
| Live | 49% → 57% | 45% → 62% | 66% → 68% | 49% → 55% |

- **Every recipe gains about +7** with OURS. So the outline matters as much as a recipe step.
- **Village finds:** +2, which **could be luck**.
- **WHEN** hardly changes: the weather score doesn't use the outline, only which finds count.

## Which outline wins, and how sure we are
- **Cut-off picked fairly** (2025-and-earlier finds only):
  - **15%** and 25% tie, so simpler wins: 15%, the cut-off already used in the tree-mix test.
  - 10% scores about the same (+8). 20% +6, 25% +5.
- **"No orchards" (drop squares where olive / carob / other trees lead) loses the gain** (+1).
  - The finds OURS adds sit mostly in "other trees" squares: 18 of 29.
  - These could be riverside plane and alder, or orchard edges. **We can't tell from here.**
- **OLD + OURS together** (Round 6) scores the same as OURS alone (67% vs 66%). A tie, so the simpler one wins.
- **What could be luck:**
  - The gain on older finds (+2).
  - The village gain (+2).
  - The tie between 15% and 25%.
- **What looks real:**
  - The 2026 gain (+21).
  - Akamas and the west (+39).
- **Weak spot:** the **Limassol hills lose a little (−11)**: some old squares with finds drop below 15% trees.
- **"Same finds" is not a fair test of outlines:** OLD looks better there (71% vs 65%). The finds are the same, but
  OLD's random spots include thin-tree squares, which are easy to beat. The head-to-head fixes this.

## Does the recipe change with OURS?
**No.** All rounds on both outlines, picked fairly:
- WHERE top 3 on every score: not Calabrian pine, black pine bonus, mixed forest.
- The fair re-pick on OURS gives tree cover a bit more weight (0.25 vs 0.10). It scores the same, so it's a tie.
- WHEN: temperature + season + first 15 mm autumn rain wins on all finds, OLD finds and OURS finds (79–80%, +5 vs
  tuned in every year).
- Combined: `100 × WHERE × (0.5 + 0.5 × WHEN)`. The strength re-pick is a tie, so 0.5 stays.

## Recommendation for staging
1. **Switch the forest outline to OUR tree map, 15% tree cover, any trees.**
   - That's 38,178 squares: 31,174 kept, 9,999 dropped, 7,004 new.
   - Keep the forest × weather recipe as it is.
2. **Before staging, look at the new squares** on the lab map, especially in Akamas (other trees: riverside or
   orchards?) and the Limassol hills.
3. **Re-run with the multi-year tree map** when it arrives. It's one setting (below). If it agrees, the case is
   stronger. If the gain shrinks to the older-finds level (+2), keep OLD.

## Re-run (one setting)
- Everything: `experiments/forest-outline/run_all.sh` (about 5 minutes).
- New tree map: make its 250 m summary (`experiments/tree-mix/summarise.py`), then
  `SHROOMY_TREEMAP=/path/to/it.tif experiments/forest-outline/run_all.sh`.
- Log: `experiments/forest-outline/LOG.md`.
- Totals: `versions.csv` (every version × outline × score) and `outlines.csv` (one row per outline).

Safety: **Conditions only. Never eat a wild mushroom based on this map, an app or an AI. Emergency 112 · Poison
Centre 1401.**
