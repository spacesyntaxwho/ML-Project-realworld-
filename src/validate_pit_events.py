
import pandas as pd

df = pd.read_csv("data/raw/saudi/saudi_all_laps.csv")

pit_in = df["pit_in_time"].notna()
pit_out = df["pit_out_time"].notna()

print("========== PIT EVENT VALIDATION ==========")

print("Pit-in events:", pit_in.sum())
print("Pit-out events:", pit_out.sum())

print("Both timestamps present:", (pit_in & pit_out).sum())
print("Only pit-in:", (pit_in & ~pit_out).sum())
print("Only pit-out:", (~pit_in & pit_out).sum())

print("\n========== MISSING STINT INFORMATION ==========")

pit_records = df[pit_in | pit_out]

for col in ["stint_number", "compound", "tyre_life"]:
    print(f"{col}: {pit_records[col].isna().sum()} missing")

print("\n========== PIT RECORDS WITH BOTH TIMESTAMPS ==========")

print(
    df[pit_in & pit_out][
        ["season", "driver", "lap_number",
         "stint_number", "pit_in_time", "pit_out_time"]
    ].to_string(index=False)
)

print("\n========== PIT EVENTS BY SEASON ==========")

print(
    pit_records.groupby("season").agg(
        pit_in=("pit_in_time", lambda x: x.notna().sum()),
        pit_out=("pit_out_time", lambda x: x.notna().sum())
    )
)
