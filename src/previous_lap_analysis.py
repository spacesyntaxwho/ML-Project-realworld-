import pandas as pd

df = pd.read_csv(
    "data/processed/saudi/saudi_model_dataset.csv"
)

df = df[df["season"] < 2025].copy()

df = df.sort_values(
    ["season", "driver", "stint_number", "lap_number"]
)

groups = df.groupby(
    ["season", "driver", "stint_number"]
)

df["previous_lap_time"] = groups["lap_time_sec"].shift(1)

df["lap_gap"] = groups["lap_number"].diff()

df = df[df["lap_gap"] == 1].copy()

print(
    df[["previous_lap_time", "lap_time_sec"]]
    .corr()
)