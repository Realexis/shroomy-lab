# Shroomy R&D: the two tournaments (summary, 29 Nov 2026)

**Main point:** Shroomy's map is now best explained as **FOREST × WEATHER**.
- The **forest** decides WHERE: mixed, dense forest at the right height for the month.
- The **weather** decides WHEN: the first soaking rain of autumn switches the season on, 1–2 weeks later.
- Together they beat today's lab map (tuned) and the live map on every test.

| | where (finds in the forest) | when (timing) | village-level finds (never seen) |
|---|---|---|---|
| 🏆 **Forest × weather** (new) | **68%** | **80%** | **72%** |
| Tuned (lab today) | 59% | 75% | 57% |
| Live site | 50% (coin toss) | 70% | 51% |

50% = coin toss. Lab only: **nothing live changed, the lab map still shows tuned.** Exact find spots stayed on this
Mac. Every number here is a total, with no find spots.

---

## 1. What we did, step by step
1. **Tournament of Maps (WHERE):** 45 versions of the map, 4 rounds plus a final, on one fair test.
   → `reports/TOURNAMENT-REPORT.md`
2. **Step 0:** the 🥈 "Mixed forest" map became the lab's WHERE part, in the lab's scoring code.
   - The old score is tagged `lab-score-tuned`, so we can switch back.
3. **Weather tournament (WHEN):** 58 versions, 5 rounds, on real dates.
   → `reports/WEATHER-TOURNAMENT-REPORT.md`
4. **Combine:** forest × weather, tested on everything.
5. **Outputs:** two local viewers, 10 Instagram pictures, and a live-change proposal.
   - The live change is **not applied**: `reports/LIVE-CHANGE-PROPOSAL.md`.

Each round ended with lessons, and those lessons designed the next round.

---

## 2. Tournament of Maps: WHERE do finds sit?
**The test:** a typical year inside the forest.
- Finds from every year are put into one year; only place and date-in-year count.
- Each find is a 25 m circle, ranked against 4,000 random forest spots in the same month and the same two weeks.
- **104 GPS finds** (65 exact).
- **Fair-fight rules:**
  - Settings picked only on finds from 2025 and earlier; 2026 held out.
  - Leave one year out, and leave one area out.
  - Checks added along the way: same height, same area, same distance from paths.

**Rounds:**

| round | question | best | lesson |
|---|---|---|---|
| 1 | which of the 6 layers matter? | tree cover alone 62% | temperature does the work; **rain adds nothing to WHERE**; season × altitude hurts |
| 2 | put the good layers together | temperature + trees + mixed 67% | mixed forest helps; Dec–Jan start to work; "colder" follows walkers |
| 3 | is it real, simplest shape? | mixed forest, weights picked fairly 70% | "not pine" is the strongest layer, and it works in the low areas too |
| 4 | walkers? which pine? | not Calabrian pine 72% | it's **Calabrian pine** the finds avoid; walkers don't explain it |
| final | 5 finalists + 185 village-level finds | 🥇 not Calabrian 72%, 🥈 mixed forest 70% (village 71%) | a tie; confirmed on finds never seen |

**Findings:**
- **WHERE is mostly forest type, not weather.** A map with no weather at all scores 68%.
- **Finds avoid pure Calabrian pine.** They sit where pine is mixed with oak, other broadleaf, or black pine up high.
- **Denser trees help a bit:** 46% tree cover around finds vs 32% around random forest spots.
- **The lead holds** at the same height, in the same area, and at the same distance from paths.
  - Finds do hug paths (87% are within 100 m), but that doesn't explain the result.
- **"Colder is better" mostly follows where people walk.** The 2026 finds didn't confirm it.
- **December and January are fixed by forest type** (68–69% vs 45–52%), not by a warmer temperature band.

---

## 3. Weather tournament: WHEN do mushrooms come?
**The test:** real dates, Sep 2022 – Nov 2026, in two-week windows.
- Weather comes from the map's 9 km grid, spread to every square, so each area gets its own rain.
- **280 find spots in busy windows** (3+ finds).
- Each find's two weeks is ranked against other weeks at the same spot.
- Windows are weighted by **iNaturalist outings**: a week when people were out but found nothing counts more. This
  partly corrects for "finds follow people".
- **Side check:** summer and empty weeks should stay dark.

**Rounds:**

