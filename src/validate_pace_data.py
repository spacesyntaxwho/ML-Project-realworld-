
import pandas as pd

df = pd.read_csv("data/processed/saudi/saudi_pace_laps.csv")

print("========== REQUIRED FEATURES ==========")

required = [
    "season",
    "driver",
    "team",
    "lap_number",
    "lap_time_sec",
    "compound",
    "tyre_life",
    "stint_number",
    "track_temp",
    "air_temp"
]

for col in required:
    if col in df.columns:
        print(f"{col}: {df[col].isna().sum()} missing")
    else:
        print(f"{col}: COLUMN NOT FOUND")

print("\n========== TYRE COMPOUNDS ==========")
print(df["compound"].value_counts(dropna=False))

print("\n========== DRIVERS ==========")
print("Unique drivers:", df["driver"].nunique())
print(sorted(df["driver"].dropna().unique()))

print("\n========== TEAMS ==========")
print("Unique teams:", df["team"].nunique())
print(sorted(df["team"].dropna().unique()))

print("\n========== LAP TIME ==========")
print(df["lap_time_sec"].describe())

print("\n========== TYRE LIFE ==========")
print(df["tyre_life"].describe())

print("\n========== LAP NUMBER ==========")
print(df["lap_number"].describe())

print("\n========== SEASON AND COMPOUND ==========")
print(pd.crosstab(df["season"], df["compound"]))

print("\n========== FINAL CHECKS ==========")
print("Duplicate records:", df.duplicated().sum())
print("Non-clear track status:",
      (df["track_status"].astype(str) != "1").sum())
print("Missing target:", df["lap_time_sec"].isna().sum())
