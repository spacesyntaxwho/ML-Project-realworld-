
import fastf1
import pandas as pd
import numpy as np
import os

fastf1.Cache.configure(cache_dir="cache")

OUTPUT_DIR = "data/raw/saudi"
os.makedirs(OUTPUT_DIR, exist_ok=True)

YEARS = [2021, 2022, 2023, 2024, 2025]


def seconds(value):
    if pd.isna(value):
        return np.nan

    return pd.to_timedelta(value).total_seconds()


def extract_telemetry(lap):
    try:
        telemetry = lap.get_car_data()

        if telemetry.empty:
            return {}

        result = {}

        # Speed
        if "Speed" in telemetry:
            result["speed_max"] = telemetry["Speed"].max()
            result["speed_mean"] = telemetry["Speed"].mean()
            result["speed_min"] = telemetry["Speed"].min()

        # Throttle
        if "Throttle" in telemetry:
            throttle = telemetry["Throttle"]

            result["throttle_full_pct"] = (
                (throttle > 95).mean() * 100
            )

            result["throttle_mean"] = throttle.mean()
            result["throttle_std"] = throttle.std()

        # Braking
        if "Brake" in telemetry:
            result["brake_pct"] = (
                telemetry["Brake"].astype(bool).mean() * 100
            )

        # Gear changes
        if "nGear" in telemetry:
            gears = telemetry["nGear"].dropna()
            result["gear_shifts_count"] = (
                gears.diff().ne(0).sum()
            )

        # DRS activations
        if "DRS" in telemetry:
            drs = telemetry["DRS"].fillna(0) > 0
            result["drs_count"] = (
                drs & ~drs.shift(fill_value=False)
            ).sum()

        return result

    except Exception as e:
        return {}


def extract_lap_weather(lap):
    try:
        weather = lap.get_weather_data()

        return {
            "track_temp": weather.get("TrackTemp", np.nan),
            "air_temp": weather.get("AirTemp", np.nan),
            "humidity": weather.get("Humidity", np.nan),
            "air_pressure": weather.get("Pressure", np.nan),
            "wind_speed": weather.get("WindSpeed", np.nan),
            "wind_direction": weather.get("WindDirection", np.nan),
            "rainfall": weather.get("Rainfall", np.nan)
        }

    except Exception:
        return {}


all_laps = []

for year in YEARS:
    print(f"\nLoading Saudi Arabian GP {year}...")

    try:
        schedule = fastf1.get_event_schedule(year)

        events = schedule[
            schedule["EventName"] == "Saudi Arabian Grand Prix"
        ]

        if events.empty:
            print("Event not found. Skipping.")
            continue

        event = events.iloc[0]

        session = fastf1.get_session(
            year,
            event["EventName"],
            "R"
        )

        session.load(
            laps=True,
            telemetry=True,
            weather=True,
            messages=True
        )

        laps = session.laps.copy()

        print("Extracting lap-level information...")

        records = []

        for _, lap in laps.iterrows():
            lap_data = lap.to_dict()

            # Identifiers
            lap_data["season"] = year
            lap_data["round_number"] = event["RoundNumber"]
            lap_data["circuit_name"] = event["Location"]
            lap_data["session_type"] = "Race"

            # Target and sector times in seconds
            lap_data["lap_time_sec"] = seconds(
                lap_data.get("LapTime")
            )

            for sector in [1, 2, 3]:
                key = f"Sector{sector}Time"

                lap_data[f"sector_{sector}_time"] = seconds(
                    lap_data.get(key)
                )

            # Standardized names
            lap_data["driver"] = lap_data.get("Driver")
            lap_data["team"] = lap_data.get("Team")
            lap_data["stint_number"] = lap_data.get("Stint")
            lap_data["lap_number"] = lap_data.get("LapNumber")
            lap_data["compound"] = lap_data.get("Compound")
            lap_data["tyre_life"] = lap_data.get("TyreLife")
            lap_data["fresh_tyre"] = lap_data.get("FreshTyre")
            lap_data["pit_in_time"] = lap_data.get("PitInTime")
            lap_data["pit_out_time"] = lap_data.get("PitOutTime")
            lap_data["track_status"] = lap_data.get("TrackStatus")
            lap_data["position"] = lap_data.get("Position")

            # Weather
            lap_data.update(extract_lap_weather(lap))

            # Telemetry summaries
            lap_data.update(extract_telemetry(lap))

            records.append(lap_data)

        race_df = pd.DataFrame(records)

        filename = f"{OUTPUT_DIR}/saudi_{year}_laps.csv"
        race_df.to_csv(filename, index=False)

        all_laps.append(race_df)

        print(f"Saved {len(race_df)} laps for {year}")

    except Exception as e:
        print(f"Error in {year}: {e}")

if all_laps:
    combined = pd.concat(all_laps, ignore_index=True)

    combined.to_csv(
        f"{OUTPUT_DIR}/saudi_all_laps.csv",
        index=False
    )

    print("\n========== COLLECTION SUMMARY ==========")
    print("Dataset shape:", combined.shape)
    print("\nRecords per season:")
    print(combined.groupby("season").size())

    print("\nMissing values in important columns:")
    important = [
        "lap_time_sec",
        "track_temp",
        "air_temp",
        "speed_mean",
        "throttle_mean",
        "brake_pct"
    ]

    print(combined[important].isna().sum())

else:
    print("No data was collected.")

