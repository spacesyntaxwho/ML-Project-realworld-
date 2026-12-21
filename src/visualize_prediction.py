import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv(
    "data/processed/saudi/saudi_prediction_errors.csv"
)

plt.figure(figsize=(9, 6))

plt.scatter(
    df["lap_time_sec"],
    df["predicted_time"],
    alpha=0.5
)

minimum = min(
    df["lap_time_sec"].min(),
    df["predicted_time"].min()
)

maximum = max(
    df["lap_time_sec"].max(),
    df["predicted_time"].max()
)

plt.plot(
    [minimum, maximum],
    [minimum, maximum],
    linestyle="--",
    label="Perfect Prediction"
)

plt.xlabel("Actual Lap Time (seconds)")
plt.ylabel("Predicted Lap Time (seconds)")
plt.title("Actual vs Predicted Lap Time — Saudi GP 2025")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    "data/processed/saudi/actual_vs_predicted.png",
    dpi=300
)

plt.show()