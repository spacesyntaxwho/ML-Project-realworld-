"""Render the saved experiment without refitting."""

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from .features import KEY, ROOT, load

out = ROOT / "reports"
m = json.loads((out / "results.json").read_text())
rows = pd.DataFrame(m["results"])
p = pd.read_csv(out / "predictions.csv")
best = m["best"]
d = p[(p.season == 2025) & (p.name == best)].merge(
    load().drop(columns="lap_time_sec"), on=KEY, validate="one_to_one"
)
a = pd.read_csv(ROOT / "data/processed/saudi/saudi_prediction_errors.csv")
original = p[(p.season == 2025) & (p.name == "Original")].merge(
    a, on=KEY, validate="one_to_one"
)
assert (
    len(original) == 798
    and (original.prediction - original.predicted_time).abs().max() < 1e-8
)
d["absolute"] = d.error.abs()
fig, axes = plt.subplots(4, 3, figsize=(18, 18), layout="constrained")
ax = axes.ravel()
d.plot.scatter(x="lap_time_sec", y="prediction", ax=ax[0], alpha=0.35)
ax[0].plot([90, 102], [90, 102], "r--")
d.plot.scatter(x="prediction", y="error", ax=ax[1], alpha=0.35)
d.error.hist(bins=45, ax=ax[2])
for i, k in enumerate(["tyre_life", "driver", "compound"], 3):
    d.groupby(k).absolute.mean().plot.bar(ax=ax[i])
ax[3].tick_params(labelsize=7)
rows[rows.year == 2024].set_index("name").mae.plot.barh(ax=ax[6])
rows[rows.name.isin(["Baseline", "Previous", best])].pivot(
    index="year", columns="name", values="mae"
).plot(ax=ax[7], marker="o", xticks=[2022, 2023, 2024, 2025])
pd.Series(m["importance"]).nlargest(10).sort_values().plot.barh(ax=ax[8])
pd.Series(m["permutation"]).nlargest(10).sort_values().plot.barh(ax=ax[9])
d.assign(covered=d.absolute <= m["width"][best]).groupby(
    "stint_number"
).covered.mean().plot.bar(ax=ax[10], ylim=(0, 1))
d.plot.scatter(x="lap_number", y="error", ax=ax[11], alpha=0.4)
for a, title in zip(
    ax,
    [
        "Actual vs predicted / s",
        "Residual vs predicted / s",
        "Residual count / s",
        "MAE by tyre age / s",
        "MAE by driver / s",
        "MAE by compound / s",
        "Validation MAE / s (persistence subset)",
        "Expanding windows / MAE / s",
        "Forest impurity importance",
        "Permutation MAE increase / s",
        "90% band coverage by stint",
        "Residual by lap / s",
    ],
):
    a.set_title(title)
fig.suptitle("Jeddah | 2025 historical replay unless specified | " + best, fontsize=18)
fig.savefig(out / "diagnostics.png", dpi=110)
