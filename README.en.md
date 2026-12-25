# Smart City AI Platform

A modular decision-support platform for connected infrastructure, starting with **Smart Water & Dams**.

[Dataset repository & governance](docs/DATASET_REPOSITORY.md) · [Security](docs/SECURITY.md)

## Version 0.2 — Water Data MVP
- FastAPI asset and sensor registry for dams, reservoirs and gauging stations.
- Telemetry ingestion with unit validation, quality/source metadata and idempotency keys.
- PostgreSQL persistence and threshold-based warning alerts.
- Alert lifecycle: open, acknowledged and resolved, with dashboard actions.
- Next.js dashboard with asset/sensor registration and an operator-first manual observation form that records operator attribution and source.
- Automated backend tests and frontend type/build checks.

MQTT ingestion is available as an optional authenticated broker/worker profile. Interactive GIS and historical telemetry charts are available. Optional weather-model/reanalysis endpoints and authenticated hydrology batch import are available but are not automatically polled by the dashboard or treated as field measurements. An offline one-hour-ahead inflow model training/evaluation pipeline is provided but has not been trained on operational data. Explainable statistical trend forecasting and robust anomaly screening are included as prototypes; calibrated hydrological models, individual user authentication/RBAC and production AI monitoring are not implemented yet. Operator mutations can be guarded with a shared admin token; this is not a full identity system. A fresh installation contains no field measurements. The operator must enter operational observations; demo data is synthetic and remains separate from the operational database.

## Safety and data integrity
- Human-in-the-loop decision support only; no commands are sent to gates, pumps, valves or critical equipment.
- Demo values are static synthetic examples and never seed the operational database.
- Operational observations must be entered by an operator (or an explicitly configured and authorized integration), with timestamp, unit, quality, source and operator attribution.
- New manual entries default to unverified and are excluded from AI analytics until explicitly verified as good.
- In production, telemetry ingestion is disabled unless `INGEST_API_TOKEN` is configured.

## Quick start
Requirements: Git, Docker Engine and Docker Compose.

```bash
git clone https://github.com/sohrab2021/smart.city.ai.platform.git
cd smart.city.ai.platform
cp .env.example .env
```

Set a high-entropy PostgreSQL password in `.env` and use the same value in `DATABASE_URL`. Set a separate strong `ADMIN_API_TOKEN` to enable the operator form. `INGEST_API_TOKEN` is needed only if you explicitly enable a device/MQTT integration. Never commit `.env`.

```bash
docker compose up --build -d
```

Dashboard: http://localhost:3000 · API: http://localhost:8000 · OpenAPI: http://localhost:8000/docs

## Operator data entry
Create an asset and sensor in the dashboard, then use the manual observation form. The operator name is required and readings default to `unverified`. The optional device/MQTT ingestion route is not enabled by default and must be explicitly configured and authorized.

## Current limitations
The optional Mosquitto service is connected to an ingestion worker. GIS maps, time-series charts and explainable statistical analytics are available. Individual user authentication/RBAC, calibrated hydrological forecasting, model validation and production AI monitoring remain future work. This project is not an ICS/SCADA system and must not control critical infrastructure.

License: MIT.
