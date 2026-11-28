"""Typical-year test, step 0: the missing summer weather (May-Aug), so we can score a WHOLE year.

The back-test weather (experiments/02-backtest/weather/season_YYYY.npz) only holds 31 Aug -> 30 Apr.
This adds 1 May -> 30 Aug for 2024, 2025 and 2026, plus Aug 2023 (the 30-day look-back for Sep 2023).
Same model, same points, same cache and the SAME budget log and caps as fetch_weather.py
(at most 1,500 calls per hour and 4,000 per day, shared with nothing else in the lab), so the live
robot's own daily allowance stays safe. About 1,450 calls in all; re-running costs nothing.
Out: experiments/typical-year/weather/summer_YYYY.npz
Run:  site/pipeline/.venv/bin/python experiments/typical-year/fetch_summer.py [--dry]
"""
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
from pyproj import Transformer

LAB = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(LAB / "experiments/02-backtest"))
import fetch_weather as FW                                     # noqa: E402

OUT = LAB / "experiments/typical-year/weather"; OUT.mkdir(parents=True, exist_ok=True)
SUMMERS = [("2023-07-31", "2023-08-30")] + [(f"{y}-05-01", f"{y}-08-30") for y in (2024, 2025, 2026)]


def main(dry=False):
    pts = FW.points()
    total = sum(FW.cost(len(pts), (date.fromisoformat(b) - date.fromisoformat(a)).days + 1) for a, b in SUMMERS)
    print(f"{len(pts)} points, {len(SUMMERS)} summers, about {total:.0f} calls")
    if dry: return
    for a, b in SUMMERS:
        n = (date.fromisoformat(b) - date.fromisoformat(a)).days + 1
        dates = [(date.fromisoformat(a) + timedelta(days=i)).isoformat() for i in range(n)]
        arr = {k: np.full((len(pts), n), np.nan, "float32") for k in ("precip", "tmean", "tmin", "soil")}
        elev = np.zeros(len(pts))
        for i in range(0, len(pts), FW.PER_REQ):
            for j, d in enumerate(FW.get(pts[i:i + FW.PER_REQ], a, b)):
                k = i + j; dl = d["daily"]
                arr["precip"][k] = np.array(dl["precipitation_sum"], "float64")
                arr["tmean"][k] = np.array(dl["temperature_2m_mean"], "float64")
                arr["tmin"][k] = np.array(dl["temperature_2m_min"], "float64")
                arr["soil"][k] = np.nanmean(np.array(d["hourly"]["soil_moisture_0_to_7cm"], "float64").reshape(n, 24), axis=1)
                elev[k] = d.get("elevation", 0.0)
            print(f"  {a[:4]}: {min(i + FW.PER_REQ, len(pts))}/{len(pts)} points (used this hour {FW.used(3600):.0f})", flush=True)
        x, y = Transformer.from_crs("EPSG:4326", "EPSG:32636", always_xy=True).transform(pts[:, 0], pts[:, 1])
        np.savez_compressed(OUT / f"summer_{a[:4]}.npz", lon=pts[:, 0], lat=pts[:, 1], x=np.array(x), y=np.array(y),
                            elev_om=elev, dates=np.array(dates), **arr)
        print(f"✓ summer {a[:4]} saved", flush=True)


if __name__ == "__main__":
    main("--dry" in sys.argv)
