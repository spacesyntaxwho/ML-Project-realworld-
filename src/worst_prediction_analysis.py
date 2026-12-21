import pandas as pd

df = pd.read_csv(
    "data/processed/saudi/saudi_prediction_errors.csv"
)

worst = df.nlargest(15, "absolute_error")

columns = [
    "driver",
    "lap_number",
    "compound",
    "tyre_life",
    "stint_number",
    "lap_time_sec",
    "predicted_time",
    "error"
]

print(worst[columns].to_string(index=False))