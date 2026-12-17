
import pandas as pd

df = pd.read_csv("data/raw/saudi/saudi_all_laps.csv")

# Inspect laps 10 to 20 from the 2021 race
data = df[
    (df["season"] == 2021) &
    (df["lap_number"].between(10, 20))
]

columns = [
    "driver",
    "lap_number",
    "lap_time_sec",
    "IsAccurate",
    "Deleted",
    "track_status",
    "PitInTime",
    "PitOutTime",
    "compound",
    "position"
]

print(data[columns].sort_values(
    ["lap_number", "driver"]
).to_string(index=False))

print("\nTRACK STATUS DISTRIBUTION")
print(data["track_status"].value_counts(dropna=False))

print("\nACCURACY BY LAP")
print(
    data.groupby("lap_number")["IsAccurate"]
    .value_counts(dropna=False)
)
