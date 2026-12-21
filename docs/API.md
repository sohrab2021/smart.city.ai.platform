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

## Alerts and dashboard
- `GET /api/v1/alerts?state=open` — list alerts.
- `PATCH /api/v1/alerts/{id}` — set state to `open`, `acknowledged` or `resolved`.
- `GET /api/v1/dashboard` — aggregate counts and latest observations.

## Data semantics
All timestamps should include a timezone; naive timestamps are interpreted as UTC. Every observation carries quality, source and simulated/live status. Do not mix simulated values with operational data without preserving that flag.
