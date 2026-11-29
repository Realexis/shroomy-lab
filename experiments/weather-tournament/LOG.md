# Weather tournament ("WHEN") 🌧️🍄: round-by-round log

Lab only. Nothing live. Map = FOREST (where) × WEATHER READINESS (when). This tournament picks the WHEN part.
Settings + totals of every version: `versions.csv`. Rebuild a round: `site/pipeline/.venv/bin/python experiments/weather-tournament/run.py <n>`.

## Step 0 (29 Nov 2026): the WHERE part
- The tournament's 🥈 "Mixed forest" is now the lab's WHERE: `site/pipeline/shroomy/score/where.py` + `where:` in
  `site/config/scoring.yaml` (temperature 0.25 + tree cover 0.10 + mixed forest 0.40). Tree data:
  `site/data/processed/trees_250m.tif` (from the 2025 tree map). Checked: same numbers as the tournament (69.9%).
- Old lab score tagged: **`lab-score-tuned`** (and the older `lab-score-old`).
- The lab MAP still shows tuned: a map with WHERE only would have no rain. It becomes WHERE × WHEN after this
  tournament (shown to Real first).

## The WHEN test (the same for every version)
- **Real dates**, not a typical year: weather 31 Aug 2022 – 28 Nov 2026 (gap May–Jul 2023), the map's 9 km model,
  spread to 250 m squares, so each area has its own rain and temperature.
- **Two-week windows.** A window counts if it and the 60 days before have weather (94 windows).
- **Finds:** GPS (exact + candidate), all mushrooms (saprotrophs too), same day + same square = one spot: 318 spots.
  **Main: the 280 spots in BUSY windows** (3+ spots island-wide; 35 windows). 2026 (held out): 106.
- **Score:** each spot's readiness in its window, ranked against the SAME square in every other window
  (50% = coin toss). **Main = effort-weighted**: windows weighted by iNaturalist outings of the 261 fungi
  recorders (when people were out at all), so "finds follow when people go out" is partly corrected.
  Also: plain (no weighting) and in-season (Oct–Apr only: the good weeks inside the season).
- **Side check (light):** island forest readiness per window, ranked among all windows: busy windows should be high,
  **empty windows** (no finds, 10+ outings; 29 windows) and summer should stay low.

## Round 0: baselines
| version | effort (main) | in-season | 2026 | vs tuned | side: busy / empty / summer |
|---|---|---|---|---|---|
| **Calendar only (no weather)** | **78%** | **70%** | 64% | +3 (−3..+8) | 70 / 32 / 26 |
| Tuned (lab, whole score) | 75% | 65% | **85%** | – | 72 / 33 / 15 |
| Season × altitude table | 73% | 63% | 70% | −1 | 69 / 35 / 19 |
| WHERE only (🥈) | 71% | 65% | 78% | −3 | 71 / 34 / 15 |
| Live (whole score) | 70% | 61% | 85% | −5 | 70 / 35 / 17 |
| Rain over 30 days | 68% | 61% | 84% | −7 | 68 / 37 / 23 |
| Rain rule (Loizides, first 20 mm) | 66% | 62% | 79% | −9 | 65 / 40 / 24 |

**First lessons:** the **calendar** (the usual season, no weather) is the bar to beat: 78%. But on **2026** (held out)
it drops to 64% while the weather scores reach 84–85%: 2026's season ran differently from 2023–25, and only weather
saw that. Summer stays dark for every weather score (15–23%).
