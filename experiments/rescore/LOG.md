# Re-score check: every tournament version, settings frozen, on the bigger finds database (30 Nov 2026)

Lab only. No re-tuning. Forest outline = our tree map at 15% ("ours15", experiments/forest-outline). Report:
`reports/RESCORE-REPORT.md`. Totals: `versions.csv` (168 rows: 53 WHERE versions × precise / rough, 62 WHEN versions).

## Data (read only: ../cyprus-mushroom-finds/data/export, 30 Nov 2026) → `finds_new.py` → results/ (git-ignored)
- `main_for_lab.json`: 2,397 records with a point. The 480 "where+when" ones = the 440 exact + candidate rows the
  tournaments used (tiers from `finds_for_lab.csv`, byte-identical to the lab's copy) + 40 "any mushroom" rows.
  - Those 40 were never in the tournaments: their growth comes from the photo's substrate.
- `rings_for_lab.csv`: 1,871 village / area / ~1 km records. **1,804 pass** the near-test rules (month + accuracy
  known); 278 were in the old village test, **1,526 new**. Saprotrophs out: 1,208 scored (187 before), 1,021 new.
- WHEN (2022+, saprotrophs in as before): 408 spots, 367 in busy windows (old 318 / 280); never seen: 73 spots, 39 busy
  (8 windows, 16 outing days, mostly 2026).

## Runs (`rescore.py where | rough | when`, about 2.5 minutes in all)
| test | finds (new) | rank agreement old → new | #1 old → new | new-only #1 |
|---|---|---|---|---|
| precise (typical year, 25 m) | 126 scored (111 old) | 0.99 | not Calabrian → not Calabrian (68%) | n = 5: unreadable |
| rough (village / area) | 1,208 (187 old) | 0.97 | black pine → not Calabrian (72%; ties) | not Calabrian 74% (72–76); rank agreement with all-new 0.99 |
| WHEN (2022+) | 367 busy (280 old) | 0.99 | simple 3 → simple 3 (78%) | frost-free 81%: luck (paired +10, −10..+25; on all new −19) |

- Paired on the new precise data:
  - not Calabrian − 🥈 = +1 (−1..+3)
  - 🥈 − forest × weather = +1 (−1..+2)
  - forest × weather − tuned = +9 (+3..+15)
- Calendars stay learned from the old finds (frozen). Village records used for WHEN take their own square's weather.
