# Architecture

Build a modular decision-support platform for water infrastructure first, with a path to broader smart-city domains. Favor small deployable services, explicit interfaces, observable data lineage and human approval.

## Components
1. Dashboard (Next.js): operator-facing maps, alerts and asset context; current UI is a starter shell.
2. API (FastAPI): service boundary; current implementation exposes system and health endpoints only.
3. PostgreSQL/PostGIS: spatial and relational data foundation; application migrations and repositories are future work.
4. Mosquitto/MQTT: optional authenticated sensor messaging; disabled unless the iot Compose profile is enabled.
5. AI services (planned): forecasting, anomaly detection, document intelligence, RAG and computer vision.
6. Integration adapters (planned): ThingsBoard, hydrology providers, GIS and enterprise systems.

## Target data flow
Sensor/gateway → authenticated MQTT → schema validation and quality checks → durable observation store → analytics/rules → alert API → human review in dashboard.

## Deployment
Docker Compose is the initial target. Keep PostgreSQL and broker private; publish required web services through a hardened TLS reverse proxy with authentication in production. Do not deploy Kubernetes or large local models by default on small VPS hardware.

## Trust and safety
- Read-only integrations by default.
- No autonomous actuation of dams, gates, pumps or valves.
- Preserve source, observed_at, received_at, quality and simulation status.
- AI output is advisory, explainable and reviewable; record model/version and evidence references.
