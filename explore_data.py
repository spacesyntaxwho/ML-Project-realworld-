
import pandas as pd

df = pd.read_csv("data/raw/laps.csv")

print("Dataset Shape:", df.shape)

print("\nColumns:")
print(df.columns.tolist())

print("\nFirst 5 Rows:")
print(df.head())

print("\nMissing Values:")
print(df.isnull().sum())

print("\nTyre Compounds:")
print(df["Compound"].value_counts())

print("\nDrivers:")
print(df["Driver"].unique())
