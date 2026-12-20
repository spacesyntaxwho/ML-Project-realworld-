# F1-Pitwall-
Pune Environmental heat vulnerability Assessment and early warning system 
# 🏎️ F1 PITWALL — AI-Powered Formula 1 Race Strategy

**Predicting race pace. Understanding tyre degradation. Making smarter pit-stop decisions.**

F1 PITWALL is a machine learning project that explores how historical Formula 1 race data can be used to understand race pace and support strategic decision-making.

The project uses historical Formula 1 data to train regression models that predict lap times based on factors such as tyre compound, tyre life, driver, team, and lap number.

The long-term goal is to build an intelligent race strategy system that can evaluate alternative pit-stop strategies and help identify competitive race scenarios.

---

## 🎯 Project Objectives

- Predict expected lap times using historical race data.
- Understand how tyre age and compound influence race pace.
- Analyse differences in driver and team performance.
- Explore the relationship between race conditions and lap-time variation.
- Build a foundation for evaluating alternative pit-stop strategies.
- Eventually simulate strategic decisions under changing race conditions.

## 🏁 Current Scope

The first version focuses exclusively on the **Saudi Arabian Grand Prix at the Jeddah Corniche Circuit**.

| Parameter | Details |
|---|---|
| Circuit | Jeddah Corniche Circuit |
| Seasons | 2021–2025 |
| Training data | 2021–2024 |
| Testing data | 2025 |
| Problem type | Regression |
| Primary model | Random Forest Regressor |
| Data source | FastF1 |

Using earlier seasons for training and a completely separate season for testing helps evaluate how well the model generalizes to an unseen race season.

## 📊 Dataset & Features

Historical Formula 1 data is collected using the [FastF1 Python package](https://docs.fastf1.dev/).

### Input Features

The current model uses the following features:

| Feature | Description |
|---|---|
| `season` | Championship season |
| `driver` | Driver identifier |
| `team` | Constructor/team |
| `lap_number` | Current lap number |
| `compound` | Tyre compound |
| `tyre_life` | Number of laps completed on the current tyre |
| `stint_number` | Current tyre stint |

Categorical features are converted using One-Hot Encoding before model training.

### Target Variable

`lap_time_seconds` — the actual lap duration in seconds.

## 🤖 Machine Learning Approach

### 1. Linear Regression — Baseline

A Linear Regression model is used as a baseline to establish initial prediction performance.

### 2. Random Forest Regressor — Primary Model

Random Forest is used to capture nonlinear relationships between race conditions, tyre usage, and lap times.

Current configuration:

| Hyperparameter | Value |
|---|---|
| n_estimators | 200 |
| max_depth | 15 |
| random_state | 42 |
| n_jobs | -1 |

### Model Evaluation

The models are evaluated using:

- **MAE:** Mean Absolute Error
- **RMSE:** Root Mean Squared Error
- **R² Score:** Coefficient of Determination

### Initial Results

Evaluation on the held-out 2025 season:

| Metric | Linear Regression | Random Forest |
|---|---:|---:|
| MAE | 1.094 s | **0.750 s** |
| RMSE | 1.446 s | **1.043 s** |
| R² | -0.282 | **0.333** |

Dataset split:

- Training samples: 2,693
- Testing samples: 798

The Random Forest model improves upon the linear baseline across all three evaluation metrics.

These results represent an initial model, not a fully developed race strategy prediction system.

## 🏗️ Project Structure

```text
F1-PITWALL/
│
├── data/
│   ├── raw/
│   └── processed/
│       └── saudi/
│           └── saudi_model_dataset.csv
│
├── cache/
│
├── notebooks/
│
├── models/
│
├── src/
│   ├── train_random_forest.py
│   └── tune_random_forest.py
│
├── dashboard/
│
├── requirements.txt
├── .gitignore
└── README.md
```

*The structure represents the project's organization; some directories are reserved for upcoming development.*

## ⚙️ Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/F1-PITWALL.git
cd F1-PITWALL
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Windows:**
```bash
.venv\Scripts\activate
```

**Linux/macOS:**
```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Train the Random Forest model

```bash
python src/train_random_forest.py
```

### 5. Tune hyperparameters

```bash
python src/tune_random_forest.py
```

## 🚧 Development Roadmap

The project is being developed incrementally.

- [x] Historical F1 data collection using FastF1
- [x] Saudi GP dataset preparation (2021–2025)
- [x] Feature engineering and preprocessing
- [x] Linear Regression baseline
- [x] Random Forest regression model
- [x] Season-based training and testing
- [x] Initial model evaluation
- [x] Random Forest hyperparameter tuning
- [ ] Add weather-related features
- [ ] Investigate tyre degradation patterns
- [ ] Improve lap-time prediction accuracy
- [ ] Estimate optimal pit-stop windows
- [ ] Incorporate Safety Car scenarios
- [ ] Develop race strategy simulation
- [ ] Build an interactive strategy dashboard
- [ ] Expand analysis to additional circuits

## 🔬 Future Direction

The ultimate goal is to move beyond predicting individual lap times.

F1 PITWALL aims to develop a strategy simulation system capable of comparing different race scenarios, including:

- One-stop vs. two-stop strategies.
- Different tyre compound combinations.
- Alternative pit-stop laps.
- Changing weather and track conditions.
- Safety Car and Virtual Safety Car scenarios.

The system could eventually estimate the potential race-time outcome of alternative strategies and help identify promising decisions.

## ⚠️ Current Limitations

- The initial implementation focuses on a single circuit.
- Weather features are not yet included in Version 1.
- Tyre temperature data is not currently available in the model.
- The model predicts lap times; it does not yet optimize pit-stop strategies.
- Predictions are based on historical observations and should not be interpreted as guaranteed race outcomes.

## 🛠️ Technology Stack

- **Language:** Python
- **Data Collection:** FastF1
- **Data Processing:** Pandas, NumPy
- **Machine Learning:** Scikit-learn
- **Model:** Random Forest Regressor, Linear Regression
- **Visualization:** Matplotlib, Seaborn (planned/analysis)
- **Development:** Jupyter Notebook, VS Code

## 🤝 Contributions

Suggestions, discussions, and contributions are welcome.

If you find an issue or have an idea for improving the model, feel free to open an issue or submit a pull request.

## 📜 Disclaimer

F1 PITWALL is an independent educational and research project. It is not affiliated with, endorsed by, or officially associated with Formula 1, the FIA, or any Formula 1 team.

---

**Built to explore the intersection of Formula 1, data science, and machine learning. 🏎️**
