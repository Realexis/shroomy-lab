# Shroomy LAB — running notes

The R&D copy of ShroomyMap (a map of mushroom growing **conditions**, not of where mushrooms are).
**Nothing here goes to the live site without Real's OK.**

## Addresses
- **Local:** `bash ~/Desktop/WORK/Claude_Code/shroomy-rnd/start.sh` → http://localhost:5190/
- **Phone:** https://realexis.github.io/shroomy-lab/ (repo `Realexis/shroomy-lab`, branch `gh-pages`)
- Publish to the phone address **by hand only**: `bash publish.sh`. No robot, no auto update.

## Rules for this lab
- Never push to `Realexis/cyprus-mushroom-finder` or `Realexis/shroomy`; never touch the live robots.
- Cost stays EUR 0. Ask before anything paid.
- Safety banner + 112 · Poison Centre 1401 stay on every screen.
- The phone address is **public to anyone with the link** (free GitHub Pages). noindex only keeps it out of search engines.

---

## 2026-11-27 — Step 0: lab set up
**What we did**
- Folder `shroomy-rnd/` (not `Shroomy-Lab/`: macOS ignores capitals, so it would clash with the live folder `shroomy-lab`).
- `site/` = live source from branch `lab`, commit `65c4062` (no git history).
- Map data (scores, tiles) copied from the live robot's copy, weather run **2026-11-27**. It does **not** update by itself.
- Left out on purpose: the private `data/` folder, the live robot scripts (they push to the live repos), the GitHub Actions files, and the `CNAME` file (it would try to take shroomymap.cy).
- Build flags for the lab: `VITE_NOINDEX=1` (search engines skip it), `VITE_COUNTER=off` (no visits mixed into live numbers), `VITE_PREVIEW_LABEL=Lab` (badge in the header).
- Big map files are **not** in the source branch (`main`); only the built `gh-pages` branch carries them.
- Empty folders ready: `data/finds/`, `experiments/`, `reports/`.

- Checked both addresses: map with today's colours, safety banner, 112 · 1401 button and "Lab" badge all show. Phone copy has noindex.

**Open question for Job 1:** finds on the phone copy (public link) or local only? Ask Real before publishing any find locations.

---

