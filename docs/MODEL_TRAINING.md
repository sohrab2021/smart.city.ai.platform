# Reservoir inflow model training — controlled prototype

## Status

The repository includes an offline training/evaluation pipeline, but **no model has been trained or validated against operational data yet**. No real watershed/station dataset has been supplied to this repository. Do not describe the artifact as an operational forecast.

## Required input

Prepare a UTF-8 CSV with one complete hourly row per timestamp, all timestamps in ISO-8601 UTC. The watershed and gauge must represent the same contributing catchment and time base.

Required columns:

```csv
timestamp,inflow_m3s,precipitation_mm,temperature_c,et0_mm,runoff_mm,relative_humidity_pct
2025-01-01T00:00:00Z,12.5,0.0,4.2,0.1,0.0,62
```

- `inflow_m3s`: measured inflow at the target reservoir/gauge, not an operator setpoint or an estimated value.
- Weather columns: time-aligned weather/reanalysis or forecast features for the relevant upstream catchment. Keep provider, product, grid cell, elevation and units documented outside the CSV.
- Do not silently fill missing observations, interpolate flood peaks or mix simulated and measured values. The pipeline rejects missing values, duplicate timestamps, irregular hourly intervals and basic invalid ranges.
- The prototype requires at least 30 complete days; this is only a technical minimum. Hydrological seasonality and extreme-event evaluation normally require multiple years and enough independent flood events.

## Iran-specific acquisition

See [Iran hydrology data acquisition guide](IRAN_HYDROLOGY_DATA_SOURCES.md) for IWRMC/IRIMO access routes, DAHITI satellite products, NASA GPM IMERG, metadata requirements and caveats. The guide documents sources; it does not claim that restricted station files have already been downloaded.

## Run locally

Install the optional ML dependencies (not required by the API or Docker MVP):

```bash
python -m pip install -r backend/requirements-ml.txt
python backend/scripts/train_inflow_model.py --input /path/to/quality-reviewed-hourly-data.csv --output-dir backend/artifacts/inflow-candidate
```

The script creates:
- `model.joblib`: candidate estimator and feature list.
- `evaluation.json`: chronological 80/20 holdout metrics, plus a persistence baseline.

It predicts the next hour only. Features include current and lagged inflow, hourly precipitation, 6/24-hour accumulated precipitation, temperature, ET₀, runoff, humidity and calendar cycles. It compares MAE and RMSE with a simple persistence forecast. A candidate is flagged for expert review only if it beats persistence on both metrics.

## Validation before any operational use

1. Obtain data-owner authorization and a documented station/catchment mapping.
2. Verify timestamps, time zones, gauge datum, units, sensor calibration, missingness and quality flags.
3. Keep the final test period strictly later than training data; do not randomly shuffle time series.
4. Evaluate seasonal and event-based performance, peak-flow bias, lead-time skill, uncertainty calibration and performance across stations.
5. Compare against persistence and hydrological baselines; investigate any model that fails to improve them.
6. Have hydrologists and dam operators review the results. Version the dataset, code, model, metrics and approval record.
7. Do not connect this prototype to SCADA, gates, pumps or valves. It is advisory research only.

## Data sources and provenance

Open-Meteo's forecast endpoint provides numerical weather model forecasts. Its historical archive provides ERA5/ERA5-Land reanalysis estimates, not local rain-gauge observations. The current platform fetches these datasets read-only by asset coordinates. Historical reservoir inflow must come from an authorized hydrometric source or reviewed operator export. Iranian agency-specific station APIs are not assumed to be public or connected.
