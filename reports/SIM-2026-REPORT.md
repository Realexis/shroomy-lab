# 2026 simulation (29 Nov 2026)

**Main point: no version clearly wins.** The **cooler settings** (lab tweak, and the "tuned" version that never saw 2026) put more finds in the **best squares** than the live map. Gain: about **+4 points**, clear but small. **No version picks the right day** better than a coin toss. The **new 2025 tree map** adds nothing to the score. The **rain rule** (first flush 18–20 days after the first 20 mm rain) fits the **2026 tree mushrooms**, but **not** the dry autumns of 2024 and 2025.

Lab only. **Nothing changed on the live site or in the lab's scoring.** Exact find spots stay on this Mac. This page shows totals only.

## What was done
- **Finds:** 490 rows from the Cyprus Mushroom Finds project: **exact 263 · candidate 177 · any_mushroom 50**, never merged.
  - Each find is snapped to its 250 m square and its 10 m tree-map pixel (tree cover, pine, oak, confidence saved).
  - **2026: 158 finds** to 28 Nov (exact 75, candidate 58, any_mushroom 25).
- **Weather:** every day from 1 Jan to 28 Nov 2026, from Open-Meteo's archive of the **same forecast model the live map uses** (ECMWF IFS, free, no key).
  - It was almost all on this Mac already. Only 27–28 Nov was new (about 7 calls).
- **Score:** every day × every forest square (44,100 squares), with the map's own code, in 4 versions:
  - **live:** the live map as it is.
  - **lab:** the lab forest + cooler 6–13 °C band, no water gate, 2× shade.
  - **new:** the 2025 tree map (15%+ tree cover) as the forest, live settings.
  - **tuned:** the lab forest + settings picked on finds from **2025 and earlier only**.
- **Fair check:** the lab tweak was picked (experiment 06) on outings that **include 2026**. So its 2026 result is **not a clean check**. **"Tuned" is the clean one:** no 2026 finds and no 2026 weather were used to pick it.
- **Viewer** (this Mac only): month slider, day slider, version buttons, and the 2026 finds on their day.

Win rate = chance a find beats the comparison. **50% = coin toss.** One event = finds on the same day within 1 km. Ranges are about ±8–10 points.

## Fair tuning (finds 2022–2025 only, 170 events)
| settings | score (where + when) | vs live |
|---|---|---|
| live: 8–18 °C best, water gate, shade 1× | 41% | – |
| lab tweak: 6–13 °C, no gate, shade 2× | 43% | +2.5 (clear) |
| **tuned (best of 24): 4–10 °C, no gate, shade 2×** | **45%** | **+4.5 (clear, +2.8 to +6.4)** |

- **Colder kept winning, right to the edge of what I tried**, so I stopped there.
- That trend may partly follow **where and when people walk** (high Troodos in winter), not only mushroom biology.
- **Shade 1× or 2×: no difference.**

## Test 1: WHEN (finds inside each version's own forest)
First number: the **14 days before** the find vs random forest squares. Second number: the **find day vs the same square's other 2026 days** (Jan–Apr, Sep–Nov).

| version | exact | exact + candidate | any_mushroom |
|---|---|---|---|
| live | 62% / 59% | 61% / 56% | 48% / 63% |
| lab | 72% / 58% | 63% / 55% | 52% / 68% |
| new | 62% / 58% | 57% / 58% | 50% / 70% |
| tuned | 71% / 55% | 64% / 52% | 48% / 58% |

- **The weeks before a find look a bit better than random forest** (about 60–70%). That is mostly *where* the finds are.
- **Which day: close to a coin toss** for every version (52–59%; the ranges include 50%). Same as the back-test.
- **Counting all finds** (outside the forest = score 0): **lab and tuned beat live by about +4 points on the 14-day test, a clear difference.** New trees: no gain.

## Test 2: WHERE (find day: the find square vs all of the version's forest squares)
Each cell: **finds inside the forest** · **win rate** · **share in the top 10%** (chance = 10%).

| version | exact (57 events) | exact + candidate (97) | any_mushroom (20) |
|---|---|---|---|
| live | 23 · 64% · 9% | 35 · 60% · 6% | 5 · 54% · 0% |
| lab | 23 · 72% · **26%** | 39 · 62% · **15%** | 7 · 50% · 14% |
| new | 25 · 63% · 8% | 37 · 57% · 8% | 9 · 47% · 0% |
| tuned | 23 · 69% · **30%** | 39 · 59% · **18%** | 7 · 49% · 29% |

