
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

df = pd.read_csv("data/processed/saudi/saudi_model_dataset.csv")

features = [
    "season",
    "driver",
    "team",
    "lap_number",
    "compound",
    "tyre_life",
    "stint_number"
]

X = df[features]
y = df["lap_time_sec"]

train = df["season"] < 2025
test = df["season"] == 2025

X_train = X[train]
X_test = X[test]

y_train = y[train]
y_test = y[test]

categorical_features = [
    "driver",
    "team",
    "compound"
]

preprocessor = ColumnTransformer(
    transformers=[
        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore"),
            categorical_features
        )
    ],
    remainder="passthrough"
)

model = Pipeline([
    ("preprocessor", preprocessor),
    ("regressor", LinearRegression())
])

model.fit(X_train, y_train)

y_pred = model.predict(X_test)

mae = mean_absolute_error(y_test, y_pred)
rmse = mean_squared_error(y_test, y_pred) ** 0.5
r2 = r2_score(y_test, y_pred)

print("========== MODEL RESULTS ==========")
print("Training samples:", len(X_train))
print("Testing samples:", len(X_test))

print(f"MAE: {mae:.3f} seconds")
print(f"RMSE: {rmse:.3f} seconds")
print(f"R2 Score: {r2:.3f}")

results = X_test.copy()
results["actual_time"] = y_test
results["predicted_time"] = y_pred
results["error"] = abs(y_test - y_pred)

print("\n========== SAMPLE PREDICTIONS ==========")
print(results.head(15).to_string(index=False))