| round | question | best | lesson |
|---|---|---|---|
| 0 | baselines | calendar 78% (but unfair), tuned 75% | weather must beat "the usual season" |
| 1 | which weather signal knows WHEN? | first 10–15 mm autumn rain 72% | the **date** of the first rain beats any rain **amount** |
| 2 | fair calendar; window shape | first rain, wait 1 week 73% | a fair calendar is a coin toss on 2026; a short wait fits best |
| 3 | fair weight picks | temperature + season + first rain **80%** | beats tuned in all 4 years |
| 4 | local weather? sensitive? | same | one island-wide rain date costs 4 points; 10–20 mm all work |
| 5 | combine with the forest | forest × (0.5 + 0.5 × weather) | keeps the forest's WHERE skill and adds the timing |

**Findings:**
- **The first soaking rain of autumn starts the season.**
  - Before it: about 6 finds per 100 outings.
  - After it: 12–25 per 100, highest about 5–8 weeks later.
  - A 10–20 mm soak is enough.
- **Tree mushrooms come a little later** than the rest (small numbers).
- **Rain amounts alone know little.** Each new rain later in the season doesn't clearly bring a new flush.
- **Years differ, and only weather sees it.**
  - 2025: dry autumn, so the season came late (Dec–Jan).
  - 2026: wet end of September, so finds came in October.
- **Season × altitude is a WHEN signal**, so it moved from the forest part to the weather part.
- **Cold snaps and dry spells:** no clear effect.

---

## 4. The new map
`map = 100 × WHERE × (0.5 + 0.5 × WHEN)`
- **WHERE** = (0.25 × temperature + 0.10 × tree cover + 0.40 × mixed forest) / 0.75
  - Temperature uses the 4–10 °C band, so in practice it means "the right height for the time of year".
- **WHEN** = (season × altitude + first-rain window) / 2
  - First-rain window: 0 before the season's first 3-day soak of 15 mm+ (since 1 Sep).
  - Rises from 1 week after it, stays full to about 11 weeks, then fades over a month.
- **For the website:** "First good autumn rain in Troodos: 28 Sep. Mushrooms usually follow 1–3 weeks later.
  It's mushroom time."

---

## 5. How sure are we?
- **Sure enough:**
  - The forest-type map beats tuned and live on every check, including 185 village-level finds it never saw.
  - The first-rain rule beats tuned in every year.
  - A fair calendar (no weather) loses.
- **Not sure:**
  - 🥇 vs 🥈 forest (a tie).
  - The exact settings: many settings tie (a "flat top"). That's a good sign, but the data can't pick between them.
- **Weak spots:**
  - **2026 timing:** only +1 over tuned (86% vs 85%).
  - **Inside the season,** the map can't yet tell a good week from a quiet week (71%).
  - **Akamas and Paphos forest** need their own finds: when left out, the other areas don't predict them well.
- **Data limits:**
  - Only 104 GPS finds in the forest, and 318 find spots with real-date weather.
  - Weather from Sep 2022 only.
  - Finds follow where and when people walk. Corrected in part, not fully.

---

## 6. What you can look at
- **Viewers** (this Mac only). Start the server with `site/pipeline/.venv/bin/python experiments/sim-2026/viewer/serve.py`.
  - http://127.0.0.1:5191/typical.html: typical year, with 🏆 buttons for the top 3 forest maps and a "rank in forest"
    colouring.
  - http://127.0.0.1:5191/season.html: **play the season week by week** and watch areas light up after rain.
- **Pictures** (no find spots, safety banner on each):
  - `experiments/tournament/visuals/`:
    - `leaderboard_final.png`
    - `rounds_summary.png`
    - `maps_january_top.png`
    - `leaderboard_round1..4.png`
  - `experiments/weather-tournament/visuals/`:
    - `timeline.png`: rain → weeks → mushrooms
    - `leaderboard.png`
    - `autumn_2026.png`
- **Full details:**
  - Reports: `reports/TOURNAMENT-REPORT.md`, `reports/WEATHER-TOURNAMENT-REPORT.md`
  - Logs: `experiments/tournament/LOG.md`, `experiments/weather-tournament/LOG.md`
  - Every version's settings and scores: `experiments/tournament/versions.csv`, `experiments/weather-tournament/versions.csv`

---

## 7. Waiting for your decision
1. **Build forest × weather into the lab map** (local first, then the phone copy if you want).
2. **The live change** (`reports/LIVE-CHANGE-PROPOSAL.md`): it lists exactly what would change.
   - One choice in there: 15 mm (tested best), or 20 mm to match the existing "mushroom clock" text.
3. **Push** the lab commits to the public lab repo. They hold only code, totals and pictures; nothing is pushed yet.

Safety: **Conditions only. Never eat a wild mushroom based on this map, an app or an AI. Emergency 112 · Poison
Centre 1401.**
