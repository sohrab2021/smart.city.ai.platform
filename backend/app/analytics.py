"""Explainable statistical baselines for human-reviewed water telemetry analytics.

These methods are statistical baselines, not validated hydrological models.
They never issue control commands and must not be used as safety interlocks.
"""
from __future__ import annotations

import math
from datetime import datetime, timezone
from statistics import median
from typing import Any


def _utc(value: datetime) -> datetime:
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)


def _epoch_hours(value: datetime) -> float:
    return _utc(value).timestamp() / 3600.0


def linear_forecast(rows: list[Any], horizon_hours: int = 24) -> dict[str, Any]:
    """Fit ordinary least squares against elapsed hours with a 95% prediction band."""
    if len(rows) < 5:
        raise ValueError("at least 5 eligible observations are required")
    ordered = sorted(rows, key=lambda row: _utc(row.observed_at))
    origin = _epoch_hours(ordered[0].observed_at)
    xs = [_epoch_hours(row.observed_at) - origin for row in ordered]
    ys = [float(row.value) for row in ordered]
    if not all(math.isfinite(value) for value in ys):
        raise ValueError("non-finite telemetry values cannot be forecast")
    x_mean, y_mean = sum(xs) / len(xs), sum(ys) / len(ys)
    sxx = sum((x - x_mean) ** 2 for x in xs)
    if sxx <= 1e-12:
        raise ValueError("observations must span more than one timestamp")
    slope = sum((x - x_mean) * (y - y_mean) for x, y in zip(xs, ys)) / sxx
    intercept = y_mean - slope * x_mean
    residuals = [y - (intercept + slope * x) for x, y in zip(xs, ys)]
    rmse = math.sqrt(sum(residual * residual for residual in residuals) / max(len(rows) - 2, 1))
    last_time = _utc(ordered[-1].observed_at)
    predictions = []
    for step in range(1, horizon_hours + 1):
        x = _epoch_hours(last_time) - origin + step
        estimate = intercept + slope * x
        leverage = math.sqrt(1.0 + 1.0 / len(rows) + ((x - x_mean) ** 2 / sxx))
        margin = 1.96 * rmse * leverage
        predictions.append({
            "at": datetime.fromtimestamp(last_time.timestamp() + step * 3600, timezone.utc).isoformat(),
            "value": round(estimate, 6),
            "lower_95": round(estimate - margin, 6),
            "upper_95": round(estimate + margin, 6),
        })
    return {
        "method": "ordinary_least_squares_trend_baseline",
        "confidence_level": 0.95,
        "sample_count": len(rows),
        "observed_from": _utc(ordered[0].observed_at).isoformat(),
        "observed_to": last_time.isoformat(),
        "slope_per_hour": round(slope, 9),
        "residual_rmse": round(rmse, 6),
        "unit": ordered[-1].unit,
        "predictions": predictions,
        "limitations": [
            "statistical trend baseline; not a calibrated hydrological model",
            "assumes the recent linear trend persists over the requested horizon",
            "prediction interval describes model residual uncertainty, not operational safety",
        ],
    }


def detect_anomalies(rows: list[Any], threshold: float = 3.5) -> dict[str, Any]:
    """Detect robust outliers using median/MAD with an explicit zero-MAD fallback."""
    if len(rows) < 8:
        raise ValueError("at least 8 eligible observations are required")
    ordered = sorted(rows, key=lambda row: _utc(row.observed_at))
    values = [float(row.value) for row in ordered]
    if not all(math.isfinite(value) for value in values):
        raise ValueError("non-finite telemetry values cannot be analyzed")
    center = median(values)
    deviations = [abs(value - center) for value in values]
    scale = 1.4826 * median(deviations)
    method = "median_absolute_deviation"
    if scale <= 1e-12:
        sorted_values = sorted(values)
        midpoint = len(sorted_values) // 2
        lower_half = sorted_values[:midpoint]
        upper_half = sorted_values[(len(sorted_values) + 1) // 2:]
        q1, q3 = median(lower_half), median(upper_half)
        scale = (q3 - q1) / 1.349
        method = "interquartile_range_fallback" if scale > 1e-12 else "constant_baseline_fallback"
    anomalies = []
    for row, value, deviation in zip(ordered, values, deviations):
        score = deviation / scale if scale > 1e-12 else None
        flagged = (score is not None and score > threshold) or (scale <= 1e-12 and deviation > 1e-12)
        if flagged:
            anomalies.append({
                "observation_id": row.id,
                "observed_at": _utc(row.observed_at).isoformat(),
                "value": value,
                "unit": row.unit,
                "robust_z_score": round(score, 4) if score is not None else None,
                "reason": "robust_score_above_threshold" if score is not None else "deviation_from_constant_baseline",
                "is_simulated": bool(row.is_simulated),
            })
    return {
        "method": method,
        "threshold": threshold,
        "baseline_median": round(center, 6),
        "sample_count": len(rows),
        "anomaly_count": len(anomalies),
        "anomalies": anomalies,
        "limitations": [
            "statistical outlier screening; not a fault diagnosis",
            "review sensor calibration, data quality and field context before action",
        ],
    }
