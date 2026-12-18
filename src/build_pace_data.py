
import pandas as pd

df = pd.read_csv("data/raw/saudi/saudi_all_laps.csv")

def to_bool(series):
    return series.astype(str).str.lower().isin(["true", "1"])

df["track_status"] = (
    df["track_status"].fillna("").astype(str).str.strip()
)

valid = (
    to_bool(df["IsAccurate"])
    & ~to_bool(df["Deleted"])
    & df["lap_time_sec"].notna()
    & (df["track_status"] == "1")
    & df["pit_in_time"].isna()
    & df["pit_out_time"].isna()
)

pace_df = df[valid].copy()

pace_df = pace_df.sort_values(
    ["season", "driver", "lap_number"]
)

pace_df.to_csv(
    "data/processed/saudi/saudi_pace_laps.csv",
    index=False
)

print("Original records:", len(df))
print("Pace records:", len(pace_df))

print("\nRecords per season:")
print(pace_df.groupby("season").size())

print("\nMissing values:")
print(pace_df.isna().sum().sort_values(ascending=False).head(15))

print("\nDataset shape:", pace_df.shape)
print("Saved: data/processed/saudi/saudi_pace_laps.csv")
