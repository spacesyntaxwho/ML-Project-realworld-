
import fastf1
import pandas as pd
from pathlib import Path

# Paths
DATA_PATH = Path("data/processed/saudi/saudi_model_dataset.csv")
CACHE_PATH = Path("data/cache")

CACHE_PATH.mkdir(parents=True, exist_ok=True)
fastf1.Cache.enable_cache(str(CACHE_PATH))

# Load our dataset
df = pd.read_csv(DATA_PATH)

# Find laps above 100 seconds
slow_laps = df[df["lap_time_sec"] > 100]

results = []

# Load each season's race session only once
sessions = {}

for _, row in slow_laps.iterrows():

    season = int(row["season"])
    driver = row["driver"]
    lap_number = int(row["lap_number"])

    print(f"Checking {season} | {driver} | Lap {lap_number}")

    if season not in sessions:
        session = fastf1.get_session(
            season,
            "Saudi Arabian Grand Prix",
            "R"
        )

        session.load(
            telemetry=False,
            weather=False,
            messages=False
        )

        sessions[season] = session

    session = sessions[season]

    # Find the original lap
    lap = session.laps[
        (session.laps["Driver"] == driver) &
        (session.laps["LapNumber"] == lap_number)
    ]

    if lap.empty:
        print("Original lap not found")
        continue

    lap = lap.iloc[0]

    results.append({
        "season": season,
        "driver": driver,
        "lap_number": lap_number,
        "dataset_lap_time": row["lap_time_sec"],
        "fastf1_lap_time": (
            lap["LapTime"].total_seconds()
            if pd.notna(lap["LapTime"]) else None
        ),
        "pit_in": pd.notna(lap["PitInTime"]),
        "pit_out": pd.notna(lap["PitOutTime"]),
        "track_status": lap["TrackStatus"],
        "is_accurate": lap["IsAccurate"],
        "deleted": lap["Deleted"],
        "deleted_reason": lap["DeletedReason"],
        "compound": lap["Compound"],
        "tyre_life": lap["TyreLife"]
    })

# Save investigation report
report = pd.DataFrame(results)

output_path = Path(
    "data/processed/saudi/slow_laps_investigation.csv"
)

report.to_csv(output_path, index=False)

print("\nInvestigation completed!")
print(report.to_string(index=False))
print(f"\nSaved report: {output_path}")
