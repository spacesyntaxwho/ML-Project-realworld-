import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

df = pd.read_csv(
    "data/processed/saudi/saudi_engineered_dataset.csv"
)

train = df[df["season"] < 2024]
val = df[df["season"] == 2024]

categorical = ["driver", "team", "compound"]

basic = [
    "season",
    "driver",
    "team",
    "lap_number",
    "compound",
    "tyre_life",
    "stint_number"
]

engineered = ["race_progress", "estimated_fuel_load"]

experiments = {
    "Basic": basic,
    "Basic + Track Temp": basic + ["track_temp"],
    "Basic + Engineered": basic + engineered,
    "Basic + Engineered + Track Temp":
        basic + engineered + ["track_temp"]
}

results = []

for name, features in experiments.items():

    cat_cols = [c for c in features if c in categorical]
    num_cols = [c for c in features if c not in categorical]

    preprocessor = ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
        ("num", "passthrough", num_cols)
    ])

    model = Pipeline([
        ("preprocessor", preprocessor),
        ("rf", RandomForestRegressor(
            n_estimators=200,
            max_depth=15,
            random_state=42,
            n_jobs=-1
        ))
    ])

    model.fit(train[features], train["lap_time_sec"])

    predictions = model.predict(val[features])

    mae = mean_absolute_error(val["lap_time_sec"], predictions)
    rmse = mean_squared_error(
        val["lap_time_sec"], predictions
    ) ** 0.5
    r2 = r2_score(val["lap_time_sec"], predictions)

    results.append({
        "Model": name,
        "MAE": mae,
        "RMSE": rmse,
        "R2": r2
    })

    print(f"\n{name}")
    print(f"MAE:  {mae:.4f}")
    print(f"RMSE: {rmse:.4f}")
    print(f"R2:   {r2:.4f}")

results = pd.DataFrame(results)

print("\nFinal Comparison")
print(results.to_string(index=False))

results.to_csv(
    "data/processed/saudi/feature_engineering_results.csv",
    index=False
)