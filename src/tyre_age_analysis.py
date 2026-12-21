import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv(
    "data/processed/saudi/saudi_model_dataset.csv"
)

train = df[df["season"] < 2025]
test = df[df["season"] == 2025]

plt.figure(figsize=(10, 6))

plt.hist(
    train["tyre_life"],
    bins=25,
    alpha=0.6,
    label="Training (2021-2024)"
)

plt.hist(
    test["tyre_life"],
    bins=25,
    alpha=0.6,
    label="Testing (2025)"
)

plt.xlabel("Tyre Life (Laps)")
plt.ylabel("Number of Laps")
plt.title("Tyre Life Distribution")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.show()

print("Training samples above 35 laps:",
      len(train[train["tyre_life"] > 35]))

print("Testing samples above 35 laps:",
      len(test[test["tyre_life"] > 35]))

errors = pd.read_csv(
    "data/processed/saudi/saudi_prediction_errors.csv"
)

errors["tyre_age_group"] = pd.cut(
    errors["tyre_life"],
    bins=[0, 5, 10, 20, 30, 40, 44, float("inf")],
    right=True
)

summary = errors.groupby(
    "tyre_age_group", observed=True
).agg(
    samples=("error", "count"),
    MAE=("absolute_error", "mean"),
    mean_error=("error", "mean")
)

print("\nError by Tyre Age:")
print(summary.round(3).to_string())

print("\nMaximum training tyre life:", train["tyre_life"].max())
print("Maximum testing tyre life:", test["tyre_life"].max())