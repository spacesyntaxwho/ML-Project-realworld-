"""Open-loop, fixed weather simulations with no observed future pace."""

from typing import Literal

import pandas as pd
from pydantic import BaseModel, ConfigDict, Field, model_validator

Compound = Literal["HARD", "MEDIUM", "SOFT"]


class Context(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    driver: str
    team: str
    season: int = Field(ge=2021, le=2025)
    track_temp: float = Field(ge=0, le=70)


class Lap(Context):
    lap_number: int = Field(ge=1, le=50)
    compound: Compound
    tyre_life: int = Field(ge=1, le=80)
    stint_number: int = Field(ge=1, le=5)
    previous_lap_time: float | None = Field(None, ge=70, le=180)
    earlier: list[float] = Field(default_factory=list, max_length=48)

    @model_validator(mode="after")
    def check(self):
        n = len(self.earlier) + int(self.previous_lap_time is not None)
        if (
            (self.earlier and self.previous_lap_time is None)
            or n >= min(self.lap_number, self.tyre_life)
            or any(not 70 <= x <= 180 for x in self.earlier)
            or self.stint_number > self.lap_number
        ):
            raise ValueError(
                "Use only consecutive prior laps from this stint, oldest first"
            )
        return self


class Strategy(Context):
    stops: list[int] = Field(min_length=1, max_length=2)
    compounds: list[Compound]
    loss: float = Field(default=22, ge=0, le=120)

    @model_validator(mode="after")
    def check(self):
        if (
            sorted(set(self.stops)) != self.stops
            or min(self.stops) < 1
            or max(self.stops) >= 50
            or len(self.compounds) != len(self.stops) + 1
        ):
            raise ValueError(
                "Choose increasing stops from 1 to 49 and one compound per stint"
            )
        return self


class Run(BaseModel):
    pace: list[float]
    total: float
    warnings: list[str]


def batch(model, rows):
    frame = pd.DataFrame(rows)
    return model.predict(frame[list(model.feature_names_in_)])


def simulate(model, s):
    rows = []
    for i, (start, end, c) in enumerate(
        zip([0] + s.stops, s.stops + [50], s.compounds), 1
    ):
        for lap in range(start + 1, end + 1):
            rows.append(
                dict(
                    **s.model_dump(),
                    lap_number=lap,
                    tyre_life=lap - start,
                    compound=c,
                    stint_number=i,
                )
            )
    pace = batch(model, rows)
    warnings = [
        "Dry green-flag pace only. No grid start, traffic, safety cars or special pit laps. Fixed temperature and fresh sets. No calibrated race interval."
    ]
    if len(set(s.compounds)) == 1:
        warnings.append("Single compound scenario. Race legality is not enforced.")
    if "SOFT" in s.compounds:
        warnings.append("Limited soft tyre observations.")
    return Run(
        pace=pace.tolist(), total=pace.sum() + s.loss * len(s.stops), warnings=warnings
    )


def curves(model, c, lap, stint):
    rows = [
        dict(
            **c.model_dump(),
            lap_number=lap,
            tyre_life=a,
            stint_number=stint,
            compound=t,
        )
        for a in range(1, 51)
        for t in ["SOFT", "MEDIUM", "HARD"]
    ]
    return batch(model, rows).reshape(50, 3).tolist()