## 2026-11-27 — Job 1: "Past finds" layer (local + phone copy)
**What we did**
- `experiments/01-past-finds/fetch_finds.py`: every Cyprus fungi record (lichens included) from **iNaturalist** (place 10289 = whole island, taxon 47170 = Fungi) and **GBIF** (country CY, kingdom Fungi, with coordinates). Free APIs, no keys.
- `experiments/01-past-finds/enrich_finds.py`: adds a **group** (mushroom / lichen / other / not named, from the name's class via the GBIF name checker) and the **district** (geoBoundaries, from OpenStreetMap, ODbL). Writes `site/web/public/data/finds.json` for the map.
- Map: **Past finds** button → dots + filter panel (years range, months, groups, ▶ Play through the years). Tap a dot → card with photo, name, date, location accuracy, district, credit line, link to the original record.
- Dots: **solid** = location within 500 m · **faded** = rough or unknown location · **hollow ring** = location blurred on purpose by the source (kept blurred).

**Removed (and why)**
- 3,269 GBIF **DNA samples** from soil/sea: nobody saw a mushroom.
- 314 GBIF copies of iNaturalist records (same record twice).
- 546 near duplicates: same name, same day, within 200 m (likely several sheets or photos of one find; not checked one by one).
- 10 iNaturalist "casual" records (no date, captive or no photo).

**Result: 2,356 records, 753 names**
- Sources: iNaturalist 1,467 · GBIF 889 (herbaria such as Berlin, Madrid, Kew, Meise).
- Groups: **lichens 1,451 · mushrooms 600 · other fungi 139 · not named 166**.
- Location: good 670 · rough/unknown 1,539 · blurred 147.
- Years: 1912–2026. **82% are from 2016 on** (2020–26: 1,479). 1980–99: 282 (mostly herbarium). Before 1980: 27.
- Months (all): Jan 222 · Feb 201 · Mar 390 · Apr 326 · May 230 · Jun 97 · Jul 50 · Aug 29 · Sep 90 · Oct 85 · Nov 358 · Dec 248.
- Districts (all): Nicosia 732 · Paphos 670 · Limassol 551 · Larnaca 142 · Famagusta 103 · Kyrenia 30 · on the coast edge 128.
- **Mushrooms only (600)**: Dec 143 · Jan 114 · Nov 94 · Feb 62 · Apr 52 · Oct 45; almost none May–Aug. Districts: Nicosia 205 (incl. north Troodos) · Paphos 178 · Limassol 163.
- **Usable for Job 2** (mushroom, good location, exact day): **294**, nearly all iNaturalist 2020–26.

**Licences / photos**
- Photos are shown from their original address (not copied) **only** when the photo licence is Creative Commons or public domain: 1,144 shown. 506 more have photos at the source with "all rights reserved" or an http-only address: the card says "Photo only at the source" and links there.
- Every card shows the credit line and a link to the original record.

**Decisions**
- **Real, 27 Nov: yes, finds on the phone copy.** Published with `PUBLISH_FINDS=1 bash publish.sh` (the built `gh-pages` branch carries `data/finds.json`). Checked online: all 2,356 records load. The source branch `main` still keeps `data/finds/` out of git (rebuild with the two scripts). Always publish with `PUBLISH_FINDS=1` from now on, or the finds drop off the phone copy.
- Records before 1980 (27) sit in the "before 1980" end of the year slider.

**Limits**
- Most records are lichens; only 294 mushroom records are good enough to test the map with.
- Records likely cluster where people walk (trails, picnic sites), not where mushrooms are most common (not measured yet; Job 2 will need to allow for it).
- District borders are simplified, so 128 coastal points fall "outside" any district.

---

## 2026-11-27 — Job 2 PREVIEW (low confidence, 1 season only)
- Asked by Real mid-download. Weather ready for season 2022-23 only → **12 find events** (7 inside the map's forest).
- Finds beat random land squares 63% of the time (inside the map's forest: 82%) → the forest/habitat filter does the work.
- Finds did **not** beat random forest squares on the same day (20%; inside forest 33%) or their own spot on other days (35% / 25%).
- 9 of 12 events are April 2023 (spring); 5 of 12 sit outside the map's forest (incl. a *Suillus*, a pine partner, scored 0).
- "Mushroom" group includes brackets on wood (*Laetiporus*, *Phellinus*), which may not follow rain the same way.
- Nothing changed in the scoring or layers. Full test follows when the download ends.

---

## 2026-11-27 — Job 2: back-test done → `reports/BACKTEST-REPORT.md`
**What we did**
- Past weather from the **live model** (ECMWF IFS 9 km, Open-Meteo historical forecast), 128 points (0.1°), seasons 2022–26. 3,880 calls, paced ≤1,500/hour so the live robot's allowance stayed safe.
- Groups agreed with Real (`reports/backtest-groups.md`): **main** = tree-partner mushrooms + target species (45 finds → 36 events). Side: target species (12 events), ground decomposers (64), spot within 2 km (37), all mushrooms (156, footnote).
- Each find vs random land (same day), random open forest (same day), same spot on other days. Variants: each layer off, no gate, no habitat filter, other broadleaf counted, WorldCover 2021 forest, habitat × weather.
- Fires count only if they burned **before** the find (the live code marks all fires since 2018; fine for today's map, wrong for the past).
- Scripts: `experiments/02-backtest/` (fetch_weather, worldcover, backtest, diagnose).

**Result (main group)**
- Forest part works: finds beat random land 69% (inside the map's forest 84%).
- Weather part does not (yet): vs random forest 27% / 40%, vs other days 45% / 43% (50% = coin toss).
- Temperature is 1.0 on almost every winter day → tells nothing. Water gate is lower on find days (0.59 vs 0.77).
- WorldCover 2021: no better (same 24/36 finds inside, more non-forest land marked forest). Habitat × weather: no change.
- 12 of 36 events outside the map's forest: 7 in squares <25% forest, 3 "other broadleaf", 2 closed reserves.

**Decisions**: none yet. Nothing changed in the live site or its scoring. Next ideas (Real decides): re-time rain (30–60 days, smaller soak), narrower temperature band, forest edges.

---

## 2026-11-27 — Experiment 03: re-time the rain → `reports/EXP03-RAIN-TIMING.md`
- Real: "whatever you like" → started with back-test recommendation 1.
- 23 events (main group, Nov–Apr, inside the map's forest) + 78 (all mushrooms) as a check.
- Rain in 10-day steps 0–60 days before: **no step beats 50%** (all ranges include 50%).
- 6 re-timed scores: best (rain 30–60 d + gate 10 mm over 60 d) +5–7 points on the main group, but not on held-back seasons 2025–26 and not on all mushrooms → noise.
- **Decision: don't change the rain part.** Weather signal too weak to see with this data. Next: forest edges (recommendation 3).
- Idea for later (Real's call): collect dated finds + "searched, nothing" days to tune weather properly.

---

## 2026-11-27 — Experiment 04: forest edges → `reports/EXP04-FOREST-EDGES.md`
- Finds from all years (exact spot), no weather. Main group 45 events, target 16, all mushrooms 209, ground 86.
- Live forest catches 64% of main finds on 25.8% of the land (lift 2.5).
- **"15% forest if mostly pine"**: 71% caught for +190 km² (lift stays 2.5); target species 69% → 81%. Best trade-off. Low confidence (2–3 finds).
- Edges (250 / 500 m) and WorldCover catch a few more but mark ~1,000–1,500 km² more land → map less sharp. Not recommended.
- Other broadleaf: +3 main finds for +340 km², no target gain. Not now.
- **Decision: none yet.** Possible next step (Real's call): show "15% if mostly pine" on the lab map to look at the new squares.
- **Pine 15% button** on the lab map (local + phone copy, 27 Nov): shows the 3,040 squares (190 km²) the rule would add, in bright blue, with a note. Lab only; not in the score. Real to look and decide.

---

## 2026-11-27 — Experiment 05: 15% pine squares IN the lab score (Real: "Yes, add to lab score")
- `experiments/05-pine15-score/make_habitat.py`: squares with 15–25% forest, mostly conifer, open, on land → forest habitat; black pine at 1,200 m+, else Calabrian pine (live tree rule). 3,040 squares (190 km²): Calabrian 3,002, black 38.
- Rebuilt the lab map data with the **live pipeline code** (`web.build`) and the robot's saved weather run for 27 Nov (copied read-only; **no new weather calls**), then the 50 m heat map (`scripts/lab-heat50.py`).
- Lab map: 44,511 → **47,551** forest squares. 136 of the new squares are burned forest and stay out (same rule as live).
- Today (27 Nov): new squares median score 17, live forest 24; 45+ ("Fair" or better): 10% vs 15%.
- Backup of the live-copy habitat and map data: `experiments/05-pine15-score/backup/` (local only). To undo: copy them back.
- Published to the phone copy (with finds). **The lab map data does not update by itself**: it stays on 27 Nov weather until rebuilt by hand.
- Nothing changed on the live site.

---

## 2026-11-27 — Looking for more data + Experiment 06 → `reports/EXP06-OUTINGS.md`
- Real: "you need to look for that" / "work with what we have".
- Other sources checked: Mushroom Observer (15 Cyprus records, all Jan 2012), Observation.org (3 fungi via GBIF), bolete paper Loizides et al. 2019 (CC BY, no dated records; 30 survey sites 2007–17). → nothing usable to add.
- Built "outings" from 67.9k public iNaturalist records of the 261 fungi recorders (2022–26): 185 forest outings by 31 mushroom recorders, 25 found / 160 nothing.
- Live score does not separate them (48%). Found days: cooler (11.7 vs 13.6 °C), smaller recent big rain (12.5 vs 16.3 mm), shadier, higher.
- Tweak "cooler band 6–13 °C + no water gate + 2× shade": outings 61%; back-test main (lab forest) 51% / 52% (was 41% / 44%). Held-back 2025–26: 58% vs 55% (7 finds).
- Note: from experiment 05 on, the back-test reads the LAB habitat (with the 15% pine squares).
- **Decision: none yet** (Real's call whether the tweak goes into the lab score).

---

## 2026-11-27 — Experiment 07: rethink and clean-up → `reports/RETHINK-SUMMARY.md`
- Real's brief: review, archive, pick the right data (keep/drop/unsure), change nothing without evidence, existing data only, top 3 changes tested.
- **Archived** (`archive/`, nothing deleted): rain-timing experiment + report, WorldCover script + data, old results/logs.
- Contest on all tests (live forest): **"best areas this season" (season × altitude + shade, no daily weather)**: vs random forest 54% (live 40%), vs land 88% (84%), other days 49% (43%), outings 61% (46%), held-back outings 67% (49%, 6 finds). Held-back back-test mixed (spots worse, days better; 6–7 finds).
- Cooler + no gate + 2× shade: 50% / 87% / 51% / 59% / 52%.
- 15% pine squares: lab forest vs live forest barely changes the tests (+3 finds caught).
- **Ranking:** 1. best areas this season (low–medium), 2. cooler + no gate + 2× shade (low–medium), 3. keep 15% pine in the lab (low). No change: rain timing, WorldCover, other broadleaf, habitat × weather.
- Scripts: `backtest.py` and `outings.py` now take `--habitat=live`, backtest also `--late`. Nothing changed on the live site.
- **Best areas button** on the lab map (Real: "Yes, add to lab", 27 Nov): `experiments/07-rethink/export_areas.py` → `lab_areas.pmtiles`. 39,710 lab forest squares, ranked per month (Oct–Apr) by season × altitude + shade only; colours = rank vs other forest that month, not conditions. In Nov all altitude bands have the same season value, so Nov = shade ranking; Dec/Jan/Feb also rank by altitude band. Published to the phone copy (with finds). Lab only.

---

## 2026-11-28 — Typical-year test (add-on) → `reports/TYPICAL-YEAR-REPORT.md`
- Real's brief: pool all finds into one year of two-week windows, simulate a year of maps (live vs lab score; last year's weather vs 3-year average), test, add a slider view. No change to the lab score.
- Downloaded May–Aug weather for 2024–26 + Aug 2023 (about 1,450 calls, lab caps kept). 24 half-month windows (not 26) for plain labels.
- Only **54 usable finds → 45 events** (41 main, 4 morels). 16 of 41 outside the 2018 forest.
- Inside the live forest (25 events), vs random forest: live 49%, **lab 59%** (+10, clear); time of year: 56% vs 63%. Last year vs 3-yr average: no clear difference for where; 3-yr a bit better for when.
- Lab map: **"Typical year"** button (slider + Play, live/lab switch; last year's weather; finds from any year as dots). `lab_year.pmtiles` 4 MB (steps of 5, z6–12). `lab_year_finds.geojson` is dropped from the phone copy unless PUBLISH_FINDS=1.
- **Decision: none** (Real decides after reading).

---

## 2026-11-29 — Tree-mix test (add-on) → `reports/TREE-MIX-REPORT.md`
- Real's brief: test the new 2025 10 m tree map (canopy-atlas) as the forest layer; change no scoring and nothing live.
- Read the 1.37 GB file once → 250 m + 50 m summaries (kept on this Mac). New habitat layers at 15% and 25% tree cover next to the old ones.
- Count gap explained: the old rule counts "forest" PIXELS (25% of the square), the new map counts canopy; 2018 forest pixels have ~41% canopy. Lab 47,551 = 44,511 + 3,040 pine-15 squares.
- Back-test and typical year: **new 15% ≈ old (draw)**; new 25% worse (drops finds). Lab tweak still beats live on the new forest (+11).
- Lab map: **"Trees 50 m"** button (pine / oak / other, 50 m, zoom in), `lab_trees50.pmtiles` 11 MB. Phone buttons slightly tighter so six fit.
- **Decision: none** (Real decides after reading).
- **Old vs new trees switch** (Real's brief, 29 Nov): replaces the "Trees 50 m" button. Switch "Old trees (2018)" / "New trees (2025)"; zoom picks 250 m score or 50 m tree patches, the switch picks the data. New 250 m score = same code + saved 27 Nov weather on the 15% tree layer (`export_score_new.py` → `lab_cells_new.pmtiles` 2.6 MB): 32,853 squares vs 39,710 (9,463 gone, 2,606 added); same score where both have forest. Old 50 m = 2018 forest type, same colours (`export_web.py --old` → `lab_trees50_2018.pmtiles` 7.7 MB). While on, the 50 m heat map is hidden; tap cards stay the old ones. No scoring change, nothing live.

---

## 2026-11-29 — 2026 simulation (add-on) → `reports/SIM-2026-REPORT.md`
- Real's brief: load the Cyprus Mushroom Finds export (490 rows: exact 263, candidate 177, any_mushroom 50), score every day of 2026, test against the 2026 finds, keep tiers apart, tune on 2025 and earlier only. Lab only.
- Weather 1 Jan – 28 Nov 2026 was almost all on this Mac already (back-test + typical-year files, same model as live); only 27–28 Nov fetched (~7 calls).
- 4 versions: live, lab (tweak), new (2025 tree map 15%), tuned (picked on 2022–25 finds: 4–10 °C band, no gate, 2× shade). The exp-06 tweak was picked on data that includes 2026, so only "tuned" is a clean 2026 check.
- Results: lab and tuned put more finds in the top 10% of squares and win +4 on the 14-day test (clear, small); no version picks the day (~coin toss); new trees no gain. ~60% of 2026 finds are outside every forest, mostly decomposers and wood fungi. Rain rule fits 2026 tree mushrooms (none before day 23) but not the dry 2024–25 autumns.
- Local-only viewer: `experiments/sim-2026/viewer/` (serve.py → http://127.0.0.1:5191/). Not in the site build; its data folder is git-ignored.
- **Decision: none** (Real decides after reading).
- **Follow-up (Real, 29 Nov: "Yes: move the LAB score to tuned")**:
  - **Lab map score = tuned** (4–10 °C, no water gate, shade 0.20). Git tag `lab-score-old` = before. Switch: `site/scripts/lab-score.py old|tuned` (settings + card help numbers + rebuild from the saved 27 Nov run, ~1 min), then publish. Published to the phone copy.
  - The older lab experiments read the lab settings file, so re-running them now uses tuned; `sim-2026/sim.py` pins live settings (results checked identical).
  - **Saprotrophs** (lab's on-wood + ground-decomposer lists, + unnamed ones the photo check saw on wood): 90 of 158 2026 finds. Out of tree-mushroom tests (they already were); own side line; brown in the viewer.
  - **Cold check** (`access.py`): finds hug roads/paths (median 22 m), but matching on access changes nothing; matching on **altitude** drops every version to a coin toss. High Troodos = 3.8% of forest, 24% of iNaturalist forest outings, 20% of 2026 tree-mushroom finds → cold preference most likely follows walkers.
  - **Local rain data** (search only, nothing downloaded or paid): best = DoM final daily gauge PDFs (~15 Troodos gauges, 2023–now, no reuse terms stated → ask DoM first), Open-Meteo ICON-EU 7 km (CC BY, from Nov 2022), CHIRPS v3 5 km (CC BY). Table in the report.

---

## 2026-11-29 — Past finds: Cyprus Mushroom Finds project merged in (lab map only)
- `experiments/01-past-finds/merge_finds_project.py` (run after `enrich_finds.py`) adds the finds project's records to the map file `site/web/public/data/finds.json` (git-ignored). The lab's own `data/finds/finds.json` and the back-tests are unchanged.
- **+326 new records** (2,356 → 2,682): museum specimens without GPS 168, GenBank DNA 101, papers 42, Mushroom Observer 8, iNaturalist 4, Wikimedia Commons 3. Locations: within 5 km (named village) 244, rough area 78, likely exact 3, exact 1. Mostly 1970–2019.
- **New photos: 15** (reuse licence, credited, linked from the source, not copied). 71 more photos are link only.
- **Better labels on lab records:** 169 "likely exact" (no accuracy value, own point), 46 "Not named" → photo-checked mushrooms.
- Map: dots show how exact the place is (solid = exact, paler = likely exact, ring = within 5 km, faint ring = rough area, white ring = blurred); tapping a ring shades the area. New filters: location chips; under "More filters": photo records vs museum/DNA/papers, with trees / on wood or dead matter / not sorted (`sim.py` `growth_group()`), "Only new".
- Not on the phone copy yet: needs Real's OK (`PUBLISH_FINDS=1 bash publish.sh`).
- **Public vs full (Real, 29 Nov: exact spots stay private).** `make_public_finds.py` writes the public copies `site/web/public/data/finds.json` + `lab_year_finds.geojson`: every spot that could be exact (exact, likely exact, within 1 km, or no accuracy value; plus anything within 150 m of one) is moved to a fixed point in its 1 km square (≤ ~0.96 km off; same square = same point, so averaging can't find it), drawn as a ring, with link, photo, id, observer, place text and day removed. 2,131 of 2,682 moved; rings and source-blurred spots unchanged. The full files (exact dots) are in `site/data/web-private/` (git-ignored) and only the local dev server shows them. `check_public.py <folder>` fails if any built file has a point within 30 m of a real spot; `publish.sh` now runs it on every publish.
- **Lab test rule:** 25 m circle tests use only exact + likely-exact finds. Ring records (5 km or rougher) are for month and area checks only.

---

## 2026-11-29 — One typical year, inside the forest → `reports/TYPICAL-YEAR-FOREST-REPORT.md`
- Real's brief: 12 monthly maps (Dec 2025 – Nov 2026, real weather), all finds' month + place in one year, inside the forest only, 25 m circles, saprotrophs out; live / tuned / tuned + new tree map.
- Inside the forest: **live = coin toss (51%)**, **tuned 59% (+9 vs live, +3..+14; +6 at the same altitude)**, tuned + new trees 55%. Top 10%: tuned 18–23% vs live 5–7%.
- Works in Oct, Nov, Feb–Apr; **fails in Dec–Jan** (the busiest months). Finds sit in denser (tree cover 46% vs 32%), slightly mixed forest, with less pine than random.
- `experiments/typical-forest/run.py` (~5 min; random circles cached). Local-only viewer page `viewer/typical.html`. **Decision: none** (Real decides).
- **Update: new finds added** (Real: "add the new finds… and test again"). No new GPS spots exist; the 299 new "near" (1–5 km, museum/DNA/papers) mushrooms are tested with circles as wide as their place uncertainty vs same-size random forest circles. Village-level, saprotrophs out (185): live 51%, **tuned 57%**; tree mushrooms (80): **tuned 62%** vs live 52%. All mushrooms incl. saprotrophs (GPS 195): tuned 58% vs live 50%. Per month (GPS + village): tuned good in Oct/Nov/Apr, **Jan still a coin toss, Sep worse than chance**. Viewer: saprotroph and village-level switches.

---

## 2026-11-29 — Tournament of Maps → `reports/TOURNAMENT-REPORT.md`
- Real's brief: many versions of the map compete on one fair test (typical year inside the forest, months + two-week windows, 25 m circles); each round's lessons design the next. Lab only.
- `experiments/tournament/`: `cube.py` (weather + layers once), `harness.py` (any version in seconds; checks: paired vs tuned, 2026 held out, leave one year / area out, same height / area / access), `versions.py` + `run.py <round>`, `tune.py` (fair picks on 2025-and-earlier finds), `final.py`, `visuals.py`, `LOG.md`, `versions.csv` (45 versions, settings + totals).
- 4 rounds + final. **Champion "not Calabrian pine"** (temperature + tree cover + share of canopy not Calabrian pine): 72% vs tuned 59% vs live 50%; **mixed forest** 70% (tie). On 185 village-level finds never seen: 70–71% vs tuned 57%.
- Learned: WHERE is mostly forest type (no-weather map 68%); rain adds nothing to WHERE; Dec–Jan fixed by forest type, not a warmer band; "colder" follows walkers; result holds at same height, area and path distance.
- Local viewer `typical.html`: 🏆 top-3 buttons + "rank in forest" colouring. Instagram pictures in `experiments/tournament/visuals/` (no find spots).
- **Decision: none** (Real decides). Nothing live changed; the lab map score is unchanged (still tuned).

---

## 2026-11-29 — Weather tournament ("when") → `reports/WEATHER-TOURNAMENT-REPORT.md`
- Real's brief: map = FOREST (where) × WEATHER READINESS (when); rain must be part of it. Lab only.
- **Step 0:** the 🥈 "Mixed forest" is the lab's WHERE in code (`site/pipeline/shroomy/score/where.py`, `where:` in scoring.yaml, `site/data/processed/trees_250m.tif`). Old score tagged `lab-score-tuned`. **The lab map still shows tuned** (not rebuilt).
- `experiments/weather-tournament/`: WHEN test on real dates (2022–26, two-week windows, 9 km weather spread to squares, effort-weighted by iNaturalist outings), 5 rounds + combine, 58 versions (`versions.csv`).
- **WHEN winner:** temperature + season × altitude + "first 15 mm autumn rain, then a growing window": 80% vs tuned 75%, all 4 years. Fair calendar (no weather) 69%, 50% on 2026. One island-wide rain date: −4 (local weather matters).
- **Final:** `100 × WHERE × (0.5 + 0.5 × WHEN)` (WHEN = season + first-rain window): WHEN 80%, WHERE 68%, village-level 72% (tuned 75 / 59 / 57). 2026 timing only +1 over tuned.
- Viewer: `season.html` (week by week, 1 Sep 2025 – 28 Nov 2026). Pictures in `experiments/weather-tournament/visuals/`.
- Live change prepared, NOT applied: `reports/LIVE-CHANGE-PROPOSAL.md`. **Decision: Real's.**

## 2026-11-29 — Forest outline: OLD 2018 map vs OUR tree map → `reports/FOREST-OUTLINE-REPORT.md`
- Real's brief: every tournament used the 2018 forest map to decide what is "forest". Re-run all of it with OUR 2025 tree map deciding that, side by side. Lab only.
- `experiments/forest-outline/`: one setting (`outline.py`: `SHROOMY_FOREST`, `SHROOMY_TREEMAP`), `run_all.sh` re-runs everything (~5 min). Three scores: own outline, same finds, **head-to-head** (shared ground, same finds + random spots, 0 outside the outline).
- **OURS 15% tree cover (any trees) wins the head-to-head by about +7 for every recipe** (🥈 66% vs 59%, forest × weather 65% vs 58%). 2026 +21 (real), 2025-and-earlier +2 (luck). Gain mostly Akamas and west; Limassol hills −11.
- **The recipe does not change** (WHERE top 3, WHEN first-rain winner, forest × weather 0.5). "No orchards" loses the gain; OLD + OURS together = a tie.
- Recommendation: switch staging to OURS 15% after a look at the new squares; re-run with the multi-year tree map. **Decision: Real's.**

## 2026-11-30 — Re-score check on the bigger finds database → `reports/RESCORE-REPORT.md`
- Every version of both tournaments, settings frozen, on ours15. Precise: no new GPS finds (480 = the same 440 + 40 "any mushroom"). Rough: 1,208 village / area records (1,021 new). WHEN: 367 busy spots (280).
- **The leaderboard holds** (rank agreement 0.97–0.99). Not Calabrian / black pine / forest × weather / mixed forest on top; on the 1,021 never-seen village records 72–74% (tuned 60%). Only flip: WHEN new-only (39 spots) "frost-free" first: luck.
- For later: 2007–2021 weather (Open-Meteo archive, ERA5) would add ~1,548 dated village records to WHEN: ~16,000–24,000 call units, 4–6 days at the lab's caps, ~360 MB cache, 3 MB packed.
