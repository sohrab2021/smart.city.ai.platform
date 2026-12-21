# Architecture

Build a modular decision-support platform for water infrastructure first, with a path to broader smart-city domains. Favor small deployable services, explicit interfaces, observable data lineage and human approval.

## Components
1. Dashboard (Next.js 16): connected operator interface for asset/sensor registration, latest telemetry and alert review.
2. API (FastAPI): asset and sensor registry, telemetry ingestion, observations, alert lifecycle, dashboard summary and GeoJSON export.
3. PostgreSQL/PostGIS: relational data foundation with PostGIS enabled; current MVP stores WGS84 latitude/longitude and exposes GeoJSON. Advanced spatial geometry/layers remain future work.
4. Alembic: versioned database schema; Compose runs a one-shot migration service before starting the API.
5. Mosquitto/MQTT: optional authenticated broker and Python ingestion worker; enabled through the `iot` Compose profile.
6. Analytics service: explainable ordinary-least-squares trend baseline with a 95% prediction interval and robust median/MAD outlier screening. These are prototype statistical baselines, not calibrated hydrological models. Document intelligence, RAG and computer vision remain planned.
7. Integration adapters (planned): ThingsBoard, hydrology providers, GIS and enterprise systems.

## Data flow
Field sensor/gateway → authenticated MQTT topic → ingestion worker → token-protected API → schema/unit/idempotency checks → PostgreSQL observation store → threshold alert rules → dashboard and human review.

## Deployment
Docker Compose is the initial target. Keep PostgreSQL and broker private; publish required web services through a hardened TLS reverse proxy with authentication in production. Do not deploy Kubernetes or large local models by default on small VPS hardware.

## Trust and safety
- Read-only integrations by default.
- No autonomous actuation of dams, gates, pumps or valves.
- Preserve source, observed_at, received_at, quality and simulation status.
- AI output is advisory, explainable and reviewable; record model/version and evidence references.
- The current starter API has no end-user authentication or role-based authorization; do not expose it publicly before those controls are added.
