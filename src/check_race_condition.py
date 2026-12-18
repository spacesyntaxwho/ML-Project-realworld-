
import fastf1
import pandas as pd

fastf1.Cache.configure(cache_dir="data/cache")

df = pd.read_csv(
    "data/processed/saudi/slow_laps_investigation.csv"
)

for season in df["season"].unique():

    session = fastf1.get_session(
        int(season),
        "Saudi Arabian Grand Prix",
        "R"
    )

    session.load(
    telemetry=False,
    weather=False,
    messages=True

    )
    session_start = session.session_start_time




    print(f"\n========== {season} ==========")

    messages = session.race_control_messages.copy()

    # Convert datetime into elapsed session time
    messages["SessionTime"] = (
    messages["Time"] - session_start
   )

    for _, row in df[df["season"] == season].iterrows():

        lap = session.laps[
            (session.laps["Driver"] == row["driver"]) &
            (session.laps["LapNumber"] == row["lap_number"])
        ]

        if lap.empty:
            continue

        lap = lap.iloc[0]

        start = lap["LapStartTime"]
        end = lap["Time"]

        relevant = messages[
            (messages["SessionTime"] >= start) &
            (messages["SessionTime"] <= end)
        ]

        print(
            f"\n{row['driver']} | Lap {row['lap_number']}"
        )

        if relevant.empty:
            print("No race-control messages during this lap.")

        else:
            print(
                relevant[
                    [
                        "Time",
                        "Category",
                        "Message",
                        "Flag",
                        "Scope",
                        "Sector"
                    ]
                ].to_string(index=False)
            )

print("Session start:", session_start)
print("Message time:", messages["Time"].head())
print("Lap start:", session.laps["LapStartTime"].head())
print("Converted time:", messages["SessionTime"].head())