import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv(
    "data/processed/saudi/saudi_model_dataset.csv"
)

df = df[df["season"] < 2025].copy()

df = df.sort_values(
    ["season", "driver", "stint_number", "lap_number"]
)

groups = df.groupby(["season", "driver", "stint_number"])

df["lap_delta"] = groups["lap_time_sec"].diff()
df["lap_gap"] = groups["lap_number"].diff()

df = df[df["lap_gap"] == 1].copy()

print(df["lap_delta"].describe())

plt.figure(figsize=(10, 6))

plt.scatter(
    df["tyre_life"],
    df["lap_delta"],
    alpha=0.3
)

plt.axhline(y=0, linestyle="--")

plt.xlabel("Tyre Age (Laps)")
plt.ylabel("Lap Time Delta (Seconds)")
plt.title("Tyre Age vs Consecutive Lap Time Delta")

plt.tight_layout()
plt.show()

df["tyre_age_group"] = pd.cut(
    df["tyre_life"],
    bins=[0, 5, 10, 20, 30, 40, 50]
)

summary = df.groupby(
    "tyre_age_group", observed=True
)["lap_delta"].agg(
    samples="count",
    mean="mean",
    median="median",
    std="std"
)

print(summary.round(3))