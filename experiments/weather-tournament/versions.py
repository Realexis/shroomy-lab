"""Weather tournament: every WHEN version, round by round: (id, name, question, settings, tuned_on).
Settings: {"add": {layer: weight}, "mult": {layer: floor}}; a layer is written as a list, e.g.
  ["rain", 30, 20, 80]                 rain over the last 30 days: 0 below 20 mm, full at 80 mm
  ["pulse", 10, 25]                    live's rain burst (biggest 3-day rain 7-20 days ago)
  ["temp", [1, 4, 10, 16]]             7-day mean temperature trapezoid (with live's frost penalty)
  ["soil", 20, 80]                     soil moisture percentile
  ["season"]                           live's season x altitude table
  ["first_soak", mm, wait, peak_to, fade]   days since the season's first soaking rain (3-day sum >= mm)
  ["last_soak", mm, wait, peak_to, fade]    days since the most recent soaking rain
  ["gate"]                             live's water gate
  ["where"]                            the lab's WHERE (🥈 mixed forest; its temperature part moves with time)
  ["calendar"]                         the usual season, no weather (2025-and-earlier finds per two-week slot)
Lists (not tuples) so versions.csv is plain JSON; when.L() takes them as tuples.
"""


def T(spec):
    """lists -> tuples (hashable layer keys)"""
    def t(x): return tuple(t(i) for i in x) if isinstance(x, list) else x
    return {part: {t(k): v for k, v in d} for part, d in spec.items()}


TUNED_T = [1, 4, 10, 16]
FIRST15 = ["first_soak", 15, 7, 75, 30]      # first 15 mm soak of autumn: wait 1 week, full to ~11 weeks, fade 1 month
LIVE = T({"add": [(["rain", 30, 20, 80], .20), (["pulse", 10, 25], .15), (["temp", [3, 8, 18, 24]], .25), (["soil", 20, 80], .15),
                  (["season"], .15), (["shade"], .10)], "mult": [(["gate"], 0.0)]})
TUNED = T({"add": [(["rain", 30, 20, 80], .20), (["pulse", 10, 25], .15), (["temp", TUNED_T], .25), (["soil", 20, 80], .15),
                   (["season"], .15), (["shade"], .20)]})
REF = ("tuned", "Tuned (lab)", "", TUNED, "<=2025")

