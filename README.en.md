# Smart City AI Platform

A modular decision-support platform for connected infrastructure, starting with **Smart Water & Dams**.

## Version 0.2 — Water Data MVP
- FastAPI asset and sensor registry for dams, reservoirs and gauging stations.
- Telemetry ingestion with unit validation, quality/source metadata and idempotency keys.
- PostgreSQL persistence and threshold-based warning alerts.
- Alert lifecycle: open, acknowledged and resolved, with dashboard actions.
- Next.js dashboard connected to the API, including asset/sensor registration and latest readings.
- Automated backend tests and frontend type/build checks.

MQTT ingestion, operational GIS, user authentication and AI models are not implemented yet. No live data is fabricated when no field source is connected.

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

Set a high-entropy PostgreSQL password in `.env` and use the same value in `DATABASE_URL`. Never commit `.env`.

```bash
docker compose up --build -d
```

Dashboard: http://localhost:3000 · API: http://localhost:8000 · OpenAPI: http://localhost:8000/docs

## Telemetry example
Create an asset and sensor first, then post a reading to `/api/v1/telemetry`. Include `X-Ingest-Token` when `INGEST_API_TOKEN` is configured. Use `is_simulated: true` for test data and a unique `event_id` for retry-safe ingestion.

## Current limitations
The optional Mosquitto service is not yet connected to an ingestion worker. GIS maps, authentication, Alembic migrations, time-series analytics and AI inference remain roadmap work. This project is not an ICS/SCADA system and must not control critical infrastructure.

License: MIT.
