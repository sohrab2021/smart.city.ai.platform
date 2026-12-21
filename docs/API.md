# API Reference

The API is served by FastAPI. Interactive OpenAPI documentation is available at `/docs`.

## Operator access
- Mutating endpoints require `X-Admin-Token` when `ADMIN_API_TOKEN` is configured.
- In `ENVIRONMENT=production`, the API fails closed with HTTP 503 if `ADMIN_API_TOKEN` is missing.
- The dashboard accepts the token in a password field and keeps it in memory only. Use HTTPS for remote access.
- This shared-token gate is a basic safeguard, not per-user identity, MFA or RBAC.

## Assets
- `POST /api/v1/assets` — create an asset. Required: unique `code`, `name`; optional type, description and coordinates.
- `GET /api/v1/assets` — list assets.
- `GET /api/v1/assets.geojson` — return assets with coordinates as a GeoJSON FeatureCollection (WGS84 longitude/latitude).

## Sensors
- `POST /api/v1/sensors` — create a sensor linked to an asset. Set `unit` and optional `min_value` / `max_value` thresholds.
- `GET /api/v1/sensors?asset_id=1` — list sensors, optionally filtered by asset.

## Telemetry
- `POST /api/v1/telemetry` — ingest one observation. Payload fields: `sensor_code`, ISO-8601 `observed_at`, numeric `value`, `unit`, `quality`, `source`, `is_simulated`, and optional idempotency `event_id`.
- `GET /api/v1/observations?sensor_id=1` — query recent observations. Optional `start_at` and `end_at` ISO-8601 filters return the selected time window in ascending order; timestamps without offsets are interpreted as UTC. `limit` accepts 1–2000. If the start is later than the end, the API returns HTTP 422.
- `X-Ingest-Token` header is required when `INGEST_API_TOKEN` is configured. Production mode refuses ingestion when the token is not configured.
- Repeated `event_id` values return the previously stored observation for the same sensor. Reuse across sensors is rejected.
- Unit mismatches and unknown sensors are rejected. Values outside sensor thresholds create warning alerts.

## Explainable analytics
- `GET /api/v1/analytics/forecast?sensor_id=1&horizon_hours=24` — ordinary-least-squares trend baseline with a 95% prediction interval. `horizon_hours` is 1–168 and `limit` is 5–1000. At least five eligible observations at distinct times are required.
- `GET /api/v1/analytics/anomalies?sensor_id=1&threshold=3.5` — robust median/MAD outlier screening; threshold is 1.5–8 and at least eight eligible observations are required.
- Both endpoints exclude simulated readings by default and only use `good` or `unverified` quality values. Set `include_simulated=true` only for an explicitly labelled test analysis. Suspect/bad observations are excluded.
- These are transparent statistical baselines, not calibrated hydrological forecasts, fault diagnoses or safety functions. Outputs are advisory and require human review.

## Alerts and dashboard
- `GET /api/v1/alerts?state=open` — list alerts.
- `PATCH /api/v1/alerts/{id}` — set state to `open`, `acknowledged` or `resolved`.
- `GET /api/v1/dashboard` — aggregate counts and latest observations.

## Data semantics
All timestamps should include a timezone; naive timestamps are interpreted as UTC. Every observation carries quality, source and simulated/live status. Do not mix simulated values with operational data without preserving that flag.

## Weather and hydrology data
- `GET /api/v1/weather/forecast?asset_id=1&forecast_days=7` — Open-Meteo weather model forecast for the WGS84 coordinates of an asset. Forecast horizon: 1–16 days.
- `GET /api/v1/weather/archive?asset_id=1&start_date=2025-01-01&end_date=2025-12-31` — historical ERA5/ERA5-Land reanalysis; date range is limited to 366 days and cannot extend into the future.
- Weather endpoints are read-only and do not write model output into sensor telemetry. Forecast values are weather-model output; archive values are reanalysis estimates, not local rain-gauge observations.
- `POST /api/v1/hydrology/import` — operator-authenticated bulk import of up to 1,000 historical observations. Requires `X-Admin-Token`, a pre-registered sensor, matching units and a stable unique `event_id` per reading. Preserve the actual station/source name and the upstream quality flag. The API does not independently verify imported source data.
- Example batch body: `{"records":[{"sensor_code":"INFLOW-01","observed_at":"2025-01-01T00:00:00Z","value":12.5,"unit":"m3/s","quality":"good","source":"station-123","event_id":"station-123-20250101T0000"}]}`.
- Official local hydrometric station feeds are not assumed. Connect an agency feed only after its API/CSV schema, licensing, station identifiers, datum, units and quality flags have been verified.
