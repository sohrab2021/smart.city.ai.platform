# Data Model

The first Alembic migration and SQLAlchemy models implement the core water telemetry entities. Organization, Event, Document, AIInference and AuditLog are future extensions, not implemented tables in the current MVP.

## Implemented tables

| Table | Purpose | Important fields |
|---|---|---|
| `assets` | Dam, reservoir, station, canal or pump station | id, code, name, asset_type, latitude, longitude, status |
| `sensors` | Instrument attached to an asset | id, asset_id, code, name, kind, unit, min_value, max_value, status |
| `observations` | Immutable sensor reading | id, sensor_id, external_id, observed_at, received_at, value, unit, quality, source, is_simulated |
| `alerts` | Threshold condition requiring review | id, asset_id, sensor_id, severity, title, description, state, is_simulated, created_at |

## Planned entities

| Entity | Purpose | Important fields |
|---|---|---|
| Organization | Tenant/owner boundary | id, name, status |
| Event | Operational/external event | id, asset_id, event_type, occurred_at |
| Document | Controlled source document | id, source_uri, checksum, classification |
| AIInference | Advisory model output | model, version, input_refs, output, confidence, reviewed_by |
| AuditLog | Traceable user action | actor, action, resource, timestamp |

## Data rules
- Store timestamps in UTC and render in the configured user timezone.
- Store units explicitly; preserve original values during normalization.
- Preserve source observation time and platform receive time.\n- Record `entered_by` for manual observations; device/import records leave it empty unless an authenticated operator explicitly imports them.\n- New manual entries default to `unverified`; AI analytics use only `good` quality records.
- Mark simulated/test records explicitly; never silently mix them with live data.
- Use `event_id` as an idempotency key; a key cannot be reused across sensors.
- Use explicit SRID 4326 for future PostGIS geometry columns; current coordinates are WGS84 latitude/longitude.
- Define retention, privacy classification and tenant ownership before production.

## Illustrative observation (simulated)
```json
{
  "sensor_code": "LEVEL-001",
  "observed_at": "2026-12-22T08:30:00Z",
  "value": 12.45,
  "unit": "m",
  "quality": "unverified",
  "source": "simulator",
  "is_simulated": true,
  "event_id": "sim-000001"
}
```
