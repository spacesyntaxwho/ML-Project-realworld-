import pandas as pd

df = pd.read_csv(
    "data/processed/saudi/saudi_model_dataset.csv"
)

TOTAL_LAPS = 50
INITIAL_FUEL = 110

df["race_progress"] = (
    df["lap_number"] / TOTAL_LAPS
)

df["estimated_fuel_load"] = (
    INITIAL_FUEL * (1 - df["race_progress"])
)

print(df[[
    "lap_number",
    "race_progress",
    "estimated_fuel_load",
    "track_temp"
]].head(15))

df.to_csv(
    "data/processed/saudi/saudi_engineered_dataset.csv",
    index=False
)

print("Engineered dataset saved successfully!")