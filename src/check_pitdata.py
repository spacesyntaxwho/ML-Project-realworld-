
import pandas as pd

df = pd.read_csv("data/raw/saudi/saudi_all_laps.csv")

print("Pit-in column:")
print(df["pit_in_time"].notna().sum())

print("\nPit-out column:")
print(df["pit_out_time"].notna().sum())

print("\nPit-in by season:")
print(df.groupby("season")["pit_in_time"].apply(
    lambda x: x.notna().sum()
))

print("\nPit-out by season:")
print(df.groupby("season")["pit_out_time"].apply(
    lambda x: x.notna().sum()
))

print("\nTrack status counts:")
print(df["track_status"].value_counts().sort_index())
