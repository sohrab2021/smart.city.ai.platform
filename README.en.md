# Smart City AI Platform

A modular, AI-assisted decision-support platform for connected infrastructure, starting with **Smart Water & Dams**.

- Water-first: reservoirs, gauging stations, rainfall, inflow/outflow and alerts.
- Human-in-the-loop: no autonomous commands to gates, pumps, valves or critical infrastructure.
- Secure by default: no secrets in Git, authenticated MQTT and localhost-only service ports.
- Data honesty: simulated/demo data must never be presented as live telemetry.

## Version 0.1 status
This release provides a FastAPI health API, a Next.js starter dashboard, PostgreSQL/PostGIS, optional authenticated Mosquitto configuration, Docker Compose and CI. Persistent telemetry ingestion, user authentication, operational GIS and AI pipelines are future milestones. This is not an operational dam-control system and provides no live sensor data.

## Quick start
Requirements: Git, Docker Engine and Docker Compose.

```bash
git clone https://github.com/sohrab2021/smart.city.ai.platform.git
cd smart.city.ai.platform
cp .env.example .env
```

Set a long random PostgreSQL password in .env and use the same value in DATABASE_URL. Never commit .env.

```bash
docker compose up --build -d
docker compose ps
```

Dashboard: http://localhost:3000 · API: http://localhost:8000 · OpenAPI: http://localhost:8000/docs

## Optional MQTT
Create infra/mosquitto/passwordfile with mosquitto_passwd, then run docker compose --profile iot up -d mqtt. Use TLS, network restrictions and credential rotation before remote or production exposure.

## Local development
Backend: install backend/requirements.txt, run pytest -q, then uvicorn app.main:app --reload.
Frontend: run npm install, npm run typecheck and npm run dev from frontend/.

## Safety
This is a decision-support platform, not an industrial control system (ICS/SCADA). It must not issue autonomous control commands or replace existing safety systems. Data products must expose provenance, timestamp, quality and live-versus-simulated status.

Contributions: [CONTRIBUTING](docs/CONTRIBUTING.md). License: MIT.
