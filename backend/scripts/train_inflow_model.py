#!/usr/bin/env python3
"""Train and chronologically evaluate a one-hour-ahead reservoir inflow candidate.

Input must be real, quality-reviewed hourly data. This script refuses missing or
irregular rows rather than silently filling operational hydrology observations.
It does not publish or activate the resulting model.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

REQUIRED = [
    "timestamp",
    "inflow_m3s",
    "precipitation_mm",
    "temperature_c",
    "et0_mm",
    "runoff_mm",
    "relative_humidity_pct",
]


def build_dataset(csv_path: Path):
    import numpy as np
    import pandas as pd

    frame = pd.read_csv(csv_path)
    missing_columns = sorted(set(REQUIRED) - set(frame.columns))
    if missing_columns:
        raise ValueError(f"missing required columns: {', '.join(missing_columns)}")
    frame = frame[REQUIRED].copy()
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True, errors="coerce")
    if frame["timestamp"].isna().any():
        raise ValueError("timestamp contains invalid values")
    frame = frame.sort_values("timestamp").reset_index(drop=True)
    if frame["timestamp"].duplicated().any():
        raise ValueError("duplicate timestamps are not allowed")
    numeric = REQUIRED[1:]
    for column in numeric:
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    if frame[numeric].isna().any().any():
        raise ValueError("missing or non-numeric measurements; resolve data quality before training")
    if not np.isfinite(frame[numeric].to_numpy(dtype=float)).all():
        raise ValueError("infinite measurements are not allowed")
    if (frame["precipitation_mm"] < 0).any() or (frame["et0_mm"] < 0).any() or (frame["runoff_mm"] < 0).any():
        raise ValueError("precipitation, ET0 and runoff must be non-negative")
    if ((frame["relative_humidity_pct"] < 0) | (frame["relative_humidity_pct"] > 100)).any():
        raise ValueError("relative humidity must be between 0 and 100 percent")
    intervals = frame["timestamp"].diff().dropna()
    if not intervals.eq(pd.Timedelta(hours=1)).all():
        raise ValueError("input must be a complete hourly series with no gaps")
    if len(frame) < 24 * 30:
        raise ValueError("at least 30 days of complete hourly data are required for this prototype")
    frame["precip_6h_mm"] = frame["precipitation_mm"].rolling(6, min_periods=6).sum()
    frame["precip_24h_mm"] = frame["precipitation_mm"].rolling(24, min_periods=24).sum()
    frame["inflow_t_m3s"] = frame["inflow_m3s"]
    frame["inflow_t_minus_2h_m3s"] = frame["inflow_m3s"].shift(2)
    frame["inflow_t_minus_5h_m3s"] = frame["inflow_m3s"].shift(5)
    frame["inflow_t_minus_23h_m3s"] = frame["inflow_m3s"].shift(23)
    hour = frame["timestamp"].dt.hour
    day = frame["timestamp"].dt.dayofyear
    frame["hour_sin"] = np.sin(2 * np.pi * hour / 24)
    frame["hour_cos"] = np.cos(2 * np.pi * hour / 24)
    frame["day_sin"] = np.sin(2 * np.pi * day / 365.25)
    frame["day_cos"] = np.cos(2 * np.pi * day / 365.25)
    frame["target_next_hour_m3s"] = frame["inflow_m3s"].shift(-1)
    feature_columns = [
        "precipitation_mm", "temperature_c", "et0_mm", "runoff_mm",
        "relative_humidity_pct", "precip_6h_mm", "precip_24h_mm",
        "inflow_t_m3s", "inflow_t_minus_2h_m3s", "inflow_t_minus_5h_m3s",
        "inflow_t_minus_23h_m3s", "hour_sin", "hour_cos", "day_sin", "day_cos",
    ]
    dataset = frame.dropna(subset=feature_columns + ["target_next_hour_m3s"]).reset_index(drop=True)
    if len(dataset) < 24 * 20:
        raise ValueError("not enough usable rows remain after lag feature construction")
    return dataset, feature_columns


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path, help="quality-reviewed hourly CSV")
    parser.add_argument("--output-dir", type=Path, default=Path("artifacts/inflow-candidate"))
    args = parser.parse_args()
    if not args.input.is_file():
        raise SystemExit(f"input file not found: {args.input}")

    import joblib
    import numpy as np
    from sklearn.ensemble import HistGradientBoostingRegressor
    from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

    dataset, features = build_dataset(args.input)
    split = int(len(dataset) * 0.8)
    train, test = dataset.iloc[:split], dataset.iloc[split:]
    if len(test) < 48:
        raise ValueError("holdout test segment must contain at least 48 hourly samples")
    model = HistGradientBoostingRegressor(
        learning_rate=0.06,
        max_iter=200,
        max_leaf_nodes=15,
        l2_regularization=1.0,
        random_state=42,
    )
    model.fit(train[features], train["target_next_hour_m3s"])
    prediction = model.predict(test[features])
    persistence = test["inflow_t_m3s"].to_numpy(dtype=float)
    actual = test["target_next_hour_m3s"].to_numpy(dtype=float)

    def metrics(values):
        return {
            "mae_m3s": round(float(mean_absolute_error(actual, values)), 6),
            "rmse_m3s": round(float(math.sqrt(mean_squared_error(actual, values))), 6),
            "r2": round(float(r2_score(actual, values)), 6),
        }

    model_metrics = metrics(prediction)
    baseline_metrics = metrics(persistence)
    beats_baseline = (
        model_metrics["mae_m3s"] < baseline_metrics["mae_m3s"]
        and model_metrics["rmse_m3s"] < baseline_metrics["rmse_m3s"]
    )
    report = {
        "model": "HistGradientBoostingRegressor",
        "target": "reservoir_inflow_next_hour_m3s",
        "forecast_horizon": "1 hour",
        "input_file": args.input.name,
        "input_rows": int(len(dataset)),
        "train_rows": int(len(train)),
        "test_rows": int(len(test)),
        "train_start": train["timestamp"].iloc[0].isoformat(),
        "train_end": train["timestamp"].iloc[-1].isoformat(),
        "test_start": test["timestamp"].iloc[0].isoformat(),
        "test_end": test["timestamp"].iloc[-1].isoformat(),
        "features": features,
        "model_metrics": model_metrics,
        "persistence_baseline_metrics": baseline_metrics,
        "beats_persistence_on_both_mae_and_rmse": beats_baseline,
        "candidate_status": "candidate_for_expert_review" if beats_baseline else "does_not_beat_persistence_baseline",
        "limitations": [
            "prototype only; chronological holdout is not external validation",
            "one-hour-ahead estimate; no multi-day reservoir routing or mass-balance model",
            "weather inputs must be aligned to the prediction issue time and watershed",
            "no automatic deployment or operational control is performed",
        ],
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": model, "features": features, "target": "reservoir_inflow_next_hour_m3s"}, args.output_dir / "model.joblib")
    (args.output_dir / "evaluation.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
