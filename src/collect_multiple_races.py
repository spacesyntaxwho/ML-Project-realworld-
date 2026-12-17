
import fastf1
import pandas as pd
import os

# Configure FastF1 cache
fastf1.Cache.configure(cache_dir="cache")

# Create output directory
os.makedirs("data/raw", exist_ok=True)

# Five races from the 2024 season
races = [
    "Bahrain",
    "Saudi Arabia",
    "Australia",
    "Japan",
    "Abu Dhabi"
]

all_laps = []

for race in races:
    print(f"\nLoading 2024 {race} Grand Prix...")

    try:
        session = fastf1.get_session(2024, race, "R")
        session.load()

        laps = session.laps.copy()

        # Add race information
        laps["Year"] = 2024
        laps["Event"] = race

        # Save individual race data
        filename = f"data/raw/{race.lower().replace(' ', '_')}_laps.csv"
        laps.to_csv(filename, index=False)

        all_laps.append(laps)

        print(f"Saved {len(laps)} laps for {race}")

    except Exception as e:
        print(f"Error loading {race}: {e}")

# Combine all successfully loaded races
if all_laps:
    combined = pd.concat(all_laps, ignore_index=True)

    combined.to_csv(
        "data/raw/all_races_laps.csv",
        index=False
    )

    print("\nData collection completed!")
    print("Total dataset shape:", combined.shape)
    print("Races collected:", combined["Event"].unique())
else:
    print("\nNo race data was collected.")
