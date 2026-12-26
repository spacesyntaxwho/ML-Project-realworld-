# F1 PITWALL

A local Jeddah race dashboard for predicting the next clean lap and comparing hypothetical pit plans. The historical archive covers 33 drivers and 3,491 clean FastF1 laps from the Saudi Arabian Grand Prix, 2021–2025. All six views use the local API.

![Desktop dashboard](reports/overview-1440.png)

[Mobile screenshot](reports/overview-390.png) · [Audit](reports/AUDIT.md) · [Experiment report](EXPERIMENTS.md) · [Task status](TASKS.md)

## Start on Windows

From the repository root with Python 3.12 and Node 22.12+ or a newer supported major. Skip environment creation when .venv exists. Training uses CPU and writes models/pitwall.joblib, which is ignored by Git. The supplied local workspace already has this file and the web build.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m pitwall.train
.\.venv\Scripts\python -m pitwall.plots
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run build
.\.venv\Scripts\python -m uvicorn pitwall.api:app --host 127.0.0.1 --port 8000
~~~

Open http://127.0.0.1:8000/ and http://127.0.0.1:8000/docs. Restart after model or asset changes. For frontend development run the API as above and use a second terminal with `npm.cmd --prefix frontend run dev`. Vite proxies /api to port 8000. Set CORS_ORIGINS in the process environment for other origins. See .env.example.

## Verification

~~~powershell
.\.venv\Scripts\python -m pytest tests -q
$env:Path = "$PWD\.venv\Scripts;$env:Path"
npm.cmd --prefix frontend test
~~~

Browser tests require a current production build, trained models and Edge. They launch a temporary API on 8061. Set PW_CHANNEL to chrome for installed Chrome. The test suite writes desktop and mobile screenshots to reports. The plotting command checks original prediction parity and renders all diagnostics.

## Architecture

~~~mermaid
flowchart LR
  UI[React + TypeScript + Recharts] --> API[FastAPI]
  API --> Forecast[Rolling RF]
  API --> Scenario[Open-loop RF]
  API --> Archive[Historical CSVs and evaluation reports]
  Scenario --> Tyres[Compound age curves]
  Scenario --> Plans[Stint and strategy totals]
~~~

~~~mermaid
flowchart TD
  Raw[FastF1 Saudi laps] --> Audit[Rebuild and check clean rows]
  Weather[Timestamped weather] --> Prior[Strict backward join]
  Audit --> Prior
  Prior --> History[Shift and reset at gaps]
  History --> Folds[Expanding season splits]
  Folds --> Select[2024 MAE selection]
  Select --> Refit[Refit through 2024]
  Refit --> Replay[2025 historical evaluation]
  Refit --> Models[Local joblib bundle]
~~~

- data contains the original CSVs plus timestamped weather and the 2025 VER lap 30 position trace. The map slider moves through measured samples in a schematic projection. Optional `python -m pitwall.extract` refreshes those two files from trusted local FastF1 race caches. No cache is needed for normal training.
- src retains the original exploratory and collection scripts. Some overwrite outputs when run. Use pitwall modules for the new pipeline.
- pitwall/features.py handles cleaning checks, weather and lagged features. train.py and plots.py produce reports. strategy.py defines validated scenarios and simulation. api.py loads the bundle once and serves frontend/dist when built.
- models holds the original estimator and local retrained bundle. Only load trusted files. The old estimator requires a different scikit-learn version and is unnecessary for startup.
- frontend contains Vite, React, Tailwind, Recharts and Playwright. tests contains ML and API tests. reports contains metrics, residuals, subgroup scores, plots and screenshots.

## Using the dashboard

Overview provides the archive, interactive trace and driver comparison. Lap predictor accepts planned lap, tyre life including this lap, stint, team, pre-lap temperature and optional previous pace in seconds. Earlier times must be consecutive within the same clean stint, oldest first. Reset after gaps. Team selection chooses a matching driver. The season average is descriptive and never enters inference.

Tyre intelligence sweeps compound and age holding driver, lap, stint and temperature fixed. Race analytics compares observed drivers or team means by lap and displays stint summaries. Model lab shows historical errors and feature sensitivity. The simulator compares one or two stops after specified laps with a configurable loss. Each lap is forecast directly from scheduled race features without future pace. The timeline assumes fresh sets, fixed weather and green running. Total seconds equal the sum of 50 pace estimates plus loss per stop. It omits starting delay, traffic, incidents, cautions, tyre inventory and enforcement of sporting rules.

## API

GET /api/health returns readiness. GET /api/drivers, /api/teams, /api/seasons, /api/race-data?season=2025 and /api/circuit expose archive data. GET /api/model/metrics, /api/model/errors and /api/model/feature-importance expose evaluation artifacts.

POST /api/predict returns seconds, an approximate interval and warnings. Example body follows.

~~~json
{"driver":"VER","team":"Red Bull Racing","season":2025,"track_temp":36,"lap_number":15,"compound":"MEDIUM","tyre_life":15,"stint_number":1,"previous_lap_time":94.2,"earlier":[94.5,94.1]}
~~~

POST /api/predict-stint?length=8 uses the same inputs but ignores pace history for open-loop estimation. POST /api/curves?lap=25&stint=2 accepts driver, team, season and track_temp and returns 50 rows in SOFT, MEDIUM, HARD order. POST /api/strategy/simulate accepts those four fields plus stops, compounds and loss. POST /api/strategy/compare wraps two to four such objects in a strategies array. Invalid inputs produce 422 and unavailable models produce 503. Interactive schemas are at /docs.

## Validation and limits

The 300-tree Random Forest with prior pace and shifted rolling statistics scored 0.4588 s MAE on 2024 and 0.3846 s on previously inspected 2025 data, compared with 1.0558 and 0.7122 for the historical recipe. The new model uses only strictly pre-lap weather. Its advantage over persistence is smaller on matched rows. Forecasts are for dry clean laps and weaken without history, on old tyres and outside training conditions. These results do not establish performance at other tracks or validate simulated race outcomes.

## Deployment and roadmap

Build with `docker build -t pitwall .` and run with `docker run --rm -p 127.0.0.1:8000:8000 pitwall`. The multi-stage build retrains locally inside the image. Docker was unavailable for verification. For external hosting protect the API behind TLS, access controls and rate limits, monitor readiness and resource usage and deploy model and metrics together. Review source data redistribution rights before publishing. No remote deployment is configured.

Next priorities are independent race validation, arrival-time replay of timing corrections, separate uncertainty calibration by history availability, and backtesting the pit model against measured pit losses and safety-car scenarios.
