import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv(
    "data/processed/saudi/saudi_model_dataset.csv"
)

df = df[df["season"] < 2025]

for season in sorted(df["season"].unique()):

    season_data = df[df["season"] == season]

    plt.figure(figsize=(10, 6))

    for compound in ["SOFT", "MEDIUM", "HARD"]:

        data = season_data[
            season_data["compound"] == compound
        ]

        plt.scatter(
            data["tyre_life"],
            data["lap_time_sec"],
            alpha=0.4,
            label=compound
        )

    plt.xlabel("Tyre Age (Laps)")
    plt.ylabel("Lap Time (Seconds)")
    plt.title(f"Tyre Age vs Lap Time - {season}")
    plt.legend()
    plt.grid(alpha=0.2)
    plt.tight_layout()
    plt.show()