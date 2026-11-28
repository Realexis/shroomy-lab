# New tree map test (29 Nov 2026)

**Main point: the new 2025 tree map does NOT predict finds better than the old 2018 forest layer.** With a 15% tree-cover cut-off it scores about the same in both tests. With a 25% cut-off it does worse, because it drops finds from the forest. The tree map's real gain is a much sharper picture of where the trees are. That picture is now on the lab map as **"Trees 50 m"**. Nothing changed in the scoring or on the live site.

## Why the square counts differ (47,551 vs 28,000)
- **Different things are being counted:**
  - **Old rule:** a square is forest if **25% of its 10 m pixels** are labelled "forest" in Copernicus 2018. A pixel gets that label even when trees cover only part of it.
  - **New map:** counts the **share of the ground actually under tree canopy**.
- Inside the 2018 "forest" pixels, the new map sees only **41% canopy** on average. So a square with 25–50% "forest pixels" has a typical canopy of just **13%**, which fails a 25% canopy rule.
- **Our numbers:**
  - The old rule gives **44,511** squares.
  - The lab adds **3,040** squares that are 15–25% forest and mostly pine (experiment 05). Total **47,551**.
- **The tree project's 34,207:**
  - I can't reproduce it either.
  - It is close to what our rule gives at "half the square" instead of "a quarter" (33,681), so they probably used a stricter cut-off.
- **The new map at 250 m:**
  - **27,996** squares at 25%+ canopy and **39,207** at 15%+, exactly the tree project's numbers.
  - The score only uses forest squares with a **partner tree** (pine or golden oak):

| | old live | old lab | new 15% | new 25% |
|---|---|---|---|---|
| scored forest squares | 38,133 | 41,173 | 33,616 | 25,228 |

- **What happens to the old scored squares** under the new map:
  - 28,722 Calabrian pine
  - 969 black pine
  - 470 golden oak
  - 278 other trees
  - **7,694 under 15% canopy**, so no longer forest
- **Golden oak squares:** 2,533 before, 805 now. Oak hides under pine, as the tree project warned.

## The two tests (same finds, same keep group, same tests)
Win rate: 50% = coin toss. **Bold** = the difference from the old layer is bigger than the noise.

**Back-test** (36 find events, Oct–Apr 2022–26, live score, each find on its own day):

| forest layer | finds inside its forest | vs random forest | vs random land | vs same spot, other days |
|---|---|---|---|---|
| old live (2018) | 24 | 27% | 69% | 45% |
| old lab (2018 + 15% pine) | 25 | 29% | 69% | 46% |
| new 15% | 22 | 25% | 68% | 45% |
| new 25% | 18 | 23% | 66% | 45% |

- All the differences are inside the noise.
- Counting only the finds inside each layer's own forest, against random forest: 40% / 42% / 41% / 46%.

**Typical-year test** (41 main events from any year, last year's weather):

| score | old forest | new 15% | new 25% |
|---|---|---|---|
| live, vs random forest | 31% | 31% | 27% |
| live, vs random land | 68% | 67% | 65% |
| live, time of year | 54% | 51% | 50% |
| lab, vs random forest | 40% | 38% | **31%** |
| lab, vs random land | 72% | 71% | 67% |
| lab, time of year | 59% | 56% | **54%** |

- The lab score still clearly beats the live score on the new forest: **+11** inside the forest, the same as on the old one. So the lab tweak doesn't depend on the forest layer.
- **6 finds change side** with the new 15% layer:
  - **3 drop out.** The new map sees only 6–7% trees there, while 2018 said 26–54% forest. That could be thinned or burned forest, or the 2018 label being generous.
  - **3 come in.** The new map sees 16–33% canopy where 2018 saw little or no forest.

## Which predicts finds better?
- **Old 2018 vs new 15%: a draw.** Confidence **medium**: both tests agree, but there are only 36–41 events and the ranges are wide (±6–10 points).
- **New 25%: worse.** It loses 4–6 finds from the forest. Confidence **low–medium**.
- **Why the new map can't help much:**
  - The score only asks "is this forest with a partner tree?". Pine and golden oak count the same, so better tree types change nothing.
  - Only **where** the forest is matters, and there the two maps mostly agree near the finds.
  - At the same spot, the find's score was identical with both layers.

## The close-up tree layer (lab map: "Trees 50 m")
- **Zoomed out:** the 250 m score, as before.
- **Zoomed in** (from about zoom 11.5): 50 m patches.
  - Colours: **green = pine, orange = oak, blue-grey = other trees**, blended where the trees are mixed.
  - Paler means fewer trees, or confidence under 0.7.
- **Legend:** in the note. The tree map's credits are in the map's ⓘ box.
- **Size:**
  - **11.0 MB** in total: 930 WebP image tiles, about 12 KB each.
  - A phone only loads what is on screen, about **0.1–0.2 MB per view**.
  - The 1.37 GB file stays on this Mac (git-ignored).

## Honest limits
- Few finds: 36 for the back-test, 41 for the typical year. Most are near trails in the high Troodos.
- Oak is weak in the new map (11% right). Cypress, juniper and cedar show as pine.
- The new tree cover is half from 2018–19 imagery, so recent fires are only half-seen.
- Licences: all allow a public derived map. Three summary curves in the tree map used CC BY-NC GBIF records (the owner decided to keep them; see the tree map README).

**Ideas for later (not done):**
- Use tree cover as a habitat *strength*, not a yes/no.
- Use the oak share for oak-only target species.

Files: `experiments/tree-mix/` (README, scripts, logs), `results/backtest_compare.json`, `results/year_compare.json`.
