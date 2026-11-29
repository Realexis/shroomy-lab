"""Forest outline test: side-by-side picture of the OLD (2018) and OUR (tree map) forest outlines over Troodos.
No find spots. Run: site/pipeline/.venv/bin/python experiments/forest-outline/picture.py [outline]   (default: the pick)
Out: experiments/forest-outline/visuals/outlines_troodos.png
"""
import json, sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import outline as OL                      # noqa: E402

OUT = OL.HERE / "visuals"; OUT.mkdir(exist_ok=True)
CROP = (242, 505, 10, 480)                # Troodos and the south-west (as the story PDF maps)
FONT = ["Arial Rounded MT Bold", "DejaVu Sans"]; BODY = ["Verdana", "DejaVu Sans"]
BANNER = "Conditions only. Never eat a wild mushroom based on this map, an app or an AI.  Emergency 112 · Poison Centre 1401"


def main():
    pk = sys.argv[1] if sys.argv[1:] else json.loads((OL.RES / f"pick{OL.TAG}.json").read_text())["pick"]
    sys.path.insert(0, str(OL.LAB / "experiments/sim-2026"))
    from sim import FOREST_LAB, load_hab
    land = load_hab(FOREST_LAB)["land_fraction"] > 0.5
    old, ours = OL.mask("old"), OL.mask(pk)
    r0, r1, c0, c1 = CROP
    cut = lambda a: a[r0:r1, c0:c1]
    def img(m, col):
        a = np.where(cut(land), 1, 0); a[cut(m)] = col; return a
    cm = ListedColormap(["#dfe7ee", "#f4f1e8", "#2f6b4f", "#7fb069", "#c8553d", "#3a7ca5"])
    both, oo, no = old & ours, old & ~ours, ours & ~old
    diff = np.where(cut(land), 1, 0); diff[cut(both)] = 3; diff[cut(oo)] = 4; diff[cut(no)] = 5

    fig = plt.figure(figsize=(16, 5.9), facecolor="#fbfaf6")
    fig.text(0.03, 0.905, "Which squares count as forest?", fontsize=26, family=FONT, color="#1d2a22")
    fig.text(0.03, 0.85, "Troodos and the south-west, 250 m squares. Lab test only: the live map is unchanged.",
             fontsize=12, family=BODY, color="#4a5a50")
    panels = [(img(old, 2), f"OLD: 2018 forest map\n{old.sum():,} squares on the island"),
              (img(ours, 3), f"OURS: 2025 tree map, {pk[4:6]}%+ tree cover\n{ours.sum():,} squares on the island"),
              (diff, f"What changes\n{both.sum():,} in both · {oo.sum():,} only OLD · {no.sum():,} only OURS")]
    for i, (a, t) in enumerate(panels):
        ax = fig.add_axes([0.02 + i * 0.327, 0.15, 0.31, 0.56])
        ax.imshow(a, cmap=cm, vmin=0, vmax=5, interpolation="nearest")
        ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values(): s.set_visible(False)
        ax.set_title(t, loc="left", fontsize=13, family=FONT, color="#1d2a22", pad=6)
    fig.legend(handles=[Patch(color="#7fb069", label="in both"), Patch(color="#c8553d", label="only OLD (under the cut-off in 2025)"),
                        Patch(color="#3a7ca5", label="only OURS (not forest in the 2018 map)")],
               loc="lower right", bbox_to_anchor=(0.985, 0.06), ncol=3, frameon=False, prop={"family": BODY, "size": 10})
    fig.text(0.03, 0.025, BANNER, fontsize=10.5, family=BODY, color="#8a2b1d")
    fig.savefig(OUT / "outlines_troodos.png", dpi=150)
    print("✓", (OUT / "outlines_troodos.png").relative_to(OL.LAB))


if __name__ == "__main__":
    main()
