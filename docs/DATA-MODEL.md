# Data Model (target)

This is a conceptual model only; application migrations and ORM models are not yet implemented.

| Entity | Purpose | Important fields |
|---|---|---|
| Organization | Tenant/owner boundary | id, name, status |
| Asset | Dam, reservoir, station, canal | id, organization_id, type, name, location |
| Sensor | Instrument | id, asset_id, kind, unit, status |
| Observation | Immutable measured value | sensor_id, observed_at, received_at, value, unit, quality, source |
| Alert | Condition requiring review | id, rule_id, severity, state, opened_at |
| Event | Operational/external event | id, asset_id, event_type, occurred_at |
| Document | Controlled source document | id, source_uri, checksum, classification |
| AIInference | Advisory model output | model, version, input_refs, output, confidence, reviewed_by |
| AuditLog | Traceable action | actor, action, resource, timestamp |

## Data rules
- Store timestamps in UTC and render in the configured user timezone.
- Store units explicitly; preserve original values during normalization.
- Preserve source observation time and platform receive time.
- Mark simulated/test records explicitly; never silently mix them with live data.
- Prefer immutable observations and append-only audit events.
- Use explicit SRID for PostGIS geometries.
- Define retention, privacy classification and tenant ownership before production.

## Illustrative observation (simulated)
```json
{
  "sensor_id": "sensor-example-001",
  "observed_at": "2026-01-15T08:30:00Z",
  "value": 12.45,
  "unit": "m",
  "quality": "unverified",
  "source": "simulator",
  "is_simulated": true
}
```
