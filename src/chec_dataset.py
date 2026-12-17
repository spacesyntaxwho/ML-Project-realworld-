
import pandas as pd

df = pd.read_csv("data/raw/saudi/saudi_all_laps.csv")

print("========== DATASET OVERVIEW ==========")
print("Shape:", df.shape)
print("Seasons:", sorted(df["season"].unique()))
print("Drivers:", df["driver"].nunique())

print("\n========== MISSING VALUES ==========")
missing = df.isnull().sum()
missing = missing[missing > 0].sort_values(ascending=False)
print(missing)

print("\n========== LAP TIME ANALYSIS ==========")
print(df["lap_time_sec"].describe())

print("\n========== TYRE COMPOUNDS ==========")
print(df["compound"].value_counts(dropna=False))

print("\n========== TYRE LIFE ==========")
print(df["tyre_life"].describe())

print("\n========== TELEMETRY CHECK ==========")
telemetry_columns = [
    "speed_max",
    "speed_mean",
    "speed_min",
    "throttle_full_pct",
    "throttle_mean",
    "throttle_std",
    "brake_pct",
    "gear_shifts_count",
    "drs_count"
]

print(df[telemetry_columns].describe())

print("\n========== WEATHER CHECK ==========")
weather_columns = [
    "track_temp",
    "air_temp",
    "humidity",
    "air_pressure",
    "wind_speed",
    "wind_direction",
    "rainfall"
]

print(df[weather_columns].describe())

print("\n========== RECORDS PER SEASON ==========")
print(df.groupby("season").size())

print("\n========== DUPLICATE CHECK ==========")
duplicates = df.duplicated(
    subset=["season", "driver", "lap_number"]
).sum()

print("Duplicate lap records:", duplicates)
