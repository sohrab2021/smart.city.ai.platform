# Smart City AI Platform

A modular decision-support platform for connected infrastructure, starting with **Smart Water & Dams**.

## Version 0.2 — Water Data MVP
- FastAPI asset and sensor registry for dams, reservoirs and gauging stations.
- Telemetry ingestion with unit validation, quality/source metadata and idempotency keys.
- PostgreSQL persistence and threshold-based warning alerts.
- Alert lifecycle: open, acknowledged and resolved, with dashboard actions.
- Next.js dashboard connected to the API, including asset/sensor registration and latest readings.
- Automated backend tests and frontend type/build checks.

MQTT ingestion is available as an optional authenticated broker/worker profile. Interactive GIS and historical telemetry charts are available. Open-Meteo forecast and ERA5/ERA5-Land archive access, plus authenticated idempotent hydrology-observation batch import, are included. An offline one-hour-ahead inflow model training/evaluation pipeline is provided but has not been trained on operational data. Explainable statistical trend forecasting and robust anomaly screening are included as prototypes; calibrated hydrological models, individual user authentication/RBAC and production AI monitoring are not implemented yet. Operator mutations can be guarded with a shared admin token; this is not a full identity system. No live data is fabricated when no field source is connected.

## Safety and data integrity
- Human-in-the-loop decision support only; no commands are sent to gates, pumps, valves or critical equipment.
- Simulated observations remain explicitly labeled.
- Each observation stores timestamp, unit, quality and source.
- In production, telemetry ingestion is disabled unless `INGEST_API_TOKEN` is configured.

## Quick start
Requirements: Git, Docker Engine and Docker Compose.

```bash
git clone https://github.com/sohrab2021/smart.city.ai.platform.git
cd smart.city.ai.platform
cp .env.example .env
```

Set a high-entropy PostgreSQL password in `.env` and use the same value in `DATABASE_URL`. For production, also set separate random values for `ADMIN_API_TOKEN` and `INGEST_API_TOKEN`. Never commit `.env`.

```bash
docker compose up --build -d
```

Dashboard: http://localhost:3000 · API: http://localhost:8000 · OpenAPI: http://localhost:8000/docs

## Telemetry example
Create an asset and sensor first, then post a reading to `/api/v1/telemetry`. Include `X-Ingest-Token` when `INGEST_API_TOKEN` is configured. Use `is_simulated: true` for test data and a unique `event_id` for retry-safe ingestion.

## Current limitations
The optional Mosquitto service is connected to an ingestion worker. GIS maps, time-series charts and explainable statistical analytics are available. Individual user authentication/RBAC, calibrated hydrological forecasting, model validation and production AI monitoring remain future work. This project is not an ICS/SCADA system and must not control critical infrastructure.

License: MIT.
