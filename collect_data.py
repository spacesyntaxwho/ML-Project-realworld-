
import fastf1
import pandas as pd
import os

# Create directories
os.makedirs("data/raw", exist_ok=True)
os.makedirs("cache", exist_ok=True)

# Configure cache
fastf1.Cache.configure(cache_dir="cache")

# Load race
session = fastf1.get_session(2024, "Abu Dhabi", "R")

print("Loading race data...")

session.load()

# Extract datasets
laps = session.laps
weather = session.weather_data
results = session.results
track_status = session.track_status

# Save datasets
laps.to_csv("data/raw/laps.csv", index=False)
weather.to_csv("data/raw/weather.csv", index=False)
results.to_csv("data/raw/results.csv", index=False)
track_status.to_csv("data/raw/track_status.csv", index=False)

print("\nData collection completed!")

print("Laps:", laps.shape)
print("Weather:", weather.shape)
print("Results:", results.shape)
print("Track status:", track_status.shape)
