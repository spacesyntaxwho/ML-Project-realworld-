
import pandas as pd
from pathlib import Path

# Load raw dataset
df = pd.read_csv("data/raw/saudi/saudi_all_laps.csv")

print("Original records:", len(df))

# Convert accuracy and deletion columns safely
df["IsAccurate"] = (
    df["IsAccurate"].astype(str).str.lower() == "true"
)

df["Deleted"] = (
    df["Deleted"].astype(str).str.lower() == "true"
)

# Keep only accurate, non-deleted laps with valid lap times
clean_df = df[
    (df["IsAccurate"]) &
    (~df["Deleted"]) &
    (df["lap_time_sec"].notna())
].copy()

# Exclude laps under Safety Car, VSC or red flag
status = clean_df["track_status"].fillna("").astype(str)

interrupted = (
    status.str.contains("4") |
    status.str.contains("5") |
    status.str.contains("6")
)

clean_df = clean_df[~interrupted].copy()

# Save processed dataset
output_path = Path("data/processed/saudi")
output_path.mkdir(parents=True, exist_ok=True)

clean_df.to_csv(
    output_path / "saudi_clean_laps.csv",
    index=False
)

print("\n========== CLEANING SUMMARY ==========")
print("Original records:", len(df))
print("Clean records:", len(clean_df))
print("Removed records:", len(df) - len(clean_df))

print("\nRecords per season:")
print(clean_df.groupby("season").size())

print("\nRemaining accuracy:")
print(clean_df["IsAccurate"].value_counts())

print("\nRemaining missing lap times:")
print(clean_df["lap_time_sec"].isna().sum())
