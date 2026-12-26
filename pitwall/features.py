from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CAT = ["driver", "team", "compound"]
BASE = CAT + ["season", "lap_number", "tyre_life", "stint_number", "track_temp"]
KEY = ["season", "driver", "lap_number"]


def load():
    d = pd.read_csv(ROOT / "data/processed/saudi/saudi_model_dataset.csv")
    r = pd.read_csv(ROOT / "data/raw/saudi/saudi_all_laps.csv")
    clean = r[
        r.IsAccurate.eq(True)
        & ~r.Deleted.eq(True)
        & r.lap_time_sec.notna()
        & r.track_status.astype(str).eq("1")
        & r.pit_in_time.isna()
        & r.pit_out_time.isna()
        & ~((r.season == 2021) & (r.lap_number == 17))
    ]
    pd.testing.assert_frame_equal(
        clean.sort_values(KEY)[d.columns].reset_index(drop=True), d
    )
    assert not d.isna().any().any() and not d.duplicated(KEY).any()
    assert (
        d.lap_number.between(1, 50).all()
        and (d[["tyre_life", "stint_number", "lap_time_sec"]] > 0).all().all()
    )
    d["legacy"] = d.track_temp
    d["start"] = pd.to_timedelta(
        clean.sort_values(KEY).LapStartTime.reset_index(drop=True)
    )
    w = pd.read_csv(ROOT / "data/weather.csv")
    w["Time"] = pd.to_timedelta(w.Time)
    w = w.sort_values("Time")
    # Verify event identity against the archived within-lap measurements.
    # This forward lookup is audit-only and never enters a feature.
    check = pd.merge_asof(
        d.sort_values("start"),
        w,
        by="season",
        left_on="start",
        right_on="Time",
        direction="forward",
    )
    if not (check.TrackTemp.eq(check.legacy) & check.AirTemp.eq(check.air_temp)).all():
        raise ValueError("Weather stream does not match the archived Saudi race")
    w["change"] = w.groupby("season").TrackTemp.diff().fillna(0)
    a = (
        pd.merge_asof(
            d.reset_index().sort_values("start"),
            w,
            left_on="start",
            right_on="Time",
            by="season",
            allow_exact_matches=False,
        )
        .sort_values("index")
        .reset_index(drop=True)
    )
    assert (a.Time < a.start).all()
    d[["track_temp", "air_temp", "humidity", "wind_speed", "rainfall", "change"]] = a[
        ["TrackTemp", "AirTemp", "Humidity", "WindSpeed", "Rainfall", "change"]
    ].astype(float)
    return d.drop(columns="start")


def derive(d):
    d = d.copy()
    g = d.groupby(["season", "driver", "stint_number"])
    runs = g.lap_number.diff().ne(1).cumsum()
    history = d.groupby(runs).lap_time_sec
    d["previous"] = history.shift()
    d["delta"] = d.previous - history.shift(2)
    for k in [3, 5]:
        roll = d.previous.groupby(runs).rolling(k, min_periods=1)
        d[f"mean{k}"] = roll.mean().droplevel(0)
    d["median"] = roll.median().droplevel(0)
    d["std"] = roll.std(ddof=0).droplevel(0)
    d["trend"] = d.previous - d.mean5
    d["relative"] = d.previous - d.previous.groupby(runs).expanding().mean().droplevel(
        0
    )
    d["warm"] = d.tyre_life.le(3).astype(int)
    for c in ["SOFT", "MEDIUM", "HARD"]:
        d[c] = d.tyre_life * d.compound.eq(c)
    d["fuel"] = 50 - d.lap_number
    d["progress"] = d.lap_number / 50
    return d.fillna(-1)
