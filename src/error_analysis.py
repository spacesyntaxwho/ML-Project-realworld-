import pandas as pd
import joblib

model = joblib.load("models/saudi_final_rf.pkl")

df = pd.read_csv(
    "data/processed/saudi/saudi_model_dataset.csv"
)

test = df[df["season"] == 2025].copy()

features = [
    "season",
    "driver",
    "team",
    "lap_number",
    "compound",
    "tyre_life",
    "stint_number",
    "track_temp"
]

test["predicted_time"] = model.predict(test[features])

test["error"] = (
    test["lap_time_sec"] - test["predicted_time"]
)

test["absolute_error"] = test["error"].abs()

print("\nOverall MAE:")
print(test["absolute_error"].mean())

print("\nError by Driver:")
print(
    test.groupby("driver")["absolute_error"]
    .mean()
    .sort_values(ascending=False)
)

print("\nError by Team:")
print(
    test.groupby("team")["absolute_error"]
    .mean()
    .sort_values(ascending=False)
)

print("\nError by Compound:")
print(
    test.groupby("compound")["absolute_error"]
    .mean()
    .sort_values(ascending=False)
)

print("\nTop 10 Worst Predictions:")

print(
    test.nlargest(10, "absolute_error")[
        [
            "driver",
            "lap_number",
            "compound",
            "tyre_life",
            "lap_time_sec",
            "predicted_time",
            "absolute_error"
        ]
    ]
)

test.to_csv(
    "data/processed/saudi/saudi_prediction_errors.csv",
    index=False
)

print("\nPrediction errors saved successfully.")