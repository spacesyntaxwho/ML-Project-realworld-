
import pandas as pd

df = pd.read_csv("data/processed/saudi/saudi_clean_laps.csv")

print("========== LAP TIME BY SEASON ==========")

print(
    df.groupby("season")["lap_time_sec"]
    .describe()
    .round(2)
)

print("\n========== LAP TIME OUTLIERS ==========")

print(
    df[df["lap_time_sec"] > 110][
        ["season", "driver", "lap_number",
         "lap_time_sec", "track_status"]
    ].sort_values("lap_time_sec", ascending=False)
    .to_string(index=False)
)

print("\n========== PIT LAP COUNTS ==========")

print("Pit-in laps:", df["pit_in_time"].notna().sum())
print("Pit-out laps:", df["pit_out_time"].notna().sum())

print("\n========== TYRE COMPOUNDS ==========")

print(df["compound"].value_counts(dropna=False))

print("\n========== DATASET SHAPE ==========")
print(df.shape)
