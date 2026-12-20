import pandas as pd
import matplotlib.pyplot as plt

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.inspection import permutation_importance

df = pd.read_csv("data/processed/saudi/saudi_model_dataset.csv")

df["rainfall"] = df["rainfall"].astype(int)

features = [
    "season",
    "driver",
    "team",
    "lap_number",
    "compound",
    "tyre_life",
    "stint_number",
    "track_temp",
    "air_temp",
    "humidity",
    "wind_speed",
    "rainfall"
]

train = df[df["season"] < 2025]
test = df[df["season"] == 2025]

X_train = train[features]
y_train = train["lap_time_sec"]

X_test = test[features]
y_test = test["lap_time_sec"]

categorical = ["driver", "team", "compound"]

preprocessor = ColumnTransformer(
    transformers=[
        ("cat", OneHotEncoder(handle_unknown="ignore"), categorical)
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

y_pred = model.predict(X_test)

mae = mean_absolute_error(y_test, y_pred)
rmse = mean_squared_error(y_test, y_pred) ** 0.5
r2 = r2_score(y_test, y_pred)

print("========== RANDOM FOREST V2 RESULTS ==========")
print("Training samples:", len(train))
print("Testing samples:", len(test))
print(f"MAE: {mae:.3f} seconds")
print(f"RMSE: {rmse:.3f} seconds")
print(f"R2 Score: {r2:.3f}")

results = test[features].copy()

results["actual_time"] = y_test
results["predicted_time"] = y_pred
results["error"] = abs(y_test - y_pred)

print("\n========== SAMPLE PREDICTIONS ==========")
print(results.head(15).to_string(index=False))

result = permutation_importance(
    model,
    X_test,
    y_test,
    scoring="neg_mean_absolute_error",
    n_repeats=5,
    random_state=42,
    n_jobs=-1
)

importance_df = pd.DataFrame({
    "Feature": features,
    "MAE increase": result.importances_mean
}).sort_values("MAE increase", ascending=False)

print("\n========== FEATURE IMPORTANCE ==========")
print(importance_df.to_string(index=False))

plt.figure(figsize=(10, 6))
plt.barh(
    importance_df["Feature"][::-1],
    importance_df["MAE increase"][::-1]
)
plt.xlabel("MAE increase (seconds)")
plt.title("F1 PITWALL - Random Forest V2 Feature Importance")
plt.tight_layout()
plt.show()