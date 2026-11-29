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

**Next (Round 2) — because of these lessons:** see the plan in the report to Real; run only after Real says go.
