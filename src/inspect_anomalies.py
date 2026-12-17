
import pandas as pd

df = pd.read_csv("data/raw/saudi/saudi_all_laps.csv")

# 1. Unusually long laps
print("\nLONG LAP TIMES")
print(
    df[df["lap_time_sec"] > 110][
        ["season", "driver", "lap_number",
         "lap_time_sec", "compound", "tyre_life",
         "track_status", "Deleted", "IsAccurate",
         "PitInTime", "PitOutTime"]
    ].sort_values("lap_time_sec", ascending=False).head(20)
)

# 2. Inaccurate and deleted laps
print("\nLAP ACCURACY")
print(df["IsAccurate"].value_counts(dropna=False))

print("\nDELETED LAPS")
print(df["Deleted"].value_counts(dropna=False))

# 3. Pit laps
print("\nPIT-IN LAPS:", df["PitInTime"].notna().sum())
print("PIT-OUT LAPS:", df["PitOutTime"].notna().sum())

# 4. Suspicious telemetry
print("\nSUSPICIOUS TELEMETRY")
print(
    df[
        (df["speed_min"] == 0) |
        (df["gear_shifts_count"] > 100)
    ][
        ["season", "driver", "lap_number",
         "lap_time_sec", "speed_min",
         "gear_shifts_count", "compound"]
    ].head(30)
)

# 5. Missing lap times by season
print("\nMISSING LAP TIMES BY SEASON")
print(
    df.groupby("season")["lap_time_sec"]
    .apply(lambda x: x.isna().sum())
)
