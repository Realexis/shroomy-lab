"""Forest outline test: load the two tests (WHERE harness, WHEN when.py) wired to the outline setting (outline.py)."""
import importlib.util, sys

import numpy as np

import outline as OL

LAB = OL.LAB


def _load(name, path, extra_path):
    sys.path.insert(0, str(extra_path))
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m; spec.loader.exec_module(m); return m


_H = _W = None


def where():
    """the Tournament of Maps harness on the shared-ground cube (build it: tournament/cube.py --arena)"""
    global _H
    if _H is None:
        _H = _load("harness", LAB / "experiments/tournament/harness.py", LAB / "experiments/tournament")
        _H.CUBE_PATH = OL.RES / f"cube_arena{OL.TAG}.npz"
        if not _H.CUBE_PATH.exists(): raise SystemExit("build the cube first: experiments/tournament/cube.py --arena")
        _H.setup()
    return _H


def when():
    """the weather tournament's WHEN test, with 4,000 extra random squares on the shared ground (built once)"""
    global _W
    if _W is None:
        _W = _load("when", LAB / "experiments/weather-tournament/when.py", LAB / "experiments/weather-tournament")
        _W.WH.TREES = OL.TREEMAP
        _W.DATA_PATH = OL.RES / f"when_data{OL.TAG}.npz"
        fr, fc = np.nonzero(OL.mask("arena"))
        pick = np.random.default_rng(31).integers(0, len(fr), 4000)
        _W.EXTRA_RC = [(int(fr[i]), int(fc[i])) for i in pick]
        _W.setup()
    return _W
