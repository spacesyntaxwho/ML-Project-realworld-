import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import RandomizedSearchCV, PredefinedSplit

df = pd.read_csv(
    "data/processed/saudi/saudi_model_dataset.csv"
)

df = df[df["season"] <= 2024].reset_index(drop=True)

categorical = ["driver", "team", "compound"]

numerical = [
    "season",
    "lap_number",
    "tyre_life",
    "stint_number",
    "track_temp"
]

features = categorical + numerical

X = df[features]
y = df["lap_time_sec"]

preprocessor = ColumnTransformer([
    ("cat", OneHotEncoder(handle_unknown="ignore"), categorical),
    ("num", "passthrough", numerical)
])

model = Pipeline([
    ("preprocessor", preprocessor),
    ("rf", RandomForestRegressor(random_state=42, n_jobs=-1))
])

param_grid = {
    "rf__n_estimators": [100, 200, 300, 500],
    "rf__max_depth": [5, 10, 15, 20, None],
    "rf__min_samples_split": [2, 5, 10],
    "rf__min_samples_leaf": [1, 2, 4],
    "rf__max_features": ["sqrt", 0.5, 1.0]
}

# -1 = training, 0 = validation
split = PredefinedSplit(
    test_fold=[0 if year == 2024 else -1 for year in df["season"]]
)

search = RandomizedSearchCV(
    estimator=model,
    param_distributions=param_grid,
    n_iter=20,
    scoring="neg_mean_absolute_error",
    cv=split,
    random_state=42,
    n_jobs=1,
    refit=False,
    verbose=2
)

search.fit(X, y)

print("\nBest Parameters:")
print(search.best_params_)

print(f"\nBest Validation MAE: {-search.best_score_:.4f} seconds")