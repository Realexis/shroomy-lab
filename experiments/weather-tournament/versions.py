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
}
