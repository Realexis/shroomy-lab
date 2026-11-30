# Re-score check: every tournament version on the bigger finds database (30 Nov 2026)

**Main point: the leaderboard holds.** I re-scored every version with its settings frozen (no re-tuning), on our
tree map at 15% (what staging uses).
- The winners stay on top in all three tests.
- On **1,021 village / area records the tournaments never saw**, the winners score **72–74%**, with tight ranges.
- Tuned scores 60% and live 54%.
- The only flip is on a tiny "new only" WHEN set. It is **luck**.

Lab only: staging and live are untouched. Exact find spots stayed in `experiments/rescore/results/` (git-ignored).

## How many new records pass the filters
I used the same filters as before: saprotrophs out of WHERE, the same tiers, the same 1–5 km circles.
- **Precise (exact + likely exact): no new records.**
  - The 480 "where+when" records are the **same 440** the tournaments already used, plus **40 photo-checked "any
    mushroom" rows** (no species name). The old filters always left that tier out.
  - With the 40 added, there are 136 find spots inside the forest (121 before). Only 20 of the 40 are inside the
    forest, and only **5 fall in months that can be scored**.
- **Rough (village / area): the real growth.**
  - **1,804 records pass** (278 before). Of these, **1,526 are new**, mostly from Loizides' papers.
  - With saprotrophs out: **1,208 scored** (187 before), **1,021 never seen**.
- **WHEN (2022 onwards):**
  - **367 spots in busy windows** (280 before).
  - New ones: the 40 village / area records with a day, and the 2022+ "any mushroom" rows.
  - **39 never-seen spots** in busy windows, from only 8 windows. Most are from 2026.

## Old vs new
- **Old** = as published (2018 forest outline).
- **Old data, ours15** = the same old finds on our outline: only the outline changed.
- **New** = all records that pass.
- **New only** = only records the tournaments never saw.

Win rate (50% = coin toss), with the range. The rank is among 53 WHERE versions and 57 WHEN versions.

| version | precise: old → old data, ours15 → **new** | rough: old (185) → old data, ours15 → **new** (1,208) | rough **new only** (1,021) | WHEN: old → **new** (367) | WHEN new only (39) |
|---|---|---|---|---|---|
| 🥇 Not Calabrian pine | 72 → 70 → **68** (62–73), #1 | 70 → 68 → **72** (70–75), #1 | **74** (72–76) #1 | – | – |
| Black pine bonus | 72 → 70 → **68**, #2 | – → 69 → **72**, #2 | **74** #2 | – | – |
| 🏆 Forest × weather (final) | – → 67 → **65**, #13 | 72 → 69 → **72**, #3 | **73** #6 | 80 → **78** (74–81), #6 | 70 (55–90) |
| 🥈 Mixed forest | 70 → 68 → **66**, #4 | 71 → 68 → **71**, #4 | **72** #7 | 71 → **69** | 62 (44–86) |
| Forest only, no weather | 68 → 67 → **66**, #6 | 68 → 64 → **67**, #14 | **68** | – | – |
| WHEN winner: temperature + season + first rain | – | – | – | 80 → **78** (74–81), **#1** | 71 (57–89) |
| No frost in the last 7 days | – | – | – | 59 → **59**, #55 | **81** (78–83), #1 ⚠️ |
| Tuned (lab before) | 59 → 58 → **56** | 57 → 55 → **59** | **60** | 75 → **72** | 66 |
| Live | 50 → 51 → **51** | 51 → 49 → **53** | **54** | 70 → **67** | 68 |

The full table, with all 168 version × test rows and settings, is in `experiments/rescore/versions.csv`.

## Does the order stay the same?
- **Yes.** Rank agreement, old vs new (1 = the same order):
  - precise **0.99**
  - rough **0.97**
  - WHEN **0.99**
- **The winner stays on top:**
  - **Precise:** not Calabrian pine #1.
  - **Rough:** not Calabrian pine #1, and also #1 on the never-seen records.
  - **WHEN:** temperature + season + first rain #1.
  - **Forest × weather** stays in the top group everywhere.
- **Small moves inside the top group are ties, not flips.** On the new precise data (paired):
  - not Calabrian − mixed forest = +1 (−1..+3)
  - mixed forest − forest × weather = +1 (−1..+2)
  - Forest × weather and mixed forest both beat tuned by +9 to +10 (+3..+16): **real**.
- **The village / area records agree with the GPS finds.** New-only rank vs all-new rank: 0.99.

## Anything that flips? Real or luck?
- **WHEN, new-only: "no frost in the last 7 days" comes first (81%). It is luck.**
  - It rests on 39 spots from 8 two-week windows and 16 outing days, mostly 2026.
  - Paired vs the WHEN winner: **+10, range −10 to +25** (could be anything).
  - On all 367 new WHEN spots, it **loses clearly: −19 (−24..−14)**. Alone it ranks #55 of 57.
- **Precise new-only (5 scorable finds):** too few to read. All ranges cross 50%.

## Honest notes
- The precise column drops 4 points for every version, but the order doesn't change:
  - 2 points come from switching to our outline (tougher random spots).
  - 2 more come from adding the 15 "any mushroom" finds.
- The rough test rises by about the same amount (+3 to +4) for every version. It's the record set that changed, not
  one version.
- Calendar versions keep the calendar learned from the old finds (frozen).

## For later (not done): adding weather from 2007–2021
- **Why:** 46 precise records and **1,548 village / area records with a day** fall in 2007–2021. That would grow the
  WHEN test about 5×.
- **Which data:**
  - The map's own model (ECMWF IFS, from Open-Meteo's historical-forecast service) is what we have from Aug 2022.
    It probably does not reach back to 2007: check with one call first.
  - For 2007–2021, the Open-Meteo **archive** (ERA5 / ERA5-Land reanalysis) is the likely source. It's a different
    model, so we'd first compare it with IFS over 2022–2026 and correct the bias (rain especially). Soil moisture is
    on a different scale too.
- **Calls:** the same 128 points and 4 variables as before, using the lab's own cost rule
  (points × variables ÷ 10 × days ÷ 14):
  - The 5 seasons we have cost **5,339 call units**.
  - 15 seasons, Sep–Apr: **about 16,000 units**.
  - Whole years: **about 24,000 units**.
- **Time:** the lab caps itself at 4,000 units a day and 1,500 an hour, to leave room for the live robot. That's
  **4 days (seasons) to 6 days (whole years)** of short runs. The fetch script caches everything, so it can stop and
  restart.
- **Size:**
  - Raw cache about **360 MB** (the current 5 seasons take 121 MB). It can be deleted after packing.
  - Packed weather files about **3 MB**.
- **Cost:** €0 on the free tier. The free tier is for non-commercial use: check that the lab still counts as that.
- **Work after the download:**
  - a bias check against 2022–2026
  - re-building the WHEN data (minutes)
  - re-scoring every version (minutes)

## Files
- Code:
  - `experiments/rescore/finds_new.py`: reads the export with the old filters
  - `experiments/rescore/rescore.py where|rough|when`
- Log: `experiments/rescore/LOG.md`.

Safety: **Conditions only. Never eat a wild mushroom based on this map, an app or an AI. Emergency 112 · Poison
Centre 1401.**