ROUNDS = {
    0: [("live", "Live map (whole score)", "The live score as a timing signal.", LIVE, "-"),
        REF,
        ("where", "WHERE only (🥈 mixed forest)", "The forest part alone: its temperature part is its only timing.", T({"add": [(["where"], 1)]}), "<=2025"),
        ("calendar", "Calendar only (no weather)", "The usual season (2025-and-earlier finds per two-week slot). Weather must beat this.",
         T({"add": [(["calendar"], 1)]}), "<=2025"),
        ("season", "Live season x altitude table", "The map's month x altitude table alone.", T({"add": [(["season"], 1)]}), "-"),
        ("rain30", "Rain over 30 days", "The map's rain layer alone.", T({"add": [(["rain", 30, 20, 80], 1)]}), "-"),
        ("loizides", "Rain rule: 18-20 days after the first 20 mm", "Loizides 2019 as a growing window (wait 14 d, full 21-75 d, fade 30 d).",
         T({"add": [(["first_soak", 20, 14, 75, 30], 1)]}), "-")],
    1: [("r1-rain14", "Rain over 14 days", "Is recent rain enough?", T({"add": [(["rain", 14, 10, 50], 1)]}), "-"),
        ("r1-rain60", "Rain over 60 days", "Does a long wet spell matter more?", T({"add": [(["rain", 60, 40, 160], 1)]}), "-"),
        ("r1-pulse", "Rain burst (7-20 days ago)", "The map's burst layer alone.", T({"add": [(["pulse", 10, 25], 1)]}), "-"),
        ("r1-first10", "First 10 mm rain of autumn, then a growing window", "Is a small first rain enough to start the season?",
         T({"add": [(["first_soak", 10, 14, 75, 30], 1)]}), "-"),
        ("r1-first15", "First 15 mm rain of autumn, then a growing window", "Same, 15 mm.", T({"add": [(["first_soak", 15, 14, 75, 30], 1)]}), "-"),
        ("r1-first30", "First 30 mm rain of autumn, then a growing window", "Same, 30 mm: does it need a big first soak?",
         T({"add": [(["first_soak", 30, 14, 75, 30], 1)]}), "-"),
        ("r1-last20", "Rain 2-5 weeks ago (last 20 mm soak)", "Does each new soaking rain bring a new flush 2-5 weeks later?",
         T({"add": [(["last_soak", 20, 7, 35, 21], 1)]}), "-"),
        ("r1-temp", "Temperature only (tuned band)", "Does temperature alone say WHEN?", T({"add": [(["temp", TUNED_T], 1)]}), "-"),
        ("r1-soil", "Soil moisture only", "Wet soil = mushroom time?", T({"add": [(["soil", 20, 80], 1)]}), "-"),
        ("r1-frostfree", "No frost in the last 7 days", "Do cold snaps stop fruiting?", T({"add": [(["frostfree", 7, 3], 1)]}), "-"),
        ("r1-cal-x-rain60", "Calendar x rain over 60 days", "Usual season, moved by this year's rain.",
         T({"add": [(["calendar"], 1)], "mult": [(["rain", 60, 40, 160], 0.3)]}), "<=2025"),
        ("r1-cal-x-last20", "Calendar x rain 2-5 weeks ago", "Usual season, lit up by a recent soaking rain.",
         T({"add": [(["calendar"], 1)], "mult": [(["last_soak", 20, 7, 35, 21], 0.3)]}), "<=2025")],
    2: [("r2-cal-loyo", "Calendar learned from OTHER years", "Fair calendar: each year scored by a calendar that never saw it (the Round 0 calendar saw 2023-25).",
         T({"add": [(["calendar_loyo"], 1)]}), "other years"),
        ("r2-cal-loyo-x-rain60", "Fair calendar x rain over 60 days", "Best Round 1 idea, made fair.",
         T({"add": [(["calendar_loyo"], 1)], "mult": [(["rain", 60, 40, 160], 0.3)]}), "other years"),
        ("r2-first15-w7", "First 15 mm, short wait (1 week)", "How long after the first rain do mushrooms start?",
         T({"add": [(["first_soak", 15, 7, 75, 30], 1)]}), "-"),
        ("r2-first15-w21", "First 15 mm, long wait (3 weeks)", "Same, 3 weeks (Loizides: 18-20 days).",
         T({"add": [(["first_soak", 15, 21, 75, 30], 1)]}), "-"),
        ("r2-first15-long", "First 15 mm, season lasts ~5 months", "Does the season, once started, last all winter?",
         T({"add": [(["first_soak", 15, 14, 150, 30], 1)]}), "-"),
        ("r2-first15-temp", "First 15 mm + temperature", "Season started AND the right temperature (the two best single weather signals).",
         T({"add": [(["first_soak", 15, 14, 150, 30], 1), (["temp", TUNED_T], 1)]}), "-"),
        ("r2-first15-x-temp", "First 15 mm x temperature", "Same, but both must be true (multiply).",
         T({"add": [(["first_soak", 15, 14, 150, 30], 1)], "mult": [(["temp", TUNED_T], 0.3)]}), "-"),
        ("r2-first15-temp-soil", "First 15 mm + temperature + soil", "Does wet soil add to the two?",
         T({"add": [(["first_soak", 15, 14, 150, 30], 1), (["temp", TUNED_T], 1), (["soil", 20, 80], 0.5)]}), "-"),
        ("r2-tuned-weather", "Tuned weather layers only", "Tuned without its fixed parts (season table, shade).",
         T({"add": [(["rain", 30, 20, 80], .20), (["pulse", 10, 25], .15), (["temp", TUNED_T], .25), (["soil", 20, 80], .15)]}), "-"),
        ("r2-tuned-first15", "Tuned + season start (first 15 mm)", "Does the season-start rule add to the whole tuned score?",
         T({"add": [(["rain", 30, 20, 80], .20), (["pulse", 10, 25], .15), (["temp", TUNED_T], .25), (["soil", 20, 80], .15),
                    (["season"], .15), (["shade"], .20), (["first_soak", 15, 14, 150, 30], .30)]}), "-")],
    3: [("r3-fair-mix", "Fair weight mix (temp, soil, season, first rain)",
         "Random search of 250 weight mixes on 2025-and-earlier finds (tune.py 3): temp 0.3, soil 0.2, season 0.3, first 15 mm 0.3.",
         T({"add": [(["temp", TUNED_T], .3), (["soil", 20, 80], .2), (["season"], .3), (FIRST15, .3)]}), "<=2025"),
        ("r3-simple3", "Temperature + season + first autumn rain", "Best 3-layer mix (equal weights) on 2025-and-earlier finds: simple to explain.",
         T({"add": [(["temp", TUNED_T], 1), (["season"], 1), (FIRST15, 1)]}), "<=2025"),
        ("r3-season-first15", "Season + first autumn rain (2 layers)", "Even simpler: is temperature needed?",
         T({"add": [(["season"], 1), (FIRST15, 1)]}), "<=2025"),
        ("r3-simple3-gate", "Simple 3 x 'no first rain yet = dark'", "Before the first 10 mm rain of autumn, should the map stay dark?",
         T({"add": [(["temp", TUNED_T], 1), (["season"], 1), (FIRST15, 1)], "mult": [(["first_soak", 10, 7, 150, 30], 0.2)]}), "<=2025"),
        ("r3-simple3-rain30", "Simple 3 + rain over 30 days", "Does the AMOUNT of recent rain add to the simple three?",
         T({"add": [(["temp", TUNED_T], 1), (["season"], 1), (FIRST15, 1), (["rain", 30, 20, 80], 1)]}), "-"),
        ("r3-simple3-dry", "Simple 3 x dry-spell stopper", "Does a long dry spell (3-7 weeks without rain) switch the lights off?",
         T({"add": [(["temp", TUNED_T], 1), (["season"], 1), (FIRST15, 1)], "mult": [(["dryspell", 1.0, 21, 49], 0.3)]}), "-"),
        ("r3-simple3-frost", "Simple 3 x cold-snap stopper", "Do frosty weeks switch the lights off?",
         T({"add": [(["temp", TUNED_T], 1), (["season"], 1), (FIRST15, 1)], "mult": [(["frostfree", 7, 3], 0.5)]}), "-")],
    4: [("r4-island-rain", "Simple 3, but one first-rain date for the whole island", "Does LOCAL weather (9 km grid) matter, or is one island date enough?",
         T({"add": [(["temp", TUNED_T], 1), (["season"], 1), (["first_soak_island", 15, 7, 75, 30], 1)]}), "-"),
        ("r4-first10", "Simple 3 with first 10 mm", "How sensitive is the rain threshold?",
         T({"add": [(["temp", TUNED_T], 1), (["season"], 1), (["first_soak", 10, 7, 75, 30], 1)]}), "-"),
        ("r4-first20", "Simple 3 with first 20 mm (Loizides)", "The literature's 20 mm.",
         T({"add": [(["temp", TUNED_T], 1), (["season"], 1), (["first_soak", 20, 7, 75, 30], 1)]}), "-"),
        ("r4-wait14", "Simple 3, wait 2 weeks after the first rain", "Does a 2-week wait fit better than 1 week?",
         T({"add": [(["temp", TUNED_T], 1), (["season"], 1), (["first_soak", 15, 14, 75, 30], 1)]}), "-"),
        ("r4-live-band", "Simple 3 with live's warmer temperature band", "Is the cold band right for WHEN too?",
         T({"add": [(["temp", [3, 8, 18, 24]], 1), (["season"], 1), (FIRST15, 1)]}), "-"),
        ("r4-plus", "Simple 3 + rain 30 days, x cold-snap stopper", "Put the two small helpers of Round 3 together.",
         T({"add": [(["temp", TUNED_T], 1), (["season"], 1), (FIRST15, 1), (["rain", 30, 20, 80], 1)], "mult": [(["frostfree", 7, 3], 0.5)]}), "-")],
}
