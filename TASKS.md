# F1 PITWALL status

## Completed
- [x] Preserve original CSVs, estimator and scripts. Reproduce original archived predictions.
- [x] Rebuild cleaning checks and enforce Saudi session and strictly prior weather alignment.
- [x] Evaluate previous lap, rolling, tyre, progress, weather, combined and persistence candidates across four chronological windows.
- [x] Save selected Rolling forest and independent simulation forest. Publish errors, intervals, subgroups, importances and plots.
- [x] Build FastAPI, OpenAPI, six responsive views, stint and compound analysis and strategy comparison.
- [x] Verify 13 Python tests, TypeScript production build and three browser tests including 1440px and 390px layouts.
- [x] Capture screenshots, document setup and add Docker configuration. Local dashboard returned HTTP 200 on port 8070.

## Current
Local handoff complete. No changes pushed or deployed externally.

## Remaining and blockers
- Docker CLI unavailable locally. Container build and smoke test pending.
- Independent evaluation requires a future unseen race. Full race simulation calibration needs observed pit-loss and race-condition data.
- Optional follow-up: split the large chart bundle and migrate the deprecated Starlette test client transport.

