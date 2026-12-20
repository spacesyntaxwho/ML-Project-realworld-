import pandas as pd
import joblib

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

df = pd.read_csv(
    "data/processed/saudi/saudi_model_dataset.csv"
)

train = df[df["season"] <= 2024]
test = df[df["season"] == 2025]

categorical = ["driver", "team", "compound"]

numerical = [
    "season",
    "lap_number",
    "tyre_life",
    "stint_number",
    "track_temp"
]

features = categorical + numerical

X_train = train[features]
y_train = train["lap_time_sec"]

X_test = test[features]
y_test = test["lap_time_sec"]

preprocessor = ColumnTransformer([
    ("cat", OneHotEncoder(handle_unknown="ignore"), categorical),
    ("num", "passthrough", numerical)
])

model = Pipeline([
    ("preprocessor", preprocessor),
    ("rf", RandomForestRegressor(
        n_estimators=300,
        max_depth=20,
        min_samples_split=5,
        min_samples_leaf=2,
        max_features="sqrt",
        random_state=42,
        n_jobs=-1
    ))
])

model.fit(X_train, y_train)

predictions = model.predict(X_test)

mae = mean_absolute_error(y_test, predictions)
rmse = mean_squared_error(y_test, predictions) ** 0.5
r2 = r2_score(y_test, predictions)

print("\nFinal Model Evaluation")
print(f"MAE:  {mae:.4f} seconds")
print(f"RMSE: {rmse:.4f} seconds")
print(f"R2:   {r2:.4f}")

joblib.dump(model, "models/saudi_final_rf.pkl")

print("\nFinal model saved successfully.")