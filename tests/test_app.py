import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from pitwall import api
from pitwall.features import ROOT, derive, load
from pitwall.train import split

base = dict(driver="VER", team="Red Bull Racing", season=2025, track_temp=36)
lap = dict(**base, lap_number=15, stint_number=1, compound="MEDIUM", tyre_life=15)
plan = dict(**base, stops=[20], compounds=["MEDIUM", "HARD"])


@pytest.fixture(scope="module")
def client():
    with TestClient(api.app) as c:
        yield c


def test_causal():
    d = load()
    t, v = split(d, 2024)
    assert t.season.max() == 2023 and v.season.min() == 2024 and len(v) == 786
    f = derive(d)
    assert (f.previous < 0).sum() == 308
    i = f[f.previous > 0].index[4]
    x = d.copy()
    x.loc[i:, "lap_time_sec"] = 1000
    pd.testing.assert_series_equal(
        f.iloc[i].drop("lap_time_sec"), derive(x).iloc[i].drop("lap_time_sec")
    )
    assert f.mean3[i] == pytest.approx(d.lap_time_sec.iloc[i - 3 : i].mean())
    assert np.isfinite(f.select_dtypes("number")).all().all()


def test_replay(client):
    d = load()
    e = pd.read_csv(ROOT / "reports/predictions.csv")
    e = e[(e.season == 2025) & (e.name == "Rolling")]
    for driver in ["VER", "OCO"]:
        rows = d[(d.driver == driver) & (d.season == 2025)]
        history = []
        last, stint = 0, 0
        for r in rows.itertuples():
            if not history or last + 1 != r.lap_number or stint != r.stint_number:
                history = []
            if len(history) in (0, 1, 6):
                req = {k: getattr(r, k) for k in lap}
                if history:
                    req.update(earlier=history[:-1], previous_lap_time=history[-1])
                res = client.post("/api/predict", json=req)
                assert res.status_code == 200, res.text
                assert res.json()["seconds"] == pytest.approx(
                    e[
                        (e.driver == driver) & (e.lap_number == r.lap_number)
                    ].prediction.item()
                )
            last, stint = r.lap_number, r.stint_number
            history.append(r.lap_time_sec)


@pytest.mark.parametrize(
    "bad",
    [
        {"driver": "XYZ"},
        {"team": "Ferrari"},
        {"lap_number": 51},
        {"compound": "WET"},
        {"earlier": [92]},
        {"tyre_life": 1, "previous_lap_time": 90},
        {"lap_time_sec": 90},
    ],
)
def test_invalid(client, bad):
    assert client.post("/api/predict", json=lap | bad).status_code == 422


def test_sim(client):
    assert (
        client.post("/api/strategy/simulate", json=plan | {"stops": [50]}).status_code
        == 422
    )
    a, b = client.post(
        "/api/strategy/compare", json={"strategies": [plan, plan | {"loss": 20}]}
    ).json()
    assert len(a["pace"]) == 50 and a["total"] - b["total"] == pytest.approx(2)
    assert len(client.post("/api/predict-stint?length=8", json=lap).json()) == 8
    assert len(client.post("/api/curves?lap=20&stint=1", json=base).json()) == 50
    assert client.get("/api/model/metrics").json()["best"] == "Rolling"
    assert client.get("/openapi.json").status_code == 200


def test_missing(monkeypatch, client):
    monkeypatch.setattr(api, "models", None)
    assert client.post("/api/predict", json=lap).status_code == 503


def test_history_resets():
    d = load().iloc[:7].copy()
    d["driver"] = ["A"] * 6 + ["B"]
    d["lap_number"] = [1, 2, 3, 5, 6, 7, 8]
    d["stint_number"] = [1, 1, 1, 1, 2, 2, 2]
    d["lap_time_sec"] = [90, 91, 99, 100, 95, 96, 97]
    x = derive(d)
    assert x.previous.tolist() == [-1, 90, 91, -1, -1, 95, -1]
    assert x.mean5.tolist() == [-1, 90, 90.5, -1, -1, 95, -1]
    assert x.delta.iloc[2] == 1


def test_two_stops(client):
    p = plan | {"stops": [12, 30], "compounds": ["SOFT", "MEDIUM", "HARD"]}
    a = client.post("/api/strategy/simulate", json=p).json()
    assert a["total"] == pytest.approx(sum(a["pace"]) + 44)
    b = client.post(
        "/api/predict-stint?length=18",
        json=lap | {"lap_number": 13, "stint_number": 2, "tyre_life": 1},
    ).json()
    assert a["pace"][12:30] == pytest.approx(b)
    assert (
        client.post("/api/strategy/simulate", json=p | {"stops": [20, 20]}).status_code
        == 422
    )
