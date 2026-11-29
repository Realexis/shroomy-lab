# Forest outline test: OLD forest map vs OUR tree map (29 Nov 2026)

Lab only. Nothing on staging or live changed. Exact find spots stay in `results/` (git-ignored). Report:
`reports/FOREST-OUTLINE-REPORT.md`.

**Why:** every tournament so far used the 2018 Copernicus forest map to decide which squares are "forest". That
outline decides which finds count, which random spots they are compared with, and which squares get a score. Our
own 2025 tree map was only used for tree mix and tree cover inside the old outline.

## One setting
- `SHROOMY_FOREST` (outline) and `SHROOMY_TREEMAP` (the tree map's 250 m summary), in `outline.py`.
- Re-run everything with `experiments/forest-outline/run_all.sh` (about 5 minutes). For the multi-year tree map:
  make its 250 m summary with `experiments/tree-mix/summarise.py`, then
  `SHROOMY_TREEMAP=/path/to/it.tif experiments/forest-outline/run_all.sh`. Its results get their own file names.
- Code changes, defaults unchanged (the old tournaments re-run exactly as before):
  - `tournament/cube.py --arena`: cube on the shared ground, a mask per outline, distance to roads / paths for every square.
  - `tournament/harness.py`: `use(outline, mode)`; `Test(outline, mode)`; random circles drawn in the outline.
  - `weather-tournament/when.py`: `use(outline, mask)`; `DATA_PATH`, `EXTRA_RC` (4,000 random squares on the shared ground).
- Check: OLD reproduces the old numbers exactly (tuned 59%, 🥈 70% WHERE; tuned 75% WHEN on all finds).

## Outlines
- **OLD:** the 2018 forest (habitat file: open forest with a partner tree), as before.
- **OURS:** land, not a closed reserve, mean tree cover of the 250 m square ≥ 10 / 15 / 20 / 25%.
- **OURS "no orchards" (w):** the same, without squares where "other trees" (olive, carob, plane, fruit...) is the
  biggest group.
- **Shared ground** ("arena") = OLD or OURS 10%: 54,141 squares.

## Three scores (each find vs 4,000 random circles, 50% = coin toss)
- **own:** finds and random circles inside that outline (the tournaments as before). Answers "does the recipe change?".
- **same:** only finds inside BOTH outlines; random circles of the outline itself.
- **head-to-head:** the shared ground for both outlines, with the same finds and the same random circles. A square
  outside the outline scores 0, as on the map. **This decides the outline.** Paired difference OURS − OLD,
  re-sampling outing days.

## Round 0: outlines and the cut-off
Exact + candidate finds (saprotrophs out, as before); counts only. Head-to-head = the 🥈 mixed-forest recipe.

| outline | squares | finds inside (+ gained / − lost vs OLD) | village-level inside | WHEN spots inside | head-to-head | ≤2025 | 2026 |
|---|---|---|---|---|---|---|---|
| OLD | 41,173 | 104 | 185 | 163 | 59% | 62% | 51% |
| OURS 10% | 47,797 | 135 (+37 −6) | 189 | 229 | 67% | 63% | 76% |
| **OURS 15%** | 38,178 | 121 (+29 −12) | 187 | 203 | **66%** | 64% | 72% |
| OURS 20% | 31,738 | 109 (+23 −18) | 180 | 183 | 65% | 62% | 73% |
| OURS 25% | 27,050 | 100 (+18 −22) | 175 | 164 | 64% | 63% | 68% |
| OURS 15% no orchards | 33,616 | 101 (+11 −14) | 177 | 168 | 60% | 61% | 57% |

- **Pick:** fair, on 2025-and-earlier finds only (mean of tuned and 🥈, head-to-head).
  - 15% and 25% tie (62).
  - Simpler wins ties: 15%, the cut-off already used in the tree-mix test.
- **"No orchards" loses the gain.** The finds OURS adds sit mostly in "other trees" squares: 18 of the 29 that are
  only in OURS (11 pine). So we keep **any trees**.

## Rounds 1–4 (Tournament of Maps again, 51 versions × OLD / OURS × 3 scores) → `versions.csv`
- **The winning recipe does not change.** On every score, on both outlines, the top is the same:
  not Calabrian pine, black pine bonus, mixed forest (🥈).
  - OURS own: 🥇 70%, 🥈 68%, tuned 58%, live 51%.
  - OLD own: 72 / 70 / 59 / 50.
- **Fair picks redone on OURS** (2025-and-earlier):
  - Tree cover gets more weight: trees 0.25 + mixed 0.40, vs 0.10 + 0.40 on OLD. It scores the same as the 🥈
    (68% vs 68%; head-to-head 66 vs 66), so it's a tie and the 🥈 stays.
  - Temperature band 0–6 °C, vs 0–8 °C on OLD. Round 4's wide pick is identical.
- **Leave one area out on OURS** (picked without the area, then scored there): Akamas 51%, Limassol hills 31%.
  These are the same weak areas as before.
- **"Same finds" (84 finds) favours OLD:** 🥈 71% vs 65%.
  - The finds are the same, but the random spots are not. OLD's random spots include squares with thin trees in
    2025, which are easy to beat.
  - So "same finds" can't fairly compare outlines. The head-to-head can.

## Final + village-level finds (`where_final.json`)
| | OLD own | OURS own | OLD head-to-head | OURS head-to-head | village, head-to-head (189): OLD / OURS |
|---|---|---|---|---|---|
| 🥇 not Calabrian | 72% | 70% | 60% | 67% | 63% / 65% |
| 🥈 mixed forest | 70% | 68% | 59% | 66% | 62% / 64% |
| forest × weather | 68% | 67% | 58% | 65% | 62% / 64% |
| tuned | 59% | 58% | 54% | 60% | 55% / 59% |
| live | 50% | 51% | 49% | 57% | 49% / 55% |

## Paired head-to-head, OURS 15% − OLD (`where_compare.json`)
- 🥈: **+7 (−0..+14)**.
  - 2025 and earlier: **+2 (−5..+9), probably luck**.
  - 2026 (blind): **+21 (+4..+37)**.
  - Exact only: +2. Two-week windows: +6.
- Forest × weather +7, 🥇 +7, tuned +7, live +8: every recipe gains about the same.
- **Where the gain comes from:** by area (🥈), Akamas and west **+39**, Limassol hills **−11**, High Troodos 0,
  Paphos forest +1, East 0.
  - Years: 3 of 5 better (2012–22 −7, 2023 +7, 2024 −3, 2025 +7, 2026 +21).
- **Other cut-offs:**
  - 10%: +8 (2026 +25)
  - 20%: +6
  - 25%: +5
  - 15% no orchards: +1

## Round 6 (lesson: OURS gains in new squares and loses a little in dropped ones) → OLD or OURS 15% together
- 48,177 squares. Head-to-head 67%: +8 vs OLD (+2..+14), ≤2025 +3, 2026 +21.
- About the same as OURS 15% alone (66%). **A tie:** simpler wins, so OURS alone stays. It's one rule from one map,
  and it swaps when the new map comes.

## WHEN (weather tournament again) → `versions.csv` part "when rounds"
- The WHEN score does not use the outline. It only changes **which find spots count**, plus the side check's random
  squares.
- Busy spots: all 280, inside OLD 132, inside OURS 176.
- **The same winner everywhere:** temperature + season + first 15 mm rain.
  - 80% (all), 79% (OLD), 79% (OURS).
  - +5 vs tuned and 4/4 years on each.
- Fair 3-layer re-pick: on OLD and OURS finds, temperature + soil + season leads by under 1 point. That's a tie, so
  simple 3 (first rain) stays.
- No saprotrophs: 80 / 77 / 80. Side check: empty windows 33 / 38 / 36, summer 15 everywhere.

## Combined forest × weather (`run_when.py combine`)
- Round 5 re-pick (WHEN shape × strength):
  - Both outlines pick season + first rain at strength 0.3 (floor 0.7).
  - It's 0.2–0.4 points above 0.5, which is a tie, so 0.5 stays (as before).
- **WHEN:** forest × weather is 80% on all finds, 80% on OLD finds and 80% on OURS finds (tuned 75 / 73 / 74).
- **2026 WHEN:** 86% / 90% / 89%.
- **WHERE head-to-head:** OURS 65% vs OLD 58%. 2026: 73% vs 52%.
- **Village (head-to-head):** 64% vs 62% (+2, luck).
