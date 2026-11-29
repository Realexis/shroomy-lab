# Tournament of Maps 🏆🍄: round-by-round log

Lab only. **No scoring changed, nothing live changed.** Exact find spots stay on this Mac (`results/` is git-ignored).
Every version's settings and totals: `versions.csv`. Rebuild any round: `site/pipeline/.venv/bin/python experiments/tournament/run.py <round>`.

## The test (the same for every version)
- **Typical year inside the forest.** Finds from every year are put into one year (only place and date-in-year count).
  The map is every day 1 Dec 2025 – 28 Nov 2026 with real weather, averaged per **month** (12 maps) and per
  **two-week window** (26 maps).
- **Each find = a 25 m circle.** Its value = the best forest square it touches. It is ranked against 4,000 random
  forest circles in the same month / window. **50% = coin toss.** Top 10% = beats 90% of random circles.
- **Finds:** exact (65 spots, main) and exact + candidate (104, second check). Saprotrophs out. Lab 2018 forest.
- **Months / windows with fewer than 5 finds are left out** (so: 96 of 104 by month, 84 by window; exact: 54 and 32).
- **Fair fight:** every version is compared with **tuned** on the same finds (paired). Ranges = re-sampling outing days.
  Also: held-out 2026 finds (20; exact only 9), leave-one-year-out (5 folds), leave-one-area-out (5 areas, each find to
  the nearest public landmark: Troodos square, Stavros tis Psokas, Akamas, hills north of Limassol, Machairas).
- **Check:** the harness rebuilds the typical-forest maps exactly (tuned: max difference 0.00004 points) and gives
  live 50% / tuned 59% (exact + candidate, by month), as before.
- **What this test does NOT measure:** WHEN. Every version is ranked inside the same month, so only "where in the
  forest, this month" counts. A layer that is the same across the forest in a month cannot help here.

---

## Round 1 (29 Nov 2026): which of the 6 layers carry the signal?
**Plan.** Start from the clues: tuned beats live, but nobody knows which layer does the work. So:
- remove each layer from tuned, one at a time (6 versions): does it help?
- each layer alone (6): what does it know by itself?
- tree cover alone (new): finds had denser trees (46% vs 32%).
- habitat only (season × altitude + shade, no weather): how much does weather add?

**Results** (exact + candidate, by month; vs tuned = paired difference in points with range)

| version | exact | e + c | 2-week | vs tuned | label |
|---|---|---|---|---|---|
| Only tree cover | 58% | **62%** | 61% | +3 (−5..+11) | no real difference |
| Only temperature | 60% | **61%** | 61% | +2 (−5..+9) | no real difference |
| Tuned without season × altitude | 61% | **61%** | 62% | +2 (−0..+5) | no real difference |
| Tuned without rain 30 days | 59% | 60% | 62% | +1 | no real difference |
| Tuned without rain burst | 58% | 59% | 61% | +0 | no real difference |
| **Tuned (reference)** | 58% | **59%** | 61% | – | – |
| Tuned without shade | 57% | 58% | 60% | −1 | no real difference |
| Tuned without soil moisture | 56% | 58% | 60% | −1 (−2..−0) | a little worse (tiny) |
| Only soil moisture | 60% | 56% | 57% | −4 | probably worse |
| Only shade | 55% | 53% | 53% | −6 | probably worse |
| Tuned without temperature | 51% | 53% | 53% | **−6 (−11..−2)** | clearly worse |
| Habitat only | 49% | 50% | 49% | −9 | clearly worse |
| Only rain burst | 48% | 50% | 55% | −9 | clearly worse |
| Live | 48% | 50% | 54% | −9 | clearly worse |
| Only rain 30 days | 49% | 49% | 50% | −10 | clearly worse |
| Only season × altitude | 45% | 48% | 46% | −11 | clearly worse |

Per month and per area (exact + candidate, win rate):

