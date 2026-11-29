# Weather tournament 🌧️🍄 ("when") (29 Nov 2026)

**Main point: the date of the first soaking rain of autumn tells WHEN much better than how much it rained.**
- **WHEN winner:** season × altitude + "first 15 mm autumn rain, then a growing window" (+ temperature).
  **80%** vs tuned 75% vs live 70%. It beats tuned in **all 4 years**.
- **Final map = forest × weather:** `100 × WHERE × (0.5 + 0.5 × WHEN)`.
  - Best all-rounder: WHEN **80%** (tuned 75%), WHERE **68%** (tuned 59%).
  - On the 185 village-level finds no version ever saw: **72%**, the best of any map so far (tuned 57%).
- **Local weather matters.** With one rain date for the whole island instead of the 9 km grid, the score drops 4 points.
- **Honest limit:** on the 2026 hold-out, the final map is only **+1** over tuned for timing (86% vs 85%).
  Its timing gain comes from 2023–2024.

Lab only. **Nothing live changed. The lab map still shows tuned.** The live change is prepared in
`reports/LIVE-CHANGE-PROPOSAL.md` and waits for Real's yes. Exact find spots stay on this Mac.

## Leaderboard
**WHEN test:** real dates 2022–2026, two-week windows, 280 GPS find spots in busy windows (3+ finds).
- Each spot's weather score in its window is ranked against the same spot in every other window (50% = coin toss).
- Windows are weighted by how many iNaturalist outings people made then. This partly corrects for "finds follow when
  people go out".

**WHERE test:** the Tournament of Maps test (typical year inside the forest), plus the 185 village-level finds.

| | version | WHEN (main) | inside the season (Oct–Apr) | WHEN 2026 (held out) | WHERE (104) | village (185) | how sure |
|---|---|---|---|---|---|---|---|
| 🏆 | **Forest × weather** (final) | **80%** (77–83) | **71%** | 86% | 68% | **72%** | high-ish |
| | Weather only (temperature + season + first rain) | 80% (76–83) | 71% | 86% | – | – | high-ish |
| | Forest only (🥈) | 71% | 65% | 78% | **70%** | 71% | high-ish |
| | Tuned (lab today) | 75% | 65% | 85% | 59% | 57% | reference |
| | Live | 70% | 61% | 85% | 50% | 51% | – |
| | Calendar, fair (usual season, no weather) | 69% | 58% | **50%** | – | – | – |

**Every check for the final map** (WHEN unless said):
- **Tree mushrooms:** 77% (tuned 70%). **Saprotrophs:** 80% (tuned 75%).
- **Year by year:** 2023 70%, 2024 69%, 2025 85%, 2026 86%. Tuned: 58 / 62 / 78 / 85.
- **Summer:** stays dark (15th percentile of all windows).
- **Empty windows** (people out, no finds): 32nd percentile.
  - But **inside the season, empty windows are not darker than average (54%)**, for any version. More on this below.
- **WHERE checks:**
  - same height 62%, same area 67%, as far from paths 67%
  - beats tuned in 5 of 5 years and 4 of 5 areas

## What we learned about mushroom timing in Cyprus
1. **The first soaking rain of autumn starts the season.**
   - Before it: about **6 finds per 100 nature outings**.
   - After it: **12–25 per 100**, highest about **5–8 weeks** later (`timeline.png`).
   - A 10–20 mm soak is enough. 30 mm is too strict.
   - Best fit: lights come on **1–2 weeks** after the rain, stay on about 2½ months, then fade.
2. **Tree mushrooms come later than the rest:** they rise most 7–8 weeks after the first rain. This is small numbers.
3. **Rain amount alone knows little.** Rain over 14, 30 or 60 days, or a recent rain burst, are each weaker than the
   simple calendar. Each new rain later in the season does not clearly bring a new flush.
4. **Years differ a lot, and only the weather sees it.**
   - **2025:** a dry autumn. The first soak only came in late November, and finds peaked in December and January.
   - **2026:** a wet end of September, and the finds came in October.
   - A calendar learned from other years is a coin toss on 2026 (50%). The weather scores reach 85–86%.
