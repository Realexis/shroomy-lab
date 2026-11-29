# Tournament of Maps 🏆🍄 (29 Nov 2026)

**Main point: the forest TYPE tells us where finds are much better than the weather does.**
- **Champion: "not Calabrian pine"**: temperature + tree cover + how much of the canopy is **not Calabrian pine**.
  **72%** vs tuned 59% vs live 50% (104 GPS find spots).
- **Runner-up: "mixed forest"** (non-pine share instead): **70%**. The two are a **tie** within luck.
- **On 185 village-level finds that no version had ever seen**, they score **70–71%** (tuned 57%, live 51%).
  This is the strongest proof in the tournament.
- **Rain adds nothing to WHERE.** A map with **no weather at all** (only trees + mixed forest) scores **68%**.

Lab only. **No scoring changed, nothing live changed.** Real decides after reading. Exact find spots stay on this Mac;
this report shows totals only. 4 rounds, **45 versions**, 1 final.

## Leaderboard (the final)
Win rate = how often a real find beats a random forest spot in the same month (**50% = coin toss**).
"Top 10%" = share of finds in the version's best 10% of forest (chance: 10%).

| | version | exact (65) | exact + cand. (104) | 2-week windows | top 10% | village-level (185, never seen) | vs tuned (paired) | how sure |
|---|---|---|---|---|---|---|---|---|
| 🥇 | **Not Calabrian pine** (temp 0.25 + trees 0.10 + not-Calabrian 0.40) | **72%** (64–79) | **72%** (67–77) | 71% | **30%** | **70%** (65–75) | **+13** (+5..+21) | **high-ish**: clear, but a tie with 🥈 |
| 🥈 | **Mixed forest** (temp 0.25 + trees 0.10 + mixed 0.40; weights picked fairly) | 70% (63–77) | 70% (65–75) | 70% | 22% | **71%** (66–76) | +11 (+4..+18) | **high-ish** |
| 🥉 | **Forest only, no weather** (trees 0.25 + mixed 0.40) | 66% (57–75) | 68% (63–74) | 67% | 29% | 68% (63–73) | +9 (+2..+18) | medium |
| | Tuned (the lab's score today) | 58% (48–67) | 59% (52–66) | 61% | 18% | 57% (50–64) | – | reference |
| | Live (the site's score) | 48% (38–57) | 50% (43–58) | 54% | 7% | 51% (45–58) | −9 (−15..−4) | coin toss |

**Best and worst months** (exact + candidate, months with 5+ finds):

| version | Dec | Jan | Feb | Mar | Apr | Oct | Nov | best | worst |
|---|---|---|---|---|---|---|---|---|---|
| 🥇 Not Calabrian pine | 68 | 69 | 60 | 67 | 70 | **92** | 83 | Oct 92% | Feb 60% |
| 🥈 Mixed forest | 66 | 62 | 62 | 71 | 72 | **87** | 83 | Oct 87% | Jan/Feb 62% |
| 🥉 Forest only | 61 | 64 | 66 | 70 | 76 | 82 | 77 | Oct 82% | Dec 61% |
| Tuned | 52 | **45** | 64 | 70 | 62 | 79 | 72 | Oct 79% | Jan 45% |
| Live | **33** | 43 | 66 | 81 | 43 | 67 | 56 | Mar 81% | Dec 33% |

**Every check, the champion vs tuned** (exact + candidate, months):

| check | 🥇 | 🥈 | tuned | what it rules out |
|---|---|---|---|---|
| main test | 72% | 70% | 59% | |
| same height (±150 m) | **67%** | 63% | 55% | "it just likes the right altitude" |
| same area | **71%** | 68% | 59% | "it just likes the areas people visit" |
| same access (as far from road / path) | **71%** | 68% | 59% | "it just likes spots near paths" |
| beats tuned, year by year | 5 of 5 | 5 of 5 | – | one lucky year |
| beats tuned, area by area | 4 of 5 | 4 of 5 | – | one lucky area |
| 2026 finds (held out, 20) | 77% | 78% | 66% | tuning on the test (range −6..+29: too few to be sure) |
| exact 2026 finds (9) | 73% | 75% | **80%** | (tuned slightly ahead on these 9) |

## What we learned about the mushrooms (plain words)
1. **Where the finds are is mostly about the forest, not the weather.** Inside one month, the weather is almost the
   same across the forest, so it can't say which part of the forest is better. The forest can.
2. **Finds avoid pure Calabrian pine.** They sit where the canopy is **mixed**: oak, other broadleaf trees, or black
   pine up high. Oak alone and other broadleaf alone work about equally well, so it is "not only Calabrian pine",
   not one special tree. (This is what the data shows; it does not say which mushrooms grow with which tree.)
3. **Denser trees help a bit** (finds have 46% tree cover in their circle, random forest 32%). Mixed matters more.
4. **The cold preference is mostly "the right height for the month"** and partly where people walk. A fair pick on
   older finds keeps asking for colder bands, but the held-out 2026 finds don't follow. So: keep the tuned band, don't
   push colder.
5. **December and January are no longer a coin toss** (68–69% with the champion, tuned 45–52%). The winter fix was
   the **forest type**, not a warmer band.
6. **Rain says nothing about WHERE**: both rain layers alone are a coin toss, and the Loizides rain rule (first
   mushrooms 18–20 days after 20 mm) adds nothing here. Rain is still likely to matter for **WHEN**, which this test
   does not measure.
7. **Every area is a bit different.** Leave one area out, re-pick, and the map beats tuned in only 3 of 5 areas.
   Akamas and Paphos forest each need their own finds to learn from.

## How sure are we?
- **Sure enough:** the forest-type maps beat tuned and live. They win on the main test, at the same height, in the
  same area, as far from paths, in all 5 years, and on **185 village-level finds they never saw**.
- **Not sure:** which of 🥇 and 🥈 is better (2 points apart, ranges overlap a lot). The exact weights (a flat top:
  many weight mixes tie). The 2026 check (20 finds; on the 9 exact ones tuned is slightly ahead).
- **Probably luck:** any single month or two-week window. By two-week windows, **mid-January to February** is the new
  weak spot for the winners (46–55%; tuned 64–71%), on 6–9 finds per window.
- **Honest caveat:** the "mixed forest" idea came from an earlier report that looked at all finds, 2026 included. The
  village-level finds are the clean check, and they agree.

## How the tournament worked
- **The test (same for every version):** typical year inside the lab's 2018 forest. Finds from every year squeezed into
  one year; real weather 1 Dec 2025 – 28 Nov 2026; one map per month (12) and per two-week window (26). Each find =
  25 m circle (best forest square it touches), ranked against 4,000 random forest circles. Months / windows with fewer
  than 5 finds left out. Main: 65 exact spots; second: 104 exact + candidate. Saprotrophs out.
- **Fair fight:** every version compared with tuned on the same finds (paired); settings picked only on 2025-and-earlier
  finds; 2026 held out; leave one year out; leave one area out; same height / area / access checks added as the rounds
  taught us we needed them. Simpler wins ties.
- **Rounds** (each round's lessons designed the next; full log: `experiments/tournament/LOG.md`):

| round | question | versions | best | lesson |
|---|---|---|---|---|
| 1 | which of the 6 layers carry the signal? | 14 | tree cover alone 62% | temperature does the work; rain nothing; season × altitude hurts; tree cover is new signal |
| 2 | put the good layers together | 12 | temp + trees + mixed 67% | mixed forest helps; Dec–Jan move; "colder" follows walkers |
| 3 | is the winner real, simplest shape? | 11 | mixed forest, fair weights 70% | "not pine" is the strongest layer; works in low areas |
| 4 | simplest shape, walkers, which pine | 6 | not Calabrian pine 72% | it's Calabrian pine; walkers don't explain it; weather adds ~2 points |
| final | 5 finalists + village-level finds | 5 | 🥇 72% / 🥈 71% (village) | confirmed on finds never seen |

## Look at it
- **Local viewer (this Mac only):** `site/pipeline/.venv/bin/python experiments/sim-2026/viewer/serve.py`, open
  http://127.0.0.1:5191/typical.html. New 🏆 buttons flick between the top 3 month by month; "Colour: rank in forest
  this month" shows exactly what the test measures (the versions use different score scales).
- **Pictures for Instagram** (no find spots, safety banner on each): `experiments/tournament/visuals/`
  `leaderboard_final.png`, `rounds_summary.png`, `maps_january_top.png`, `leaderboard_round1..4.png`.

## Limits
- One year of weather for all years' finds: this tests "the usual month", not each year's real weather.
- 104 GPS find spots on ~80 outing days; 5–24 per month. Finds are where people walk (87% within 100 m of a road or
  path; checked, and the result holds).
- Tree types come from the 2025 tree map (250 m summaries); the forest outline is the 2018 one.
- Only WHERE is tested, not WHEN. A map for the site needs both, so the weather layers should not simply be dropped.

## If Real wants a next step (not done)
1. Put the champion's forest layer into the **lab** score (keep the weather for WHEN), side by side with tuned, and
   watch this winter's new finds.
2. A **WHEN** tournament: same idea, but rank each find's day against other days at the same spot.

Files: `experiments/tournament/` (harness, versions, rounds, final, log, `versions.csv` with every version's settings
and totals). Kept on this Mac only: `experiments/tournament/results/` and the viewer data.
