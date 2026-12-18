
import pandas as pd

raw = pd.read_csv("data/raw/saudi/saudi_all_laps.csv")
clean = pd.read_csv("data/processed/saudi/saudi_clean_laps.csv")

for name, df in [("RAW", raw), ("CLEANED", clean)]:
    print(f"\n========== {name} DATA ==========")

    print("Pit-in:", df["pit_in_time"].notna().sum())
    print("Pit-out:", df["pit_out_time"].notna().sum())

    print("\nPit-in accuracy:")
    print(df[df["pit_in_time"].notna()]["IsAccurate"].value_counts())

    print("\nPit-out accuracy:")
    print(df[df["pit_out_time"].notna()]["IsAccurate"].value_counts())
