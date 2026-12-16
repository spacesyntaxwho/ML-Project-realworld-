
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

df = pd.read_csv("data/processed/ml_dataset.csv")

# 1. Lap time vs tyre age
plt.figure(figsize=(10, 5))
sns.scatterplot(
    data=df,
    x="TyreLife",
    y="LapTime",
    hue="Compound"
)
plt.title("Lap Time vs Tyre Age")
plt.xlabel("Tyre Age (Laps)")
plt.ylabel("Lap Time (Seconds)")
plt.savefig("data/processed/tyre_degradation.png")
plt.show()

# 2. Lap time by tyre compound
plt.figure(figsize=(8, 5))
sns.boxplot(
    data=df,
    x="Compound",
    y="LapTime"
)
plt.title("Lap Time Distribution by Tyre Compound")
plt.savefig("data/processed/compound_comparison.png")
plt.show()

# 3. Average lap time by driver
driver_times = df.groupby("Driver")["LapTime"].mean().sort_values()

plt.figure(figsize=(12, 6))
driver_times.plot(kind="bar")
plt.title("Average Lap Time by Driver")
plt.ylabel("Average Lap Time (Seconds)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("data/processed/driver_comparison.png")
plt.show()
