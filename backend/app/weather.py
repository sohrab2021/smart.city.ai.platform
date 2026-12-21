"""Read-only weather provider adapter backed by Open-Meteo.

Forecast values are model output. Archive values are reanalysis estimates, not
local rain-gauge observations. The adapter does not write weather into telemetry.
"""
from __future__ import annotations

from datetime import date
from typing import Any

import httpx

FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"
HOURLY = [
    "temperature_2m",
    "relative_humidity_2m",
    "precipitation",
    "rain",
    "snowfall",
    "et0_fao_evapotranspiration",
    "runoff",
    "wind_speed_10m",
]
DAILY = [
    "temperature_2m_max",
    "temperature_2m_min",
    "precipitation_sum",
    "rain_sum",
    "snowfall_sum",
    "et0_fao_evapotranspiration",
    "wind_speed_10m_max",
]


class WeatherProviderError(RuntimeError):
    pass


def _request(url: str, params: dict[str, Any]) -> dict[str, Any]:
    try:
        response = httpx.get(url, params=params, timeout=15.0)
        response.raise_for_status()
        payload = response.json()
    except (httpx.HTTPError, ValueError) as exc:
        raise WeatherProviderError("weather provider request failed") from exc
    if not isinstance(payload, dict) or "hourly" not in payload and "daily" not in payload:
        raise WeatherProviderError("weather provider returned an unexpected response")
    return payload


def forecast(latitude: float, longitude: float, days: int = 7) -> dict[str, Any]:
    payload = _request(FORECAST_URL, {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": ",".join(HOURLY),
        "daily": ",".join(DAILY),
        "forecast_days": days,
        "timezone": "auto",
    })
    return {
        "provider": "Open-Meteo",
        "dataset": "weather_forecast",
        "source_url": FORECAST_URL,
        "latitude": latitude,
        "longitude": longitude,
        "timezone": payload.get("timezone"),
        "timezone_abbreviation": payload.get("timezone_abbreviation"),
        "elevation": payload.get("elevation"),
        "hourly": payload.get("hourly", {}),
        "daily": payload.get("daily", {}),
        "hourly_units": payload.get("hourly_units", {}),
        "daily_units": payload.get("daily_units", {}),
        "data_semantics": "weather model forecast; not a station measurement",
    }


def archive(latitude: float, longitude: float, start_date: date, end_date: date) -> dict[str, Any]:
    payload = _request(ARCHIVE_URL, {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "hourly": ",".join(HOURLY),
        "daily": ",".join(DAILY),
        "timezone": "auto",
    })
    return {
        "provider": "Open-Meteo",
        "dataset": "historical_weather_reanalysis",
        "source_url": ARCHIVE_URL,
        "latitude": latitude,
        "longitude": longitude,
        "timezone": payload.get("timezone"),
        "timezone_abbreviation": payload.get("timezone_abbreviation"),
        "elevation": payload.get("elevation"),
        "hourly": payload.get("hourly", {}),
        "daily": payload.get("daily", {}),
        "hourly_units": payload.get("hourly_units", {}),
        "daily_units": payload.get("daily_units", {}),
        "data_semantics": "ERA5/ERA5-Land reanalysis estimate; not local gauge observation",
    }
