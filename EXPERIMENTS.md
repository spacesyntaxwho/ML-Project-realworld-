# Jeddah experiment record

## Selection protocol

For each target season fit on all earlier seasons starting in 2021. Use 2024 (1,907 train, 786 validation) to select the lowest full-row MAE among pre-lap forests. Refit through 2024 (2,693 rows) before historical 2025 replay (798 rows). The 2022 and 2023 windows are sensitivity checks. Older work already inspected 2025. The decision rule and hyperparameters stayed fixed, including after the weather source correction in [the audit](reports/AUDIT.md). Only corrected runs are reported here.

One-hot driver, team and compound with unknowns ignored. Numeric season, lap, tyre age, stint and pre-lap track temperature form Baseline together with those categories. Original substitutes the archived within-lap temperature solely for reproduction. All forests use 300 trees, depth 20, minimum split 5, leaf 2, sqrt features, random state 42, parallel fit and serial prediction. No resampling of difficult laps.

| Candidate | 2022 MAE | 2023 MAE | 2024 MAE | 2025 MAE |
|---|---:|---:|---:|---:|
| Original |1.0943|0.7414|1.0558|0.7122|
| Baseline |1.1453|0.7139|1.0402|0.7132|
| Previous |0.9362|0.5489|0.7786|0.5159|
| **Rolling** |0.7935|0.4228|**0.4588**|**0.3846**|
| Tyres |1.1501|0.7132|1.0676|0.7665|
| Progress |1.0810|0.7390|1.1032|0.6774|
| Weather |1.2159|0.6962|1.2209|0.8386|
| Pace + tyres |0.7816|0.4366|0.4754|0.3912|
| Combined |0.7775|0.4229|0.5054|0.3835|
| Persistence, available only |0.4018|0.3947|0.4096|0.3479|

Values in seconds rounded for display. See [machine-readable scores](reports/results.json) for precise scores, input lists, configuration, single-row latency (mean of five calls, no HTTP), uncompressed pickle bytes, bias (prediction minus observation), median, RMSE, R², absolute error percentiles and fixed-width band coverage. [Subgroup metrics](reports/groups.csv) include availability, temperature rounded to °C, lap phase, age, driver, team, compound and stint by model and year. [Row predictions](reports/predictions.csv) join on season, driver and lap. Persistence stores no estimator and cannot forecast the first clean lap of a run.

## Interpretation

Previous adds the last consecutive lap. Rolling adds previous minus penultimate, trailing three- and five-lap means, five-lap median and population standard deviation, previous minus five-lap mean and previous minus expanding run mean. All statistics stop at the prior lap, use partial windows and reset across gaps, drivers, years or stints. Missing features use -1, a sentinel outside normal lap times but potentially ambiguous for signed differences. Full replay assumes all prior clean times supplied. A single supplied time starts a partial window.

Rolling cut 2025 MAE by about 46% relative to Original. On comparable 2024 rows with history (732), Rolling scored 0.3784 against persistence 0.4096. On 752 such 2025 rows, Rolling scored 0.3297 against 0.3479. The advantage over recent pace alone is modest. Without history errors were 1.5492 (54) and 1.2816 (46) respectively. The 2025 MAE for ages 1–5 was 0.7425 (98), for 11–20 was 0.2769 (302), and above 44 was 1.9207 (9). Very small groups are unstable.

Shuffling one 2025 column at a time over four repeats increased MAE most for mean3 (0.115 s), previous (0.110), mean5 (0.107) and median (0.098). These capture short-run car and driver pace while smoothing isolated disturbances. Correlation makes importances non-additive. Negative changes for delta, spread and trend suggest redundancy. Tyres adds age by compound and a first-three-laps flag. Progress duplicates lap with fractions and remaining laps. Weather adds air, humidity, wind, rain and track temperature change. These groups did not beat Rolling in validation. Duplicating time proxies alters random feature sampling. Sparse soft data, dry conditions and race-level weather shifts limit generalisation. Combined's slightly lower 2025 error cannot justify changing the selected model.

## Uncertainty and external validity

Rolling 2025 RMSE 0.6584 s, median absolute error 0.2214 s, R² 0.7344, signed bias +0.0096 s, p90 0.8520 s and p95 1.3311 s. The upper empirical 90th percentile of absolute 2024 residuals gives a symmetric ±1.0512 s band. Observed 2025 coverage was 92.6%. This uses the same validation season as selection and transfers the width after refitting. It is approximate, with no conditional guarantee. Earlier fold coverage in JSON is retrospective against this fixed threshold. Only 2025 evaluates the band forward. Correlated laps from five races cannot establish statistical independence. Validate on a new event and reserve a separate calibration season.

The open-loop simulator uses Baseline (2025 clean-lap MAE 0.7132 s), holding external conditions fixed. Tyre age and lap are correlated. Holding lap constant probes associations, including combinations without historical support. Pit losses are user assumptions. A ±2 s per-stop sensitivity is arithmetic, not a confidence interval. Neither full race totals nor rankings have been independently validated.

![Evaluation panels](reports/diagnostics.png)

