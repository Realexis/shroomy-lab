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

---

## Round 1: which weather signals know WHEN? (12 versions, single signals)
| version | effort (main) | in-season | 2026 | tree mushrooms | vs tuned |
|---|---|---|---|---|---|
| Calendar × rain over 60 days | 79% | 71% | 73% | 75 | +5 (calendar saw 2023–25: not fair, see Round 2) |
| First 10 / 15 mm autumn rain, then a growing window | 72% | 66% | 81–82% | 72–76 | −2..−3 |
| Temperature only | 72% | 66% | 78% | 66 | −3 |
| Soil moisture only | 69% | 60% | 76% | 63 | −6 |
| Rain over 14 / 60 days, rain burst | 62–66% | 56–59% | 77–81% | 57–61 | −8..−13 |
| Rain 2–5 weeks ago (last 20 mm) | 58% | 56% | 67% | 56 | −17 |
| First 30 mm autumn rain | 57% | 54% | 67% | 52 | −17 |
| No frost in the last 7 days | 59% | 60% | 80% | 59 | −15 |

**Lessons:** (1) Rain AMOUNT alone knows little about when. (2) The DATE of the first soaking rain of autumn (10–15 mm)
is the best rain signal, especially for tree mushrooms (72–76%). 30 mm is too strict. (3) "Rain 2–5 weeks ago" (any
rain, all season) is weak: it's the FIRST rain that starts the season. (4) Temperature alone is as good as the rain rule.

## Round 2: make the calendar fair; shape the growing window (10 versions)
- **Calendar learned only from OTHER years: 69%, and 50% on 2026** (coin toss). The Round 0 calendar had seen its own
  years. Fair calendar loses to tuned (75%): **the weather really adds something**.
- Wait after the first rain: 1 week 73% ≥ 2 weeks 72% > 3 weeks 69%. Season lasting 5 months after it: worse (65%).
- First rain + temperature, + soil, × temperature, tuned + first rain: 68–73% (none beat tuned).

**Lessons:** the usual season does not carry over between years (2026 came early); short wait (1–2 weeks) fits best;
the growing window should fade after ~2–3 months; simply adding the rule to tuned does not help.

## Round 3: fair weight picks (tune.py 3, 2025-and-earlier only) (7 versions)
Random search (250 mixes) and all 3-layer mixes. Best simple mix: **temperature + season × altitude + first 15 mm rain**
(equal weights).

| version | effort | in-season | 2026 | vs tuned | years |
|---|---|---|---|---|---|
| **Temperature + season + first autumn rain** | **80%** | **71%** | 86% | **+5 (+2..+7)** | 4/4 |
| Fair weight mix (temp, soil, season, first rain) | 79% | 71% | 86% | +5 | 4/4 |
| Simple 3 + rain 30 days | 79% | 70% | 88% | +4 | 4/4 |
| Simple 3 × cold-snap stopper | 79% | 70% | 90% | +4 | 4/4 |
| Simple 3 × dry-spell stopper | 79% | 71% | 86% | +5 | 4/4 |
| Season + first rain (2 layers) | 77% | 68% | 81% | +3 | 2/4 |

**Lessons:** three simple parts beat tuned in every year. Dry-spell and frost stoppers, rain amount: no real gain on
the main score (frost: a little on 2026). Season × altitude, which HURT the WHERE map, HELPS here: it is a WHEN signal.

## Round 4: local weather and sensitivity (6 versions)
| version | effort | in-season | 2026 |
|---|---|---|---|
| Simple 3 (reference) | 80% | 71% | 86% |
| **One first-rain date for the whole island** | **76%** | **66%** | **81%** |
| first 10 mm / 20 mm | 79% / 78% | 70% / 69% | 86% / 85% |
| wait 2 weeks | 79% | 70% | 86% |
| live's warmer band | 78% | 69% | 86% |
| + rain 30 days × frost | 77% | 69% | 91% |

**Lessons:** **local weather matters** (one island date: −4, −5 in-season, −5 on 2026). The rule is not fragile (10–20
mm, 1–2 weeks all fine). Lessons now small: stop the WHEN rounds.

## Step 2 + Round 5: FOREST × WEATHER
First try 100 × WHERE × WHEN3: timing 80%, but WHERE dropped to 66% (forest only 70%): WHEN's altitude/temperature
parts pull against the forest within a month. Round 5 (`combine_r5.py`, picked on 2025-and-earlier, both tests):
WHEN shape × strength. Flat top; chosen: **map = 100 × WHERE × (0.5 + 0.5 × WHEN)**, WHEN = (season × altitude +
first 15 mm rain window) / 2 (temperature is already in WHERE). Tied for best (train 70.8 vs 70.9 at strength 0.3);
0.5 keeps the weather visible on the map.

| | WHERE test (104) | exact (65) | village (185, never seen) | 2026 where | WHEN test | in-season | 2026 when | empty / summer |
|---|---|---|---|---|---|---|---|---|
| **FINAL forest × weather** | **68%** | 68% | **72%** | 79% | **80%** | 71% | 86% | 32 / 15 |
| forest only (🥈) | 70% | 70% | 71% | 78% | 71% | 65% | 78% | 34 / 15 |
| weather only (WHEN3) | – | – | – | – | 80% | 71% | 86% | 33 / 15 |
| tuned | 59% | 58% | 57% | 66% | 75% | 65% | 85% | 33 / 15 |
| live | 50% | 48% | 51% | 63% | 70% | 61% | 85% | 35 / 17 |

Report: `reports/WEATHER-TOURNAMENT-REPORT.md`.

## Re-run with OUR tree map as the forest outline (29 Nov 2026)
All rounds re-run on the OLD 2018 outline and on OUR tree map (15% tree cover). The recipe does not change; OURS wins the
head-to-head by about +7 for every recipe (mostly 2026 and the west). Log: `experiments/forest-outline/LOG.md`, report:
`reports/FOREST-OUTLINE-REPORT.md`. This file and its versions.csv are unchanged (the old 2018-outline runs).
