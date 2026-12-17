
import pandas as pd

df = pd.read_csv("data/raw/saudi/saudi_all_laps.csv")

status = df["track_status"].fillna("").astype(str)

df["has_yellow"] = status.str.contains("2")
df["has_safety_car"] = status.str.contains("4")
df["has_red_flag"] = status.str.contains("5")
df["has_vsc"] = status.str.contains("6")

df["track_clear"] = status.eq("1")

print("STATUS FLAG COUNTS")

flags = [
    "has_yellow",
    "has_safety_car",
    "has_red_flag",
    "has_vsc",
    "track_clear"
]

for col in flags:
    print(f"{col}: {df[col].sum()}")

print("\nACCURACY BY TRACK CONDITION")

for col in flags:
    print(f"\n{col}")
    print(
        df.groupby(col)["IsAccurate"]
        .value_counts(dropna=False)
    )

print("\nRECORDS WITH RED FLAGS")

print(
    df[df["has_red_flag"]][
        ["season", "driver", "lap_number",
         "lap_time_sec", "track_status", "IsAccurate"]
    ].to_string(index=False)
)
