
import pandas as pd

df = pd.read_csv("data/processed/saudi/saudi_model_dataset.csv")

print("========== DATASET ==========")
print("Shape:", df.shape)
print("\nData types:")
print(df.dtypes)

print("\n========== MISSING VALUES ==========")
print(df.isna().sum())

print("\n========== CATEGORICAL FEATURES ==========")
for col in ["driver", "team", "compound"]:
    print(f"\n{col}:")
    print(df[col].value_counts(dropna=False))

print("\n========== WEATHER COVERAGE ==========")
weather = [
    "track_temp",
    "air_temp",
    "humidity",
    "wind_speed",
    "rainfall"
]

for col in weather:
    print(
        f"{col}: "
        f"{df[col].notna().sum()} available, "
        f"{df[col].isna().sum()} missing"
    )

print("\n========== LAP-TIME TARGET ==========")
print(df["lap_time_sec"].describe())

print("\n========== SEASON / TYRE DISTRIBUTION ==========")
print(pd.crosstab(df["season"], df["compound"]))
