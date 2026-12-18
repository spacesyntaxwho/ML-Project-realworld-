
import pandas as pd

df = pd.read_csv("data/processed/saudi/saudi_pace_laps.csv")

slow_laps = df[df["lap_time_sec"] > 100].copy()

columns = [
    "season",
    "driver",
    "team",
    "lap_number",
    "lap_time_sec",
    "compound",
    "tyre_life",
    "track_status",
    "IsAccurate",
    "Deleted"
]

print("Slow laps above 100 seconds:", len(slow_laps))

print(
    slow_laps[columns]
    .sort_values(["season", "lap_time_sec"], ascending=[True, False])
    .to_string(index=False)
)

print("\nSlow laps by season:")
print(slow_laps.groupby("season").size())
