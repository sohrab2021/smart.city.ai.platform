# Roadmap

Items below are planned, not claims of implemented functionality.

## Phase 0 — Foundation (complete)
- [x] Repository documentation and conventions
- [x] FastAPI API and Next.js dashboard foundation
- [x] PostgreSQL/PostGIS container foundation
- [x] Optional authenticated MQTT broker profile
- [x] CI for backend tests and frontend build

## Phase 1 — Water data MVP (implemented baseline)
- [x] Asset registry API
- [x] Sensor registry API with measurement units and thresholds
- [x] Telemetry ingestion API with token option and idempotency key
- [x] Observation persistence and data-quality/source/simulation metadata
- [x] Threshold-based warning generation
- [x] Alert lifecycle (open, acknowledged, resolved)
- [x] Dashboard summary, latest observation feed and alert actions
- [x] GeoJSON export for geolocated assets
- [x] MQTT subscriber worker forwarding authenticated telemetry to the API
- [x] Initial Alembic schema migration
- [ ] Per-device MQTT identities and topic ACLs
- [ ] Retention policies and migration rollback drills
- [x] Shared admin-token gate for operator mutations (baseline only)

## Phase 2 — Operations dashboard
- [x] Interactive GIS map with OpenStreetMap tiles, GeoJSON asset markers and type filters (WGS84 point layer; PostGIS geometry layers remain future work)
- [x] Historical telemetry API filters and interactive sensor time-series chart (raw readings; advanced reservoir analytics remain future work)
- [ ] Individual user authentication, MFA, RBAC and audit history
- [ ] Alert assignment, acknowledgement notes and notifications

## Phase 3 — Analytics and AI
- [x] Explainable linear trend forecast baseline with 95% prediction interval (prototype; no hydrological calibration/backtesting yet)
- [x] Robust median/MAD telemetry outlier screening (prototype; configurable threshold; full rule management remains future work)
- [ ] OCR/RAG with source citations and document access filtering
- [ ] Computer vision with human review
- [ ] Model evaluation, monitoring and drift detection

## Phase 4 — Integrations and production readiness
- [ ] ThingsBoard and external GIS adapters
- [x] Open-Meteo forecast and ERA5/ERA5-Land archive read-only adapters
- [x] Operator-authenticated, idempotent hydrology station observation batch import
- [ ] Source-specific official hydrometric agency connectors and automatic scheduled synchronization
- [ ] TLS, secret manager, backups and disaster-recovery drills
- [ ] Security review, load tests and observability

## Non-goals
Autonomous control of critical infrastructure, replacement of certified SCADA/ICS systems, and unreviewed AI-generated operational commands.
