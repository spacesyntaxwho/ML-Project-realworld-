"""Optional refresh using trusted local FastF1 caches."""

import glob
import pickle

import pandas as pd


def cached(year, kind):
    with open(
        glob.glob(f"cache/{year}/*_Saudi_Arabian_Grand_Prix/*_Race/{kind}_data.ff1pkl")[
            0
        ],
        "rb",
    ) as f:
        return pickle.load(f)["data"]


raw = pd.read_csv("data/raw/saudi/saudi_all_laps.csv")
weather = []
for year in range(2021, 2026):
    w = pd.DataFrame(cached(year, "weather"))
    w["season"] = year
    weather.append(w)
pd.concat(weather).to_csv("data/weather.csv", index=False)
pos = cached(2025, "position")["1"]
start = pd.to_datetime(
    raw.query("season==2025 and driver=='VER' and 30<=lap_number<=31").LapStartDate
)
pos.loc[pos.Date.between(start.min(), start.max()), ["X", "Y"]].to_csv(
    "data/circuit.csv", index=False
)