| version | Dec | Jan | Feb | Mar | Apr | Oct | Nov | High Troodos | Paphos forest | Akamas | Limassol hills | East |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuned | 52 | 45 | 64 | 70 | 62 | 79 | 72 | 69 | 78 | 45 | 36 | 37 |
| only temperature | **63** | 47 | 51 | 50 | 68 | 82 | 74 | 71 | 71 | 21 | 40 | 54 |
| only tree cover | 53 | **59** | 70 | 53 | 79 | 68 | 67 | 72 | 81 | 37 | 35 | 45 |
| only soil moisture | 50 | **63** | 66 | 60 | 54 | 44 | 50 | 65 | 73 | 23 | 45 | 39 |
| finds (e + c) | 24 | 22 | 11 | 7 | 8 | 7 | 17 | 51 | 16 | 8 | 8 | 21 |

**Lessons**
1. **Temperature does almost all the work.** Alone it scores like the whole tuned map (61%). Take it out and the map
   drops to 53%. Because temperature follows height, it really says **"the right height for this month"**.
2. **Rain adds nothing to WHERE.** Both rain layers alone are a coin toss; removing them changes nothing. Rain is
   nearly the same across the forest in a month. (It may still matter for WHEN, which this test can't see.)
3. **Season × altitude slightly hurts.** Alone it is *worse* than a coin toss (48%); removing it gives +2. Its table
   (e.g. December: low and mid best) pulls against the temperature layer.
4. **Tree cover is a real new signal.** Alone it ties tuned (62%), it is the best layer in **January** (59% vs 45%),
   and it does not depend on height (vs tuned at the same altitude: +5). Soil moisture is also good in January (63%).
5. **Every version fails in the low areas** (Limassol hills 35–45%, East 31–54%) and wins in High Troodos and Paphos
   forest (65–81%). Part of this is probably **where people walk**, not mushrooms. Our "same altitude" check (3 bands)
   is too rough to tell.

**Probably luck / not sure:** the solo versions have wide ranges (±7 points). The 2026 held-out set is tiny (20 finds,
exact 9), so it can't separate versions yet. Soil's "−1" is steady but tiny.

**Next (Round 2), because of these lessons:** two new checks (same area; same height ±150 m, finer than 3 bands);
lean map without the useless layers; temperature + tree cover combos; is it the COLD band; a fair band pick; a warmer
Dec–Jan band; mixed forest; the rain rule. Real said go (29 Nov).

**Round 1 seen again with the new checks:** at the same height (±150 m), tuned drops to **55%** and temperature alone
to 55%, but **tree cover alone stays at 60%**. Same area changes little (tuned 59%). So tuned's lead is mostly height.

---

## Round 2 (29 Nov 2026): put the good layers together
**Plan** (from Round 1's lessons): 12 versions, each with one question (see `versions.py`). New checks for every
version: **same height** (only random circles within ±150 m of the find) and **same area** (only random circles in the
find's area). One fair pick: `tune.py` chose the temperature band on 2025-and-earlier finds only.

**Results** (exact + candidate, by month unless said; vs tuned = paired difference with range)

| version | exact | e + c | 2-week | vs tuned | same height | same area | 2026 held out | folds year / area | label |
|---|---|---|---|---|---|---|---|---|---|
| **Temperature + trees + mixed forest** | **65%** | **67%** | **67%** | **+8 (+2..+14)** | **65% (+10)** | **67%** | **72%** | 4/5 · 3/5 | **clearly better** |
| Temperature only, fair band + own Dec–Jan band | 69% | 65% | 63% | +5 (−3..+14) | 59% | 63% | 61% | 3/5 · 3/5 | maybe (luck?) |
| Temperature + trees + soil + shade | 62% | 64% | 64% | +5 (+0..+10) | 61% | 64% | 67% | 4/5 · 3/5 | clearly better (just) |
| Temperature + trees + soil | 62% | 64% | 64% | +5 (−0..+11) | 62% | 64% | 67% | 4/5 · 3/5 | maybe (luck?) |
| Temperature + tree cover | 61% | 64% | 63% | +5 (−1..+11) | 61% | 64% | 67% | 4/5 · 3/5 | maybe (luck?) |
| Temperature only, band picked fairly (0–8 °C) | 68% | 64% | 61% | +4 (−4..+13) | 59% | 61% | **60%** | 3/5 · 3/5 | maybe (luck?) |
| Lean: temperature + soil + shade | 62% | 62% | 63% | +3 (−1..+7) | 57% | 61% | 67% | 3/5 · 3/5 | no real difference |
| Tuned + tree cover | 59% | 62% | 63% | +3 (−1..+7) | 60% | 63% | 67% | 4/5 · 3/5 | no real difference |
| Tuned × tree cover | 59% | 62% | 63% | +3 (−2..+8) | 60% | 62% | 67% | 3/5 · 3/5 | maybe (luck?) |
| **Tuned (reference)** | 58% | 59% | 61% | – | 55% | 59% | 66% | – | – |
| Tuned + rain rule | 58% | 59% | 61% | −0 | 55% | 59% | 66% | 2/5 · 3/5 | no real difference |
| Temperature only, warmer band in Dec–Jan | 55% | 58% | 58% | −1 | 54% | 58% | 63% | 2/5 · 2/5 | no real difference |
| Temperature only, live band (8–18 °C) | 40% | 46% | 47% | **−14** | 48% | 45% | 60% | 0/5 · 3/5 | clearly worse |

Fair band pick (`tune.py`, train = 2025 and earlier): best 0–8 °C (train 62.8%; tuned's 4–10 °C band: 60.0%), again
at the **coldest edge** of the grid. A separate Dec–Jan band picked **0–6 °C: colder, not warmer**.

Per month and area (exact + candidate):

| version | Dec | Jan | Feb | Mar | Apr | Oct | Nov | High Troodos | Paphos forest | Akamas | Limassol hills | East | top 10% |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuned | 52 | 45 | 64 | 70 | 62 | 79 | 72 | 69 | 78 | 45 | 36 | 37 | 18% |
| temperature + trees + mixed | **60** | **59** | 67 | 59 | 78 | 81 | 78 | 81 | 80 | 34 | 36 | 51 | **31%** |
| temperature, fair cold band | 65 | 61 | 52 | 54 | 68 | 56 | 77 | 76 | 68 | 26 | 46 | 53 | 24% |

**Lessons**
1. **Trees add on top of temperature.** Temperature + tree cover = 64% (+5). Add a **mixed-forest bonus** (share of
   non-pine trees) and it reaches **67% (+8, range +2..+14)**: the first version that is clearly better than tuned.
   It holds at the **same height (+10)** and in the **same area (+9)**, so it is not just "go higher".
   About **1 find in 3** lands in its top 10% (chance: 1 in 10; tuned: about 1 in 5).
2. **December and January finally move:** 60% / 59% (tuned 52% / 45%). The winter fix was **forest structure**
   (denser, mixed trees), **not** a warmer temperature band (warmer Dec–Jan band: no gain).
3. **The cold band is essential** (live's 8–18 °C band alone: 46%). But "colder is better" is **suspicious**: the fair
   pick goes colder again, to the edge of the grid, yet on the **held-out 2026 finds the colder band is worse** than
   tuned (60% vs 66%). Most likely it follows where people walk (high Troodos). Don't push it colder.
4. **Simpler is fine.** Dropping season × altitude and both rain layers costs nothing (+3). The rain rule adds nothing
   to WHERE (it is nearly the same across the forest on a given day).
5. **Still failing: Akamas (≈34%) and the Limassol hills (≈36%)**, the low, dry, coastal areas. Area folds stay at 3/5
   for everyone. Nothing tested so far knows what makes a good spot there.

**Probably luck / not sure:** the mixed-forest idea came from a report that looked at all finds (2026 too), so its
2026 score (72%) is not fully clean. Its ramp (0–40% non-pine) is my first guess, not tuned. Ranges are still wide.

**Next (Round 3), because of these lessons:** test whether the winner is real and find its simplest shape: mixed
alone; without temperature; fair weights and fair tree settings; oak vs other broadleaf; 50 m trees; + soil, shade,
cold band, valleys. Real said go (29 Nov).

---

## Round 3 (29 Nov 2026): is the winner real, and what is its simplest shape?
**Plan:** 11 versions around the Round 2 winner (temperature 0.25 + tree cover 0.25 + mixed 0.15). Two fair picks
(`tune.py 3`, 2025-and-earlier finds only): weights (best: trees 0.10, mixed 0.40) and the tree / mixed ramps (best:
tree cover 30–100%, non-pine 10–50%). New layers: oak share, other-broadleaf share, and the tree layers read from the
**50 m** tree map (weather stays 250 m; a circle takes its best 50 m cell).

**Results** (exact + candidate by month unless said)

| version | exact | e + c | 2-week | vs tuned | same height | same area | 2026 held out | folds year / area | label |
|---|---|---|---|---|---|---|---|---|---|
| **Winner, weights picked fairly** (mixed 0.40, trees 0.10) | **70%** | **70%** | **70%** | **+11 (+4..+18)** | 63% | 68% | **78%** | **5/5 · 4/5** | clearly better |
| Winner, tree settings picked fairly | 67% | 69% | 68% | +9 (+3..+16) | **67%** | **70%** | 73% | 5/5 · 3/5 | clearly better |
| Winner with the fair cold band | 67% | 68% | 66% | +9 | 64% | 68% | 69% | 4/5 · 3/5 | clearly better |
| Winner with trees at 50 m | 68% | 67% | 67% | +8 | 64% | 67% | 70% | 4/5 · 4/5 | clearly better |
| Winner + soil / + valleys | 65–66% | 67% | 67% | +8 | 65% | 67–68% | 71–72% | 4/5 · 3–4/5 | clearly better |
| *Round 2 winner (temp + trees + mixed)* | 65% | 67% | 67% | +8 | 65% | 67% | 72% | 4/5 · 3/5 | clearly better |
| Winner + shade | 64% | 66% | 66% | +7 | 64% | 67% | 72% | 4/5 · 3/5 | clearly better |
| Temperature + trees + OTHER broadleaf | 63% | 66% | 66% | +7 | 65% | 67% | 72% | 4/5 · 4/5 | clearly better |
| Trees + mixed (no temperature) | 62% | 66% | 65% | +7 (−1..+15) | 63% | 65% | 73% | 4/5 · 3/5 | maybe (luck?) |
| Temperature + trees + OAK | 64% | 65% | 65% | +6 | 63% | 65% | 68% | 4/5 · 3/5 | clearly better (just) |
| Only mixed forest | 67% | 65% | 64% | +6 (−4..+15) | 59% | 62% | 77% | 4/5 · 4/5 | maybe (luck?) |
| **Tuned (reference)** | 58% | 59% | 61% | – | 55% | 59% | 66% | – | – |

Per month and area (exact + candidate):

| version | Dec | Jan | Feb | Mar | Apr | Oct | Nov | High Troodos | Paphos forest | Akamas | Limassol hills | East | top 10% |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuned | 52 | 45 | 64 | 70 | 62 | 79 | 72 | 69 | 78 | 45 | 36 | 37 | 18% |
| Round 2 winner | 60 | 59 | 67 | 59 | 78 | 81 | 78 | 81 | 80 | 34 | 36 | 51 | 31% |
| **winner, fair weights** | **66** | **62** | 62 | 71 | 72 | 87 | 83 | 79 | 66 | **62** | **47** | **65** | 22% |
| only mixed forest | 60 | 64 | 53 | 69 | 59 | 79 | 76 | 69 | 49 | **79** | 56 | 65 | 20% |
| finds (e + c) | 24 | 22 | 11 | 7 | 8 | 7 | 17 | 51 | 16 | 8 | 8 | 21 | |

**Lessons**
1. **Mixed forest is the strongest single layer.** "How much of the canopy is NOT pine" alone scores 65% (exact 67%),
   and it is the first layer that works in the **low areas** where everything else failed (Akamas 79%, East 65%).
2. **The fair pick leans on mixed forest.** With weights picked on 2025-and-earlier finds only (mixed 0.40, tree cover
   0.10, temperature 0.25): **70% (+11, range +4..+18)**, every month 62% or more, it beats tuned in **all 5 years** and
   **4 of 5 areas**, and it is the first version that is **not a coin toss in the low areas** (Akamas 62%, East 65%).
3. **Temperature now adds little.** Trees + mixed without temperature: 66% vs 67% with it. Temperature's job was mostly
   "the right height", and the forest layers now carry most of that.
4. **It is "not pine", not one tree.** Oak (65%) and other broadleaf (66%) each work about as well as all non-pine
   together. 50 m trees, soil, shade, valleys and a colder band add **nothing** (±1): simpler wins.
5. **Tree cover vs mixed pull in different places:** tree cover favours High Troodos and Paphos forest (dense pine);
   mixed favours the low areas. Together they cover more of the island.

**Probably luck / not sure:** both fair picks stopped at the **edge of their grids** (mixed weight 0.40 = the largest
tried; tree cover 30–100% = the strictest), so the best may lie further out. The mixed idea was first seen on all
finds (2026 too). 2026: 78% vs 66% for tuned, but the range is −5..+30 (20 finds); on the **9 exact 2026 finds** tuned
is actually a bit higher (80% vs 75%). **Mixed forest might also be where people walk** (shady stream paths): not tested yet.

**Next (Round 4), because of these lessons:** widen the fair grid, try the simplest shapes, test the walker
explanation, look at which pine, re-pick leaving out each area. Real said go (29 Nov). Then the final.

---

## Round 4 (29 Nov 2026): last exploration: simplest shape, walkers, which pine
**Plan:** 6 versions + 3 checks. New check for every version (all rounds re-run with it): **same access**: each find
is ranked only against forest squares as far from a road / track / footpath (bands: <100 m, 100–250, 250–500,
500 m–1 km, >1 km; OpenStreetMap from `sim-2026/access.py`). New layers: share of the canopy that is **not Calabrian
pine**, **black pine**, **golden oak** (2025 tree map, 250 m). Fair picks over a wider grid (`tune.py 4`).

**Walkers, first look:** finds hug paths: 87% of find spots are within 100 m of a road or path (forest: 55%). Non-pine
share is only a little higher near paths (22% vs 17–19% further away).

**Results** (exact + candidate by month unless said)

| version | exact | e + c | 2-week | vs tuned | same height | same area | same access | 2026 | folds year / area | label |
|---|---|---|---|---|---|---|---|---|---|---|
| **Leader with "not Calabrian pine" instead of mixed** | **72%** | **72%** | **71%** | **+13 (+5..+21)** | **67%** | **71%** | **71%** | 77% | 5/5 · 4/5 | clearly better |
| Leader + black pine bonus | 72% | 72% | 71% | +12 (+5..+20) | 64% | 70% | 70% | 78% | 5/5 · 4/5 | clearly better |
| Wider fair pick (with temperature) | 70% | 70% | 69% | +11 | 64% | 69% | 69% | 78% | 5/5 · 4/5 | clearly better |
| *Round 3 leader (fair weights)* | 70% | 70% | 70% | +11 | 63% | 68% | 68% | 78% | 5/5 · 4/5 | clearly better |
| Temperature + mixed (2 layers) | 70% | 68% | 68% | +9 | 60% | 65% | 66% | 78% | 4/5 · 4/5 | clearly better |
| Trees + mixed, picked fairly (NO weather) | 66% | 68% | 67% | +9 | 64% | 65% | 68% | 78% | 4/5 · 4/5 | clearly better |
| Leader with golden oak instead of mixed | 66% | 65% | 64% | +5 | 57% | 63% | 63% | 68% | 4/5 · 3/5 | maybe (luck?) |
| **Tuned (reference)** | 58% | 59% | 61% | – | 55% | 59% | 59% | 66% | – | – |

Per month and area (exact + candidate):

| version | Dec | Jan | Feb | Mar | Apr | Oct | Nov | High Troodos | Paphos forest | Akamas | Limassol hills | East | top 10% |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuned | 52 | 45 | 64 | 70 | 62 | 79 | 72 | 69 | 78 | 45 | 36 | 37 | 18% |
| Round 3 leader | 66 | 62 | 62 | 71 | 72 | 87 | 83 | 79 | 66 | 62 | 47 | 65 | 22% |
| **not Calabrian pine** | **68** | **69** | 60 | 67 | 70 | **92** | 83 | **85** | 66 | 56 | 45 | 64 | **30%** |
| no weather (trees + mixed) | 61 | 64 | 66 | 70 | 76 | 82 | 77 | 79 | 68 | 68 | 40 | 55 | 29% |

**Checks**
- **Wider fair grid = a flat top.** 80 settings with temperature: the best 5 all score 67.8–67.9% on the old finds
  (the Round 3 leader is one of them). So the exact numbers hardly matter, as long as **mixed weighs more than tree
  cover**. The edge worry from Round 3 is gone.
- **Leave one area out** (re-pick on 2025-and-earlier finds of the other 4 areas, then score the left-out area):
  the re-picked map beats tuned in **3 of 5 areas** (High Troodos 73 vs 70, Limassol hills 48 vs 40, East 55 vs 38),
  loses in Paphos forest (67 vs 79) and Akamas (35 vs 44). Picks change with the area left out (mixed 0.15–0.40).

**Lessons**
1. **It's Calabrian pine that the finds avoid**, not pine in general. Scoring "share of the canopy that is NOT
   Calabrian pine" gives the best map so far: **72% (+13, range +5..+21)**, same height 67%, top 10% hit rate 30%.
   Black pine as an extra bonus does the same (72%).
2. **Walkers don't explain it.** Ranked only against forest equally far from a road or path, the leaders keep their
   lead (+9 to +12). Finds DO hug paths (87% within 100 m), but so do the random forest spots they are compared with.
3. **Weather adds only ~2 points to WHERE.** Trees + mixed with no weather at all: 68%. Temperature mostly says
   "the right height for the month"; the forest itself says most of the rest. Weather is for WHEN, not WHERE.
4. **The settings sit on a flat top**: many weight mixes tie. Good sign (not a lucky knife-edge), but it also means
   the data can't tell the fine settings apart.
5. **Areas still disagree.** Left out, Akamas and Paphos forest are not well predicted by the other areas. Each area
   has its own forest; 104 finds can't learn all five.

**Probably luck / not sure:** "not Calabrian" scores best in **High Troodos (85%)**, where black pine grows only above
1,200 m: part of its gain may be height again (same height still +12, so not all). On the **9 exact 2026 finds**
tuned is still slightly ahead (80% vs 73–77%). Lessons are getting smaller (+2 per round): **time for the final.**

**Next: the final** (see the plan sent to Real; run only after Real says go).

---

## The final (29 Nov 2026)
**Finalists:** live, tuned, mixed forest (Round 3 leader), not Calabrian pine (Round 4 leader), forest only (no
weather). Every check so far + one new: the **185 village-level finds** (museum / DNA / papers, place known to 1–5 km,
`typical-forest/run.py` near test), never used by any round.

| finalist | exact | e + c | 2-week | village-level (185) | vs tuned |
|---|---|---|---|---|---|
| 🥇 Not Calabrian pine | 72% | 72% | 71% | 70% (65–75) | +13 (+5..+21) |
| 🥈 Mixed forest | 70% | 70% | 70% | **71%** (66–76) | +11 (+4..+18) |
| 🥉 Forest only, no weather | 66% | 68% | 67% | 68% (63–73) | +9 (+2..+18) |
| Tuned | 58% | 59% | 61% | 57% (50–64) | – |
| Live | 48% | 50% | 54% | 51% (45–58) | −9 |

**Lessons:** the village-level finds confirm the forest-type maps (+13 to +14 over tuned on finds never seen). 🥇 and
🥈 are a tie. New weak spot by two-week windows: mid-January to February (46–55%, 6–9 finds per window). New rounds
now teach only small things, so the tournament stops here. Report: `reports/TOURNAMENT-REPORT.md`.

## Re-run with OUR tree map as the forest outline (29 Nov 2026)
All rounds re-run on the OLD 2018 outline and on OUR tree map (15% tree cover). The recipe does not change; OURS wins the
head-to-head by about +7 for every recipe (mostly 2026 and the west). Log: `experiments/forest-outline/LOG.md`, report:
`reports/FOREST-OUTLINE-REPORT.md`. This file and its versions.csv are unchanged (the old 2018-outline runs).
