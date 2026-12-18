
import pandas as pd

df = pd.read_csv("data/processed/saudi/saudi_pace_laps.csv")

print("Original records:", len(df))

# Remove the confirmed 2021 restart laps
restart_laps = (
    (df["season"] == 2021)
    & (df["lap_number"] == 17)
)

print("Restart laps removed:", restart_laps.sum())

model_df = df[~restart_laps].copy()

# Keep useful prediction columns
features = [
    "season",
    "driver",
    "team",
    "lap_number",
    "compound",
    "tyre_life",
    "stint_number",
    "track_temp",
    "air_temp",
    "humidity",
    "wind_speed",
    "rainfall",
    "lap_time_sec"
]

model_df = model_df[features]

model_df.to_csv(
    "data/processed/saudi/saudi_model_dataset.csv",
    index=False
)

print("\nFinal candidate dataset:", model_df.shape)

print("\nRecords per season:")
print(model_df.groupby("season").size())

print("\nRemaining laps above 100 seconds:")
print(
    model_df[model_df["lap_time_sec"] > 100][
        ["season", "driver", "lap_number", "lap_time_sec"]
    ].to_string(index=False)
)

print("\nSaved: data/processed/saudi/saudi_model_dataset.csv")
