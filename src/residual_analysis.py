import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv(
    "data/processed/saudi/saudi_prediction_errors.csv"
)

plt.figure(figsize=(9, 6))

plt.hist(df["error"], bins=40, edgecolor="black")

plt.axvline(0, linestyle="--")

plt.xlabel("Prediction Error (seconds)")
plt.ylabel("Frequency")
plt.title("Random Forest — Residual Distribution")

plt.tight_layout()

plt.savefig(
    "data/processed/saudi/residual_distribution.png",
    dpi=300
)

plt.show()

plt.figure(figsize=(9, 6))

plt.scatter(
    df["predicted_time"],
    df["error"],
    alpha=0.5
)

plt.axhline(0, linestyle="--")

plt.xlabel("Predicted Lap Time (seconds)")
plt.ylabel("Residual (seconds)")
plt.title("Random Forest — Residual vs Predicted")

plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    "data/processed/saudi/residual_vs_predicted.png",
    dpi=300
)

plt.show()

plt.figure(figsize=(9, 6))

plt.scatter(
    df["tyre_life"],
    df["error"],
    alpha=0.5
)

plt.axhline(0, linestyle="--")

plt.xlabel("Tyre Life (Laps)")
plt.ylabel("Residual (seconds)")
plt.title("Random Forest — Residual vs Tyre Life")

plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    "data/processed/saudi/residual_vs_tyre_life.png",
    dpi=300
)

plt.show()
plt.figure(figsize=(9, 6))

plt.scatter(
    df["lap_number"],
    df["error"],
    alpha=0.5
)

plt.axhline(0, linestyle="--")

plt.xlabel("Race Lap Number")
plt.ylabel("Residual (seconds)")
plt.title("Random Forest — Residual vs Lap Number")

plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    "data/processed/saudi/residual_vs_lap_number.png",
    dpi=300
)

plt.show()

plt.figure(figsize=(9, 6))

plt.scatter(
    df["predicted_time"],
    df["error"],
    alpha=0.5
)

plt.axhline(0, linestyle="--")

plt.xlabel("Predicted Lap Time (seconds)")
plt.ylabel("Residual (seconds)")
plt.title("Random Forest — Residual vs Predicted Time")

plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    "data/processed/saudi/residual_vs_predicted.png",
    dpi=300
)

plt.show()

cluster = df[
    df["predicted_time"].between(93.8, 94.1)
].copy()

print("\nPredictions near 94 seconds:", len(cluster))

print(
    cluster.sort_values("error", ascending=False)[
        [
            "driver",
            "team",
            "lap_number",
            "compound",
            "tyre_life",
            "stint_number",
            "lap_time_sec",
            "predicted_time",
            "error"
        ]
    ].head(15).to_string(index=False)
)