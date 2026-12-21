import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv(
    "data/processed/saudi/saudi_model_dataset.csv"
)

df = df[df["season"] < 2025]

plt.figure(figsize=(10, 6))

plt.scatter(
    df["tyre_life"],
    df["lap_time_sec"],
    alpha=0.3
)

plt.xlabel("Tyre Age (Laps)")
plt.ylabel("Lap Time (Seconds)")
plt.title("Tyre Age vs Lap Time")

plt.show()