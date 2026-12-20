import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

df = pd.read_csv("data/processed/saudi/saudi_model_dataset.csv")

df["rainfall"] = df["rainfall"].astype(int)

train = df[df["season"] < 2024]
validation = df[df["season"] == 2024]

basic_features = [
    "season",
    "driver",
    "team",
    "lap_number",
    "compound",
    "tyre_life",
    "stint_number"
]

experiments = {
    "Basic": [],
    "Track Temp": ["track_temp"],
    "Air Temp": ["air_temp"],
    "Humidity": ["humidity"],
    "Wind Speed": ["wind_speed"],
    "Rainfall": ["rainfall"],
    "All Weather": [
        "track_temp", "air_temp", "humidity",
        "wind_speed", "rainfall"
    ]
}

results = []

for name, extra_features in experiments.items():

    features = basic_features + extra_features

    X_train = train[features]
    y_train = train["lap_time_sec"]

    X_val = validation[features]
    y_val = validation["lap_time_sec"]

    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore"),
             ["driver", "team", "compound"])
        ],
        remainder="passthrough"
    )

    model = Pipeline([
        ("preprocessor", preprocessor),
        ("regressor", RandomForestRegressor(
            n_estimators=200,
            max_depth=15,
            random_state=42,
            n_jobs=-1
        ))
    ])

    model.fit(X_train, y_train)
    predictions = model.predict(X_val)

    results.append({
        "Experiment": name,
        "MAE": mean_absolute_error(y_val, predictions),
        "RMSE": mean_squared_error(y_val, predictions) ** 0.5,
        "R2": r2_score(y_val, predictions)
    })

    print(f"Completed: {name}")

results_df = pd.DataFrame(results)
results_df = results_df.sort_values("MAE")

print("\n========== EXPERIMENT RESULTS ==========")
print(results_df.to_string(index=False))

results_df.to_csv("feature_ablation_results.csv", index=False)