import json
import pickle
import time

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import permutation_importance
from sklearn.metrics import r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from .features import BASE, CAT, ROOT, derive, load

OUT = ROOT / "reports"
PARAM = dict(
    n_estimators=300,
    max_depth=20,
    min_samples_split=5,
    min_samples_leaf=2,
    max_features="sqrt",
    random_state=42,
    n_jobs=-1,
)
pace = "previous delta mean3 mean5 median std trend relative".split()
tyres = "warm HARD MEDIUM SOFT".split()
race = ["fuel", "progress"]
env = "air_temp humidity wind_speed rainfall change".split()
groups = {
    "Original": BASE[:-1] + ["legacy"],
    "Baseline": BASE,
    "Previous": BASE + ["previous"],
    "Rolling": BASE + pace,
    "Tyres": BASE + tyres,
    "Progress": BASE + race,
    "Weather": BASE + env,
    "Pace + tyres": BASE + pace + tyres,
    "Combined": BASE + pace + tyres + race + env,
}


def fit(train, cols):
    model = Pipeline(
        [
            (
                "features",
                ColumnTransformer(
                    [
                        ("cat", OneHotEncoder(handle_unknown="ignore"), CAT),
                        ("num", "passthrough", cols[3:]),
                    ]
                ),
            ),
            ("rf", RandomForestRegressor(**PARAM)),
        ]
    )
    model.fit(train[cols], train.lap_time_sec)
    model[-1].n_jobs = 1
    return model


def scores(y, p):
    e = p - y
    a = np.abs(e)
    return dict(
        n=len(e),
        mae=a.mean(),
        rmse=np.sqrt(np.mean(e**2)),
        median=np.median(a),
        bias=e.mean(),
        p90=np.percentile(a, 90),
        p95=np.percentile(a, 95),
        r2=r2_score(y, p) if len(y) > 1 else None,
    )


def split(d, year):
    return d[d.season < year], d[d.season == year].copy()


def main():
    d = derive(load())
    d["age"] = pd.cut(d.tyre_life, [0, 5, 10, 20, 30, 40, 44, 100]).astype(str)
    d["phase"] = pd.cut(d.lap_number, [0, 16, 33, 50]).astype(str)
    d["temperature"] = d.track_temp.round()
    d["available"] = d.previous.gt(0)
    results = []
    sub = []
    details = []
    width = {}
    for year in [2024, 2022, 2023, 2025]:
        tr, t = split(d, year)
        if year == 2025:
            best = min(
                [
                    x
                    for x in results
                    if x["year"] == 2024
                    and x["name"] not in ("Original", "Persistence")
                ],
                key=lambda x: x["mae"],
            )["name"]
            print("Selected", best, flush=True)
        for name, cols in {**groups, "Persistence": ["previous"]}.items():
            model = fit(tr, cols) if name != "Persistence" else None
            x = t[cols]

            def predict(frame):
                return model.predict(frame) if model else frame.previous.to_numpy()

            pred = predict(x)
            start = time.perf_counter()
            for _ in range(5):
                predict(x.iloc[:1])
            ms = (time.perf_counter() - start) * 200
            z = t.copy()
            z["prediction"] = pred
            if not model:
                z = z[z.available].copy()
            z["error"] = z.prediction - z.lap_time_sec
            if year == 2024:
                width[name] = np.quantile(z.error.abs(), 0.9, method="higher")
            key = dict(year=year, name=name)
            row = dict(
                **key,
                **scores(z.lap_time_sec, z.prediction),
                ms=ms,
                bytes=len(pickle.dumps(model)) if model else 0,
                coverage=(z.error.abs() <= width[name]).mean(),
            )
            results.append(row)
            print(year, name, round(row["mae"], 5), flush=True)
            for dim in [
                "driver",
                "team",
                "compound",
                "age",
                "phase",
                "temperature",
                "stint_number",
                "available",
            ]:
                for val, b in z.groupby(dim):
                    sub.append(
                        dict(
                            **key,
                            dimension=dim,
                            value=str(val),
                            **scores(b.lap_time_sec, b.prediction),
                        )
                    )
            details.append(
                z[
                    [
                        "season",
                        "driver",
                        "lap_number",
                        "lap_time_sec",
                        "prediction",
                        "error",
                    ]
                ].assign(name=name)
            )
            if year == 2025 and name in ("Baseline", best):
                if name == "Baseline":
                    sim = model
                if name == best:
                    final = model
                    imp = dict(
                        zip(
                            model[0].get_feature_names_out(),
                            model[-1].feature_importances_,
                        )
                    )
                    perm = dict(
                        zip(
                            cols,
                            permutation_importance(
                                model,
                                x,
                                t.lap_time_sec,
                                n_repeats=4,
                                random_state=42,
                                scoring="neg_mean_absolute_error",
                            ).importances_mean,
                        )
                    )
    joblib.dump((final, sim), ROOT / "models/pitwall.joblib", compress=3)
    pd.DataFrame(sub).to_csv(OUT / "groups.csv", index=False)
    pd.concat(details).to_csv(OUT / "predictions.csv", index=False)
    (OUT / "results.json").write_text(
        json.dumps(
            dict(
                best=best,
                params=PARAM,
                features=groups,
                results=results,
                width=width,
                importance=imp,
                permutation=perm,
            ),
            indent=2,
            allow_nan=False,
        )
    )


if __name__ == "__main__":
    main()
