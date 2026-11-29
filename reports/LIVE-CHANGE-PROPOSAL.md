# Live-site change proposal: forest × weather (NOT applied, waiting for Real's yes)

**What changes for visitors, in one line:** the map score becomes **forest × weather**. Mixed, dense forest at the
right height lights up **1–2 weeks after the first soaking autumn rain** in that area, and fades about 3 months later.

Nothing below has been done on the live site. Nothing was written to the live repo. This is the exact list of changes.

## 1. The score formula
| | live today | proposed |
|---|---|---|
| formula | weighted sum of 6 layers × water gate | `100 × WHERE × (0.5 + 0.5 × WHEN)` |
| WHERE (0..1) | – | (0.25 × temperature + 0.10 × tree cover + 0.40 × mixed forest) / 0.75 |
| WHEN (0..1) | – | (season × altitude + first-rain window) / 2 |
| temperature band | best 8–18 °C (0 at 3, 24) | best 4–10 °C (0 at 1, 16) |
| rain over 30 days | 20% of the score | **not in the score** (still shown on cards) |
| rain burst | 15% | **not in the score** (still shown) |
| soil moisture | 15% | **not in the score** (still shown) |
| shade | 10% | **not in the score** |
| water gate | on | **off** (the first-rain window does its job) |
| first-rain window | clock text only | **in the score**: 0 before the season's first 3-day soak of 15 mm+ (since 1 Sep, ending on a wet day); rises over 7 days starting 1 week after it; full until day 75; fades to 0 by day 105 |

**Expected effect** (lab tests, reports/TOURNAMENT-REPORT.md + WEATHER-TOURNAMENT-REPORT.md):

| test | live | tuned | proposed |
|---|---|---|---|
| WHERE inside the forest | 50% | 59% | 68% |
| WHEN | 70% | 75% | 80% |
| village-level finds | 51% | 57% | 72% |

## 2. Files that would change on the live site (Realexis/cyprus-mushroom-finder)
1. `config/scoring.yaml`:
   - the temperature band
   - `water_gate.enabled: false`
   - a new `where:` section (as in the lab)
   - a new `when:` section: first-rain mm 15, wait 7, full to 75, fade 30, strength 0.5
2. `pipeline/shroomy/score/where.py`: **new**, a copy of the lab file.
3. `pipeline/shroomy/score/today.py`: compute WHERE and WHEN.
   - The first-rain date comes from the **existing mushroom clock** (`clock.py` already finds the season's first soak
     per square). Only its threshold would differ: 15 mm vs the clock's 20 mm.
   - 20 mm scored almost the same in the lab (78% vs 80%). Using 20 mm would keep the clock text and the score telling
     the same story. **Your choice.**
4. `pipeline/shroomy/export/web.py` and `score/species.py`:
   - The score now comes from the new formula, not from the 6-layer weighted sum.
   - Species filters: multiply by WHERE × WHEN in the same way.
5. **New data file** `data/processed/trees_250m.tif` (about 3 MB), made from the 2025 tree map (the lab has it).
   The live robot would need it in its data folder.
6. Web cards (`web/src/...` + `i18n/en.ts`, `el.ts`):
   - "Why this score": replace the 6 layer bars with 3 lines: **Forest** (mixed / dense), **Height and season**,
     **Season started by rain** ("first soaking rain 28 Sep, 6 weeks ago").
   - Rain, soil and shade stay as information.
7. Greek text for the new lines (needs a translation check).

## 3. What visitors would notice
- Before the first good autumn rain (e.g. a dry September), the map stays **dark** everywhere.
- After it, the areas that got the rain light up **1–2 weeks later**. Other areas wait for their own rain.
- **Mixed and denser forest** ranks above pure Calabrian pine in the same area.
- Rain amount on the day matters less. The card tells the story: "first soaking rain here on …, N weeks ago".

## 4. Risks
- 2026 timing: only +1 over tuned on the held-out year. The gain is mostly from 2023–24.
- Inside the season, the map can't yet tell a good week from a quiet week (71%).
- The tree map is from 2025: new fires make it out of date (burned squares are already cut, as today).

## 5. Steps if Real says yes
1. Build it into the **lab** map first (local + phone copy), and look at it for a few days.
2. Then prepare the live commit on a branch, with a diff for Real to read before anything merges. **Real's yes is
   needed at each step.**
3. Undo: the live repo's previous commit. The lab keeps tags `lab-score-old` and `lab-score-tuned`.