5. **Season × altitude is a WHEN signal, not a WHERE signal.**
   - It hurt the forest map in the first tournament, but it helps timing here.
   - So it belongs in the weather part.
6. **Local weather matters:** Troodos, Paphos and Akamas get their first soak on different days.
7. **Cold snaps and long dry spells:** no clear effect on the main score (a small help on 2026).

## How sure are we? What might be luck?
- **Sure enough:**
  - The first-rain rule plus season beats tuned in every year.
  - The fair calendar (no weather) loses.
  - Local weather beats one island date.
- **Not sure:**
  - The exact settings. 10, 15 or 20 mm and a 1- or 2-week wait all tie (a flat top).
  - The strength of the weather in the final map. 0.3–0.7 tie; 0.5 was chosen so the weather stays visible on the map.
- **Weak spot:**
  - Inside the season, windows when people were out but found nothing are rated about average, by every version.
  - The map knows "season or not" well, but not yet "this good week vs that quiet week" inside the season (71%).
- **Finds follow people:** the outings weighting corrects part of it, not all. Holidays and weekends sit inside every
  two-week window, so they mostly cancel out.

## How the tournament worked
| round | question | versions | best | lesson |
|---|---|---|---|---|
| 0 | baselines | 7 | calendar 78% (unfair), tuned 75% | weather must beat the usual season |
| 1 | which single weather signal knows WHEN? | 12 | first 10–15 mm autumn rain 72% | the DATE of the first rain beats rain amounts |
| 2 | make the calendar fair; shape the window | 10 | first rain, 1-week wait 73% | the fair calendar collapses on 2026; short wait fits |
| 3 | fair weight picks (2025-and-earlier) | 7 | temperature + season + first rain 80% | three simple parts beat tuned in all years |
| 4 | local weather? how sensitive? | 6 | simple 3 (80%) | local matters (−4 with one island date); flat top |
| 5 | combine with the forest | 16 mixes | forest × (0.5 + 0.5 × weather) | keeps the forest's WHERE skill and adds the timing |

Full log: `experiments/weather-tournament/LOG.md`. Settings and totals of all 58 versions: `versions.csv`.

## For the website: how to explain it
- "The first good autumn rain in **Troodos** came on **28 September**. Mushrooms usually follow 1–3 weeks later.
  **It's mushroom time.**"
- "No soaking rain yet this autumn here: **too early**."
- The map: **forest** (mixed, dense, the right height for the month) × **weather** (season started by rain).

## Look at it
- **Local viewer (this Mac only):** `site/pipeline/.venv/bin/python experiments/sim-2026/viewer/serve.py`, then open
  http://127.0.0.1:5191/season.html.
  - Play the season **week by week**, 1 Sep 2025 – 28 Nov 2026, and watch areas light up after rain.
  - Switch between forest × weather, weather only, forest only and tuned.
  - Each week shows the rain, the share of the forest that has had its first soak, and that week's finds (local only).
- **Pictures** (no find spots, safety banner on each), in `experiments/weather-tournament/visuals/`:
  - `timeline.png`: rain → weeks → mushrooms
  - `leaderboard.png`
  - `autumn_2026.png`: the forest lighting up week by week

## Limits
- Weather from Sep 2022 only (gap May–Jul 2023): 4 seasons, 94 windows, 318 find spots.
- iNaturalist outings are a rough measure of effort (fungi recorders only, anywhere in Cyprus).
- The village-level finds (1970s–2010s) have no daily weather: they test the forest × typical-weather map, not timing.

## Files
- Code: `experiments/weather-tournament/`
  - `when.py`: the WHEN test
  - `versions.py`, `run.py <round>`, `tune.py`
  - `combine.py`, `combine_r5.py`
  - `export_viewer.py`, `visuals.py`
- WHERE part in the lab code: `site/pipeline/shroomy/score/where.py` and `where:` in `site/config/scoring.yaml`.
  Old score tagged `lab-score-tuned`.
- Kept on this Mac only: `experiments/weather-tournament/results/` and the viewer data.
