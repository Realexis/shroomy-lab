# Typical-year test (28 Nov 2026)

**Main point: pooling all years helps a little, not a lot. There are only 54 usable finds, not hundreds. With them, the lab score beats the live score, and the weather year makes almost no difference.** Nothing was changed in the lab score or on the live site.

## What I did
- **Simulated a whole year** with the map's own scoring code and the 2018 forest layer. Each half-month got one map: the average of that window's daily scores.
  - **24 windows, not 26:** half-months (1–14 and 15–end) give plain labels like "1–14 Nov".
  - **Weather A (main):** last year, Sep 2025 – Aug 2026.
  - **Weather B:** the average of 3 years (Sep 2023 – Aug 2026). I averaged the three years' *maps*, not the raw rain, because averaged rain becomes light drizzle every day and breaks the rain rules.
  - **Summer weather:** I downloaded about 1,450 free calls, under the lab's caps, so the robot's allowance was safe.
- **Two scores:**
  - **Live:** the live score as it is today.
  - **Lab:** the 15% pine squares, plus a cooler best band (6–13 °C), no water gate and 2× shade.
- **Pooled finds:**
  - The same KEEP group as before, only good spots (within 500 m, not blurred) with an exact day, from any year.
  - Finds on the same day within 1 km count once.
  - **Result: 54 finds, which count as 45 events.** That is 41 main events plus 4 morel events, kept apart.
- **Finds per window** (main group):
  - Sep–Oct: 6
  - **Nov: 11**
  - **Dec: 12**
  - **Jan: 12**
  - Feb–Apr: 8
  - May–Aug: 1
  - Morels: Feb, Mar, Mar, May

## Results (win rate: 50% = coin toss)
**Finds inside the live forest** (25 events): 16 of the 41 main events fall outside the 2018 forest.

| Score, weather | vs random forest | vs random land | vs same spot, other times of year |
|---|---|---|---|
| Live, last year | 49% | 87% | 56% |
| Live, 3-yr avg | 43% | 85% | 62% |
| **Lab, last year** | **59%** | **89%** | **63%** |
| Lab, 3-yr avg | 57% | 88% | 66% |

1. **Does the map do better with pooled finds?**
   - A little. Inside the forest, the live score is now about a coin toss (49%); the old day-by-day test gave 40%.
   - The lab score does better (59%).
   - The ranges are still wide, roughly ±12 points.
2. **Live vs lab:**
   - **The lab wins.** Against random forest it scores +10 points, and the gain is bigger than the noise. On timing it gains +7, and on all finds against land +4.
   - It wins most in **mid-Nov to mid-Jan**: late Nov 54% vs 35%, Dec 16–28% vs 6–16%, early Jan 34% vs 27%.
   - Live is slightly ahead only in late Sep and late Feb (1–4 events each).
3. **Last year vs 3-year average:**
   - **It barely matters for WHERE**: within ±4 points, inside the noise.
   - For WHEN in the year, the 3-year average is a bit better (+4 to +6 points). One year's weather is noisier than the season's normal pattern.
4. **Winter only (Nov–Jan, 26 events, including finds outside the forest):**
   - The lab beats live: against random forest 34% vs 24%, and on time of year 61% vs 53% (both clear).
   - With the 3-yr average, the lab gets 66% on time of year.
   - Outside winter there are only 15 events, so no clear answer.
   - Morels: only 4 events, too few to judge.

## Confidence
- Lab better than live: **low–medium**. The gain is clear in the numbers, but the lab tweak was picked using outings from the same years and partly the same finds, so it looks a bit better than it really is.
- Weather year doesn't matter: **low–medium**.
- Winter result: **low**.

## Honest limits
- **54 finds**: pooling does not create new finds.
- **Pooling hides year-to-year weather**: a find from a wet year is scored on last year's weather.
- **Most finds are near trails**: Troodos, high and shady.
- **9 km weather.**
- **Summer windows score low by design**: the season factor is 0 in May–Aug, and there was only 1 summer find.

**Next (later):** swap in the canopy-atlas tree map with `--forest=PATH --tag=canopy` and re-run the same test.

Files: `experiments/typical-year/` (README, scripts, logs). Lab map: **"Typical year"** button (slider + Play, live/lab switch).
