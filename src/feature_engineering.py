
import pandas as pd

# Load cleaned dataset
df = pd.read_csv("data/processed/clean_laps.csv")

# Select useful features
features = [
    "Driver",
    "Team",
    "Compound",
    "TyreLife",
    "LapNumber",
    "Stint",
    "TrackStatus",
    "FreshTyre",
    "LapTime"
]

df = df[features].copy()

# Encode fresh tyre as integer
df["FreshTyre"] = df["FreshTyre"].astype(int)

# Save processed dataset
df.to_csv(
    "data/processed/ml_dataset.csv",
    index=False
)

print("Feature engineering completed!")

print("\nDataset shape:", df.shape)

print("\nFinal columns:")
print(df.columns.tolist())

print("\nFirst five rows:")
print(df.head())

print("\nMissing values:")
print(df.isnull().sum())
