"""Tournament of Maps: every version, round by round. Each version = (id, name, question, settings).
Settings only list what differs from harness.DEFAULT (= the lab's "tuned" score). "tuned_on" says what a
version's numbers were picked on: "-" = nothing new (a fixed idea), "<=2025" = picked on 2025-and-earlier finds.
"""
from harness import DEFAULT, LIVE

W = DEFAULT["weights"]
LAYERS = list(W)
NICE = {"rain_total": "rain 30 days", "rain_pulse": "rain burst", "temperature": "temperature",
        "soil_moisture": "soil moisture", "season_altitude": "season x altitude", "shade": "shade"}


def only(**w):
    """weights with every other layer at 0"""
    return {"weights": {k: w.get(k, 0.0) for k in set(LAYERS) | set(w)}}


def drop(k):
    return {"weights": {**W, k: 0.0}}


ROUNDS = {
    0: [("live", "Live map", "The live site's score (reference).", LIVE, "-"),
        ("tuned", "Tuned (lab)", "The lab's tuned score: the champion everyone plays against.", {}, "<=2025")],
    1: [*[(f"r1-no-{k}", f"Tuned without {NICE[k]}", f"Does {NICE[k]} help? (remove it, keep the other five)", drop(k), "-")
          for k in LAYERS],
        *[(f"r1-only-{k}", f"Only {NICE[k]}", f"How much does {NICE[k]} alone know about where finds are?",
           only(**{k: 1.0}), "-") for k in LAYERS],
        ("r1-only-trees", "Only tree cover", "Denser trees at finds (46% vs 32%): is tree cover alone a good map?",
         only(tree_cover=1.0), "-"),
        ("r1-habitat", "Habitat only (season x altitude + shade)", "How much does the weather add at all?",
         only(season_altitude=W["season_altitude"], shade=W["shade"]), "-")],
    2: [("r2-lean", "Lean: temperature + soil + shade", "Simpler wins ties: drop season x altitude and both rain layers (Round 1: they add nothing).",
         only(temperature=0.25, soil_moisture=0.15, shade=0.20), "-"),
        ("r2-temp-trees", "Temperature + tree cover", "Do the two best layers of Round 1 add up?",
         only(temperature=0.5, tree_cover=0.5), "-"),
        ("r2-temp-trees-soil", "Temperature + trees + soil", "Does soil (good in January) add to the two best?",
         only(temperature=0.25, tree_cover=0.25, soil_moisture=0.15), "-"),
        ("r2-temp-trees-soil-shade", "Temperature + trees + soil + shade", "Lean map + tree cover.",
         only(temperature=0.25, tree_cover=0.25, soil_moisture=0.15, shade=0.20), "-"),
        ("r2-tuned-plus-trees", "Tuned + tree cover", "Add tree cover as a 7th layer to the whole tuned map.",
         {"weights": {**W, "tree_cover": 0.25}}, "-"),
        ("r2-tuned-x-trees", "Tuned x tree cover", "Denser forest boosts the score (score x (0.5 + 0.5 x trees)) instead of adding.",
         {"mult": {"tree_cover": 0.5}}, "-"),
        ("r2-temp-live-band", "Temperature only, live band (8-18 C)", "Is it the COLD band that matters, or any temperature layer?",
         {**only(temperature=1.0), "temp": [3, 8, 18, 24]}, "-"),
        ("r2-temp-fair", "Temperature only, band picked fairly (0-8 C)",
         "Best band picked on 2025-and-earlier finds only (tune.py; picked 0-8 C, the coldest edge of the grid).",
         {**only(temperature=1.0), "temp": [-3, 0, 8, 11]}, "<=2025"),
        ("r2-temp-warm-winter", "Temperature only, warmer band in Dec-Jan", "Do winter mushrooms move lower / warmer? (Dec-Jan best 6-12 C)",
         {**only(temperature=1.0), "temp_dec_jan": [3, 6, 12, 15]}, "-"),
        ("r2-temp-fair-dj", "Temperature only, fair band + own Dec-Jan band",
         "Both bands picked on 2025-and-earlier finds (picked 0-8 C, and Dec-Jan 0-6 C: COLDER, not warmer).",
         {**only(temperature=1.0), "temp": [-3, 0, 8, 11], "temp_dec_jan": [-3, 0, 6, 9]}, "<=2025"),
        ("r2-temp-trees-mixed", "Temperature + trees + mixed forest", "Finds sit in slightly mixed forest: does a non-pine bonus add?",
         only(temperature=0.25, tree_cover=0.25, mixed=0.15), "-"),
        ("r2-tuned-rain-rule", "Tuned + rain rule", "Loizides 2019: mushrooms 18-20 days after the first 20 mm rain. Does it help WHERE?",
         {"weights": {**W, "rain_rule": 0.15}}, "-")],
}
