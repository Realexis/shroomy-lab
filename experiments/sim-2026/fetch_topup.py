"""2026 simulation, Part B step 1: the daily weather for 1 Jan 2026 to yesterday.

Almost all of it is already on this Mac (same model, same 128 points, same variables as the live map:
daily rain, mean and minimum temperature, hourly top-soil moisture -> daily mean):
  experiments/02-backtest/weather/season_2025.npz   31 Aug 2025 - 30 Apr 2026
  experiments/typical-year/weather/summer_2026.npz    1 May - 30 Aug 2026
  experiments/02-backtest/weather/season_2026.npz   31 Aug - 26 Nov 2026
This script only adds the days after the last saved day, up to yesterday, with the back-test's own
downloader (Open-Meteo historical-forecast API, ECMWF IFS; free, no key; cached; same budget caps).
Out: experiments/sim-2026/weather/topup_<first>_<last>.npz (git-ignored)
Run: site/pipeline/.venv/bin/python experiments/sim-2026/fetch_topup.py [--dry]
"""
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
from pyproj import Transformer

LAB = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(LAB / "experiments/02-backtest"))
import fetch_weather as FW                                     # noqa: E402

OUT = LAB / "experiments/sim-2026/weather"; OUT.mkdir(parents=True, exist_ok=True)


def main(dry=False):
    last = max(str(np.load(f)["dates"][-1]) for f in
               list((LAB / "experiments/02-backtest/weather").glob("season_*.npz")) + list(OUT.glob("topup_*.npz")))
    a = (date.fromisoformat(last) + timedelta(days=1)).isoformat()
    b = (date.today() - timedelta(days=1)).isoformat()
    if a > b: print("nothing to add: weather is up to date to", last); return
    pts = FW.points()
    n = (date.fromisoformat(b) - date.fromisoformat(a)).days + 1
    print(f"{len(pts)} points, {a} to {b} ({n} days), about {FW.cost(len(pts), n):.0f} calls")
    if dry: return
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
    x, y = Transformer.from_crs("EPSG:4326", "EPSG:32636", always_xy=True).transform(pts[:, 0], pts[:, 1])
    f = OUT / f"topup_{a}_{b}.npz"
    np.savez_compressed(f, lon=pts[:, 0], lat=pts[:, 1], x=np.array(x), y=np.array(y), elev_om=elev,
                        dates=np.array(dates), **arr)
    print(f"✓ {f.name}: rain NaN share {np.isnan(arr['precip']).mean():.2f}, island mean rain/day "
          + ", ".join(f"{d} {np.nanmean(arr['precip'][:, i]):.1f} mm" for i, d in enumerate(dates)))


if __name__ == "__main__":
    main("--dry" in sys.argv)
