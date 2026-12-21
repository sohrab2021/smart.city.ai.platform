# Roadmap

Items below are planned, not claims of implemented functionality.

## Phase 0 — Foundation (current)
- [x] Repository documentation and conventions
- [x] FastAPI health API and starter dashboard
- [x] PostgreSQL/PostGIS container foundation
- [x] Optional authenticated MQTT profile
- [x] Backend tests and frontend CI checks

## Phase 1 — Reliable water data
- [ ] Asset, station, sensor and observation schemas
- [ ] Database migrations and repository layer
- [ ] Authenticated telemetry ingestion and idempotency
- [ ] Units, validation, quality flags and provenance
- [ ] Clearly labeled synthetic fixtures

## Phase 2 — Operations dashboard
- [ ] Asset registry and role-based access
- [ ] Reservoir/station maps using PostGIS
- [ ] Time-series charts for levels, rainfall and flow
- [ ] Alert lifecycle and audit history

## Phase 3 — Analytics and AI
- [ ] Threshold rules and anomaly detection
- [ ] Forecasting with backtesting and uncertainty
- [ ] OCR/RAG with source citations and access filtering
- [ ] Computer vision with human review
- [ ] Model evaluation and drift monitoring

## Phase 4 — Integrations and scale
- [ ] ThingsBoard and external GIS adapters
- [ ] Weather/hydrology providers
- [ ] Observability, backups and disaster-recovery drills
- [ ] Multi-tenant boundaries and deployment hardening

## Non-goals
Autonomous control of critical infrastructure, replacement of certified SCADA/ICS systems, and unreviewed AI-generated operational commands.
