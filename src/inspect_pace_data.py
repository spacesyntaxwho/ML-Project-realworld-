
import pandas as pd

df = pd.read_csv("data/processed/saudi/saudi_pace_laps.csv")

print("========== SLOWEST 20 LAPS ==========")

print(
    df.nlargest(20, "lap_time_sec")[
        [
            "season",
            "driver",
            "team",
            "lap_number",
            "lap_time_sec",
            "compound",
            "tyre_life",
            "track_status"
        ]
    ].to_string(index=False)
)

print("\n========== TEAM NAMES BY SEASON ==========")

for season, group in df.groupby("season"):
    print(f"\n{season}:")
    print(sorted(group["team"].dropna().unique()))

print("\n========== DRIVER AND TEAM EXAMPLES ==========")

print(
    df[
        ["season", "driver", "team"]
    ].drop_duplicates().sort_values(
        ["season", "team", "driver"]
    ).to_string(index=False)
)