- **Lab and tuned put two to three times more finds in the top 10% of squares** than live.
- **New trees:** a few more finds inside its forest, but they rank lower. Tree mushrooms only: 58% vs 73% for live (inside the noise).
- **About 60% of 2026 finds are outside every version's forest.** Of the 64 such finds (exact + candidate):
  - 34 are ground decomposers.
  - 15 are wood fungi or similar.
  - 8 have no genus.
  - **Only 7 are tree mushrooms.**
  - So the map mostly misses mushrooms it does not try to cover.
- **Side line, tree mushrooms only** (exact + candidate, the back-test list): 20 events. Same picture, wider ranges.

## Test 3: RAIN RULE (Sep–Dec finds: days after the first soaking rain since 1 Sep at the find's square)
"Soaking rain" = 20 mm in 3 days, the map's own clock rule.

| group | autumns | finds | before the first soak | 0–17 days | 18–30 days | 31+ days | earliest after |
|---|---|---|---|---|---|---|---|
| exact | 2022–25 | 98 | 50 | 19 | 5 | 24 | 0 |
| exact | **2026** | 32 | 5 | 9 | 6 | 12 | 9 |
| exact + candidate | 2022–25 | 153 | 81 | 31 | 10 | 31 | 0 |
| exact + candidate | **2026** | 50 | 9 | 10 | 15 | 16 | 9 |
| any_mushroom | 2022–25 | 13 | 5 | 3 | 1 | 4 | 3 |
| any_mushroom | **2026** | 8 | 4 | 1 | 0 | 3 | 17 |
| tree mushrooms (exact + candidate) | 2022–25 | 25 | 9 | 5 | 1 | 10 | 1 |
| tree mushrooms (exact + candidate) | **2026** | 16 | 4 | **0** | 4 | 8 | **23** |

- **2026 tree mushrooms fit the rule:**
  - First soaking rain: around **2 Oct**.
  - **No tree mushroom in the first 17 days after it**. The earliest came 23 days after.
  - **But 4 of 16 came before any soaking rain** at their square.
- **Earlier autumns do not fit:**
  - In **2024 and 2025** the weather model shows the first soak at most find squares **only in December**.
  - Yet many finds came in Oct–Nov.
  - Either the **10 km weather model misses local storms**, or **smaller rains are enough**. This data can't tell which.
- A single day of 20 mm almost never shows in the model at the find squares. The model's rain looks smooth.
- Decomposers and wood fungi often appear before the rule's window. That is expected: the rule is about forest mushrooms.

## Which version wins?
1. **Lab tweak / tuned:** best at **where** (more finds in the top squares; +4 on the 14-day test). **Tuned confirms it on clean 2026 data.** Confidence: **medium–low** (small gain, about 40 events inside the forest).
2. **Live:** the baseline.
3. **New trees:** no gain. Confidence: **medium** (same result as the tree-mix report).
- **No version picks the day.**

## What to change next (options, Real decides)
1. **Move the lab score to the cooler band with no water gate.** Tuned (4–10 °C) or lab (6–13 °C): they test the same on 2026. **Don't go colder**: that may be following walkers, not mushrooms.
2. **Keep the 2018 forest for scoring.** Use the 2025 tree map as a picture only.
3. **Check the model's rain against rain-gauge data** before building the rain rule into the score (dry 2024–25 autumns break it).
4. **Next tests on tree mushrooms only**, once there are more (20 events in 2026 now). Most "outside forest" finds are decomposers and wood fungi.

## Limits
- **Few finds:** 20–97 events per group, about 40 inside the forest.
- **Finds show where people walk.** Trails and the high Troodos.
- **Weather:** the archive, not the forecast the map showed that day. The simulated live score matches the map's own score for 27 Nov closely (correlation 0.82).
- **May–Aug score near 0** (the season factor). Few finds then.
- **The lab tweak saw 2026 data** (see Fair check above).

## Files
- Scripts: `experiments/sim-2026/` (README has the run order).
- Kept on this Mac, git-ignored (private or large):
  - finds: `data/finds/`
  - weather top-up, day maps, per-find results: `experiments/sim-2026/weather/`, `results/`
  - viewer data: `experiments/sim-2026/viewer/data/`
