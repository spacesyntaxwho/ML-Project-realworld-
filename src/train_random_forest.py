import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

df = pd.read_csv("data/processed/saudi/saudi_model_dataset.csv")

train = df[df["season"] < 2025]
test = df[df["season"] == 2025]

features = [
    "season", "driver", "team", "lap_number",
    "compound", "tyre_life", "stint_number"
]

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

print("========== RANDOM FOREST RESULTS ==========")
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

import matplotlib.pyplot as plt

feature_names = model.named_steps["preprocessor"].get_feature_names_out()

importances = model.named_steps["regressor"].feature_importances_

importance_df = pd.DataFrame({
    "Feature": feature_names,
    "Importance": importances
})

importance_df = importance_df.sort_values(
    by="Importance", ascending=False
)

print("\n========== FEATURE IMPORTANCE ==========")
print(importance_df.head(20).to_string(index=False))

plt.figure(figsize=(10, 6))
plt.barh(
    importance_df["Feature"].head(15)[::-1],
    importance_df["Importance"].head(15)[::-1]
)
plt.xlabel("Importance")
plt.title("F1 PITWALL - Feature Importance")
plt.tight_layout()
plt.show()