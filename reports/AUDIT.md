# Saudi Arabian GP data audit

## Provenance and checks

The annual FastF1 exports and combined raw file remain under data/raw/saudi. The 4,407 combined rows have unique season, driver and lap keys. The collection script suppresses telemetry and weather exceptions, so a successful export alone cannot establish completeness. Training needs no speed, DRS, braking, sector, throttle, final position or future lap summaries.

The original build_pace_data.py keeps accurate, timed, non-deleted laps with status exactly 1, excluding pit entry and exit. create_model_dataset.py also removes the identified 2021 lap 17 restart. pitwall/features.py independently reconstructs that filter and compares the complete result, including ordering, with the archived model table. The table has 3,491 rows with no missing fields or duplicate lap keys. All lap numbers are in 1–50 and all targets, ages and stints are positive. Counts from 2021 through 2025 are 509, 589, 809, 786 and 798. Within each season and driver, rows ascend by lap. Across drivers this is not wall-clock order. No driver borrows another driver's history.

There are 33 driver codes, 14 team labels and one team per driver per year. Preserve historical entries including Alfa Romeo Racing / Alfa Romeo / Kick Sauber and AlphaTauri / RB / Racing Bulls. The encoder ignores unseen categories. The API checks the actual season roster. Dry compounds comprise 2,193 HARD, 1,207 MEDIUM and 91 SOFT rows. Rain is constant. Track status and accuracy are retrospective eligibility filters. Results describe clean-lap pace conditional on a clean lap occurring. Future incidents and delayed timing corrections remain outside the forecast.

## Timestamp reconstruction

A preliminary extraction accidentally used Bahrain for 2024 because several races shared a cache directory. That run was discarded. The extractor now targets only Saudi race sessions. An independent forward timestamp join matches the archived track and air readings across all five seasons. This confirms why the original lookup is unsuitable before lap start. A regression guard checks those readings on load. All eligible forests use a separate backward join strictly before LapStartTime by season. This changes 2,075 track readings. No interpolated future reading is used. Recorded timestamps assume instantaneous delivery. Track temperatures during 2025 were 36.0–38.6 °C versus 27.3–32.6 °C in earlier races. Forests cannot extrapolate the physical trend beyond this range.

## Exceptions and availability

Eleven laps exceed 100 s, including five lap-two observations, ALO 2021 L25 (107.635), VET 2021 L26 (103.635), BOT and SAR 2024 L10, RIC 2024 L48 and OCO 2025 L50 (101.401). These pass existing eligibility checks. The timing table alone cannot identify a unique cause. All remain scored. There are 308 history resets (90, 60, 58, 54, 46). Only contiguous clean laps in one stint enter history. As in the handover, the pre-2025 consecutive-lap correlation is 0.89153. This is association within selected runs.

Known tyre age means the count including the planned lap. Stint, tyre set and compound must be known before the start. Late deletions can retroactively change clean history. A deployment should replay actual message arrival times. Previous clean status is constant inside runs. Previous classified position cannot establish a reliable traffic gap. Neither was used. Progress approximates track evolution and fuel load, with no direct fuel measurements.

## Repository decisions

The original src scripts remain reproducibility references. Inspection and error-analysis scripts overlap, and training scripts repeat preprocessing. The packaged path centralises this logic and avoids running legacy scripts with top-level writes. The original unversioned estimator was created under scikit-learn 1.8.0 and failed to deserialize under 1.10.0. No conversion or overwrite was attempted. Refitting its exact recipe reproduces all archived 2025 predictions within 1e-8 s. The plotting command verifies this by lap key. The original mixed-encoding Git ignore file was replaced with clean ignore rules. Existing figures, CSVs and the original model remain in place.

