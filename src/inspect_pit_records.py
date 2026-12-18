
import pandas as pd

df = pd.read_csv("data/raw/saudi/saudi_all_laps.csv")

pit_records = df[
    df["pit_in_time"].notna() |
    df["pit_out_time"].notna()
].copy()

columns = [
    "season",
    "driver",
    "lap_number",
    "stint_number",
    "compound",
    "tyre_life",
    "fresh_tyre",
    "pit_in_time",
    "pit_out_time",
    "lap_time_sec",
    "track_status",
    "IsAccurate"
]

print("Total pit records:", len(pit_records))

print("\n========== PIT RECORD DETAILS ==========")

print(
    pit_records[columns]
    .sort_values(["season", "driver", "lap_number"])
    .to_string(index=False)
)

print("\n========== PIT RECORDS BY SEASON ==========")

print(pit_records.groupby("season").size())

print("\n========== TYRE COMPOUNDS IN PIT RECORDS ==========")

print(pit_records["compound"].value_counts(dropna=False))


