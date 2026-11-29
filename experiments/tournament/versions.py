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
}
