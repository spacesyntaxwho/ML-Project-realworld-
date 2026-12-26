import json
import logging
import os
from contextlib import asynccontextmanager

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .features import ROOT, derive, load
from .strategy import Context, Lap, Run, Strategy, batch, curves, simulate

MODEL = ROOT / "models/pitwall.joblib"


@asynccontextmanager
async def startup(app):
    global d, models, metrics
    d = load()
    models = None
    metrics = {}
    if MODEL.exists():
        metrics = json.loads((ROOT / "reports/results.json").read_text())
        models = joblib.load(MODEL)
    else:
        logging.error("Run python -m pitwall.train")
    yield


app = FastAPI(title="F1 PITWALL", lifespan=startup)
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:5173").split(","),
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


def ready():
    if not models:
        raise HTTPException(503, "Model unavailable. Run python -m pitwall.train.")


def validate(c):
    ready()
    if not ((d.driver == c.driver) & (d.season == c.season) & (d.team == c.team)).any():
        raise HTTPException(422, "Unsupported driver, team or season combination")


@app.get("/api/health")
def health() -> dict[str, bool]:
    return {"ready": bool(models)}


@app.get("/api/drivers")
def drivers() -> list[str]:
    return sorted(d.driver.unique())


@app.get("/api/teams")
def teams() -> list[str]:
    return sorted(d.team.unique())


@app.get("/api/seasons")
def seasons() -> list[int]:
    return sorted(d.season.unique())


@app.get("/api/race-data")
def data(season: int | None = Query(None, ge=2021, le=2025)) -> list[dict]:
    return (
        (d if not season else d[d.season == season])
        .drop(columns="legacy")
        .to_dict("records")
    )


@app.get("/api/circuit")
def circuit() -> list[list[int]]:
    return pd.read_csv(ROOT / "data/circuit.csv").values.tolist()


@app.get("/api/model/metrics")
def results() -> dict:
    ready()
    return metrics


@app.get("/api/model/feature-importance")
def importance() -> dict:
    ready()
    return {k: metrics[k] for k in ["importance", "permutation"]}


@app.get("/api/model/errors")
def errors() -> list[dict]:
    ready()
    x = pd.read_csv(ROOT / "reports/predictions.csv")
    return x[(x.name == metrics["best"]) & (x.season == 2025)].to_dict("records")


class Forecast(BaseModel):
    seconds: float
    interval: tuple[float, float]
    warnings: list[str]


@app.post("/api/predict")
def predict(c: Lap) -> Forecast:
    validate(c)
    times = c.earlier + ([c.previous_lap_time] if c.previous_lap_time else [])
    frame = pd.DataFrame([dict(**c.model_dump(), lap_time_sec=v) for v in times + [0]])
    frame["lap_number"] = range(c.lap_number - len(times), c.lap_number + 1)
    row = derive(frame).iloc[[-1]]
    p = models[0].predict(row[list(models[0].feature_names_in_)])[0]
    w = metrics["width"][metrics["best"]]
    warnings = []
    if not times:
        warnings.append("No recent pace. Using missing-history estimates.")
    if c.compound == "SOFT" or c.tyre_life > 40 or c.tyre_life <= 3:
        warnings.append("Sparse or difficult tyre age / compound.")
    train = d[d.season < 2025]
    if not train.track_temp.min() <= c.track_temp <= train.track_temp.max():
        warnings.append("Temperature outside training range.")
    if c.driver not in set(train.driver) or c.team not in set(train.team):
        warnings.append("Unseen driver or team in training.")
    return Forecast(seconds=p, interval=(p - w, p + w), warnings=warnings)


@app.post("/api/predict-stint")
def stint(c: Lap, length: int = Query(ge=1, le=50)) -> list[float]:
    validate(c)
    if c.lap_number + length > 51:
        raise HTTPException(422, "Stint exceeds race distance")
    return batch(
        models[1],
        [
            {
                **c.model_dump(),
                "lap_number": c.lap_number + i,
                "tyre_life": c.tyre_life + i,
            }
            for i in range(length)
        ],
    ).tolist()


@app.post("/api/curves")
def tyre(
    c: Context, lap: int = Query(ge=1, le=50), stint: int = Query(ge=1, le=5)
) -> list[list[float]]:
    validate(c)
    return curves(models[1], c, lap, stint)


@app.post("/api/strategy/simulate")
def run(c: Strategy) -> Run:
    validate(c)
    return simulate(models[1], c)


class Pair(BaseModel):
    strategies: list[Strategy] = Field(min_length=2, max_length=4)


@app.post("/api/strategy/compare")
def compare(pair: Pair) -> list[Run]:
    return [run(s) for s in pair.strategies]


dist = ROOT / "frontend/dist"
if dist.exists():
    app.mount("/", StaticFiles(directory=dist, html=True))
