
import pandas as pd
import os

# Load raw data
df = pd.read_csv("data/raw/laps.csv")

print("Original dataset:", df.shape)

# Convert lap time into seconds
df["LapTime"] = pd.to_timedelta(df["LapTime"]).dt.total_seconds()

# Remove missing lap times
df = df.dropna(subset=["LapTime"])

# Keep accurate timing records
df = df[df["IsAccurate"] == True]

# Remove deleted laps
df = df[df["Deleted"] == False]

# Remove pit-in and pit-out laps
df = df[df["PitInTime"].isna()]
df = df[df["PitOutTime"].isna()]

# Create processed folder
os.makedirs("data/processed", exist_ok=True)

# Save cleaned dataset
df.to_csv("data/processed/clean_laps.csv", index=False)

print("\nCleaning completed!")
print("Cleaned dataset:", df.shape)

print("\nRemaining missing values:")
print(df.isnull().sum())

print("\nTyre distribution:")
print(df["Compound"].value_counts())
