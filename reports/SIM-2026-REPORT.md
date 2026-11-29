# 2026 simulation (29 Nov 2026)

**Main point: no version clearly wins.** The **cooler settings** (lab tweak, and the "tuned" version that never saw 2026) put more finds in the **best squares** than the live map. Gain: about **+4 points**, clear but small. **No version picks the right day** better than a coin toss. The **new 2025 tree map** adds nothing to the score. The **rain rule** (first flush 18–20 days after the first 20 mm rain) fits the **2026 tree mushrooms**, but **not** the dry autumns of 2024 and 2025.

**Cold check (added later the same day):** the cooler settings' edge is **all about altitude**. Compared only with forest at the same altitude, every version is a coin toss. The high Troodos holds 4% of the forest but **24% of all nature-recording outings** in the forest, about the same as the tree-mushroom finds there (20%). So the **cold preference most likely follows where people go**, not proven mushroom biology. Distance to roads and paths does not explain it.

**Real's decision (29 Nov): the LAB map now uses "tuned"** (4–10 °C, no water gate, 2× shade). The old lab score is tagged `lab-score-old`; switching back is one command (see Files). Nothing changed on the live site. Exact find spots stay on this Mac. This page shows totals only.

## What was done
- **Finds:** 490 rows from the Cyprus Mushroom Finds project: **exact 263 · candidate 177 · any_mushroom 50**, never merged.
  - Each find is snapped to its 250 m square and its 10 m tree-map pixel (tree cover, pine, oak, confidence saved).
  - **2026: 158 finds** to 28 Nov (exact 75, candidate 58, any_mushroom 25).
  - **How they grow** (lab's own lists only, nothing guessed): **tree mushrooms 23** · **saprotrophs 90** (on dead wood or plant litter: the lab's "on wood" and "ground decomposer" lists, plus 8 unnamed ones the photo check saw on wood) · **not sorted 45** (no genus, dung, or genera the lab hasn't sorted yet: Cyclocybe, Hohenbuehelia, Melastiza, Phaeoclavulina, Sarcopeziza, Serpula, Reddellomyces).
  - **Saprotrophs are left out of every tree-mushroom test.** They get their own side line, and their own colour (brown) in the viewer.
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
- **Note: the cold preference may partly follow where people walk**, not only mushroom biology. Checked below ("Does the cold preference follow walkers?"): it most likely does.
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
- **Side line, tree mushrooms only** (exact + candidate, saprotrophs left out): 20 events. Same picture, wider ranges.
- **Side line, saprotrophs only** (exact + candidate, 67 events): inside the forest 51–56% for every version. The score barely ranks them, as expected (it is built for tree mushrooms).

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
| saprotrophs (exact + candidate) | 2022–25 | 88 | 53 | 16 | 6 | 13 | 0 |
| saprotrophs (exact + candidate) | **2026** | 25 | 5 | 6 | 8 | 6 | 12 |

- **2026 tree mushrooms fit the rule:**
  - First soaking rain: around **2 Oct**.
  - **No tree mushroom in the first 17 days after it**. The earliest came 23 days after.
  - **But 4 of 16 came before any soaking rain** at their square.
- **Earlier autumns do not fit:**
  - In **2024 and 2025** the weather model shows the first soak at most find squares **only in December**.
  - Yet many finds came in Oct–Nov.
  - Either the **10 km weather model misses local storms**, or **smaller rains are enough**. This data can't tell which.
- A single day of 20 mm almost never shows in the model at the find squares. The model's rain looks smooth.
- Saprotrophs often appear before the rule's window (53 of 88 before the first soak in 2022–25). That is expected: the rule is about forest mushrooms.

## Does the cold preference follow walkers? (2026, exact + candidate)
"Easy to reach" = distance to the nearest road, forest track or footpath (OpenStreetMap, from the lab's own basemap; small paths missing there are missed here too). Win rate = the WHERE test, finds inside each version's forest.

| version | vs all forest | vs forest equally easy to reach | vs forest at the same altitude |
|---|---|---|---|
| live | 60% · top 10%: 6% | 59% · 6% | **51%** · 11% |
| lab | 62% · 15% | 62% · 10% | **50%** · 10% |
| new | 57% · 8% | 57% · 8% | **49%** · 11% |
| tuned | 59% · 18% | 58% · 15% | **50%** · 8% |

- **Finds sit right on roads and paths:** median 22 m away (forest: 83 m). 99% are within 250 m (forest: 85%).
  - But most forest is easy to reach too, so **matching on distance changes almost nothing**.
- **Matching on altitude removes all the skill.** Every version drops to a coin toss, and tuned's top-10% lead is gone.
  - So the score's "where" skill, and the cold settings' edge, is **picking the right altitude**.
- **Is that mushrooms or people?**
  - The high Troodos (1,200 m+) is **3.8% of the forest**.
  - It gets **24% of all forest outings** where people recorded any living thing on iNaturalist (1,190 outings, 2022–26).
  - It also gets **20% of 2026 tree-mushroom finds** (all finds: 8%).
  - **Finds there match where people go.** So the cold preference **most likely follows walkers**. This can't rule out a real cold effect.
- Tree mushrooms only (20 events): same picture (same altitude: 47–57%).

## Which version wins?
1. **Lab tweak / tuned:** best at **where** (more finds in the top squares; +4 on the 14-day test). **Tuned confirms it on clean 2026 data.** But the edge comes from picking altitude, which likely follows walkers. Confidence that it reflects mushrooms: **low**.
2. **Live:** the baseline.
3. **New trees:** no gain. Confidence: **medium** (same result as the tree-mix report).
- **No version picks the day.**

## What to change next (options, Real decides)
1. **Done: the lab map uses "tuned".** **Don't go colder**, and don't take it to the live site on this evidence alone: its edge is altitude, which likely follows where people walk.
2. **Keep the 2018 forest for scoring.** Use the 2025 tree map as a picture only.
3. **Next focus: "when".** Get finer rain than the 9 km model (options: see "Local rain data" below). Then re-test the rain rule. The dry 2024–25 autumns break it on model rain.
4. **Fair tests should compare like with like:** finds vs forest at the same altitude, or vs where people actually went (outings). Otherwise walkers' habits look like skill.
5. **Next tests on tree mushrooms only**, once there are more (20 events in 2026 now).

## Local rain data finer than the 9 km model (search only, 29 Nov: nothing downloaded, nothing paid)
| source | how fine | years | form | licence / cost |
|---|---|---|---|---|
| **Dept of Meteorology, final daily rain** ([agromet.dom.org.cy](https://agromet.dom.org.cy/climate/precipitation)) | **real gauges**: 85 island-wide, ~15 in the Troodos (Troodos, Prodromos, Platania, Saittas, Agros, Kyperounta…) | 2023–now (older: archive), about a month late | monthly PDF tables (Greek) | free to read; **no reuse terms stated**, only "© DoM" |
| DoM live stations ([XML feed](https://www.dom.org.cy/AWS/OpenData/CyDoM.xml)) | 55 stations, 10-min rain | **now only**, no history | XML | copyright notice only |
| DoM radars (Nata, Rizoelia) | island-wide, ~10 min | archive unclear | raw radar files, **no rain amounts** | WMO "core": free, credit asked; experimental |
| **Open-Meteo ICON-EU** (same API as now) | ~7 km model | from **24 Nov 2022**, near real time | API | CC BY 4.0, free |
| **CHIRPS v3** | ~5 km satellite + gauges | 1981–now, 2-day preliminary | GeoTIFF / NetCDF | CC BY 4.0, free |
| HYPER-P / 4DMED | 1 km | **ends 2022** | big downloads | CC BY 4.0, free |
| data.gov.cy rain | gauges | 2016–2018 only | XLSX | licence empty |
| Water Development Dept | gauges | no public download found | on request | not verified |
| Netatmo / Weather Underground | few in the Troodos | mostly live only | API | not free for us / not verified |

- **Not finer than 9 km** (so no help): GPM IMERG, ERA5-Land, MSWEP, E-OBS. The European radar composite (OPERA) leaves out Cyprus's X-band radars.
- **Best plan, all free:**
  1. **DoM gauges as the truth.** They are real measurements in the Troodos.
     - First, ask DoM by email whether research reuse is fine and whether CSV files exist.
     - Downloading the PDFs automatically is not covered by any terms.
  2. **Then test the models against the gauges:** ICON-EU 7 km (it plugs straight in), CHIRPS 5 km (good totals, weak on which day) and our 9 km model.
  3. **Then re-test the rain rule and "when"** with the best one.
- Found by a web search on 29 Nov. Items marked "not verified" could not be confirmed on the source pages.

## Limits
- **Few finds:** 20–97 events per group, about 40 inside the forest.
- **Finds show where people walk.** Trails and the high Troodos.
- **Weather:** the archive, not the forecast the map showed that day. The simulated live score matches the map's own score for 27 Nov closely (correlation 0.82).
- **May–Aug score near 0** (the season factor). Few finds then.
- **The lab tweak saw 2026 data** (see Fair check above).

## Files
- Scripts: `experiments/sim-2026/` (README has the run order). Cold check: `access.py`.
- **Lab score switch:** `site/pipeline/.venv/bin/python site/scripts/lab-score.py old` (or `tuned`), then `PUBLISH_FINDS=1 bash publish.sh`.
  - It sets the settings and the card's help text, and rebuilds the lab map from the saved weather (about 1 minute, no new weather calls).
  - Git tag `lab-score-old` = the lab before the switch.
- **Note:** the older lab experiments (back-test, typical year) read the lab settings file. Re-run now, they would use "tuned". This 2026 simulation pins its own settings, so it is not affected.
- Kept on this Mac, git-ignored (private or large):
  - finds: `data/finds/`
  - weather top-up, day maps, per-find results: `experiments/sim-2026/weather/`, `results/`
  - viewer data: `experiments/sim-2026/viewer/data/`
