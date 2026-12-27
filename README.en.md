# Smart City AI Platform

A modular, open-source **decision-support** platform for connected infrastructure, starting with **Smart Water & Dams** — reservoirs, gauging stations and the people who operate them.

[فارسی](README.md) · [Architecture](docs/ARCHITECTURE.md) · [API](docs/API.md) · [Roadmap](docs/ROADMAP.md) · [Security](docs/SECURITY.md) · [Contributing](docs/CONTRIBUTING.md) · [Dataset governance](docs/DATASET_REPOSITORY.md)

## Mission

Water data is often scattered, late or locked inside local systems, while the people responsible for dams and reservoirs need a clear, trustworthy picture to make good decisions. This project builds a small, transparent, self-hostable platform that any community — anywhere in the world — can run, inspect and improve, so that shared knowledge about water supports safety, cooperation and a free and peaceful world. It is an early MVP, not a finished product, and it never replaces the judgement of human operators.

**مأموریت:** داده‌های آب اغلب پراکنده، دیرهنگام یا محبوس در سامانه‌های محلی‌اند، در حالی که مسئولان سدها و مخازن برای تصمیم‌گیری درست به تصویری روشن و قابل اعتماد نیاز دارند. این پروژه پلتفرمی کوچک، شفاف و قابل میزبانی توسط خود کاربر می‌سازد که هر جامعه‌ای در هر جای جهان بتواند آن را اجرا، بررسی و بهتر کند تا دانش مشترک درباره آب به ایمنی، همکاری و دنیایی آزاد و صلح‌آمیز کمک کند. این یک MVP اولیه است، نه محصول نهایی، و هرگز جای قضاوت اپراتور انسانی را نمی‌گیرد.

## What problem it solves

- Operators record observations (level, inflow, rainfall, …) with timestamp, unit, quality, source and their own name — no anonymous or untraceable numbers.
- Threshold breaches become alerts with a clear lifecycle: open → acknowledged → resolved.
- Demo/sample data is synthetic, clearly labelled, and never mixed into the operational database.
- Optional integrations (MQTT devices, weather models, hydrology batch import) stay off until explicitly configured and authorized.

## Safety boundary — read this first

> **Human-in-the-loop decision support only. This software never sends commands to gates, pumps, valves or any critical equipment.** It is not an ICS/SCADA system and must not be used to control critical infrastructure. Every output requires review by a qualified human operator.

- A fresh installation contains **no field measurements**; operational data must be entered by an operator or an explicitly authorized integration.
- New manual entries default to `unverified` and are excluded from AI analytics until explicitly verified as good.
- In production, telemetry ingestion is disabled unless `INGEST_API_TOKEN` is configured.
- Operator mutations can be guarded with a shared admin token; this is a basic safeguard, not a full identity system.

## Version 0.2 — Water Data MVP

- FastAPI asset and sensor registry for dams, reservoirs and gauging stations, with GeoJSON output for assets that have coordinates.
- Telemetry ingestion with unit validation, quality/source metadata and idempotency keys.
- PostgreSQL/PostGIS persistence (Alembic migrations) and threshold-based warning alerts.
- Next.js dashboard with asset/sensor registration, GIS map, historical telemetry charts and an operator-first manual observation form.
- MQTT ingestion as an optional authenticated broker/worker profile.
- Optional weather-model/reanalysis endpoints and authenticated hydrology batch import — not automatically polled by the dashboard and never treated as field measurements.
- Explainable statistical trend forecasting and robust anomaly screening as prototypes; an offline one-hour-ahead inflow model training/evaluation pipeline that has **not** been trained on operational data.
- Automated backend tests and frontend type/build checks in CI.

## Quick start

Requirements: Git, Docker Engine and Docker Compose.

```bash
git clone https://github.com/sohrab2021/smart.city.ai.platform.git
cd smart.city.ai.platform
[ -f .env ] || cp .env.example .env
```

Set a high-entropy PostgreSQL password in `.env` and use the same value in `DATABASE_URL`. Set a separate strong `ADMIN_API_TOKEN` to enable the operator form. `INGEST_API_TOKEN` is needed only if you explicitly enable a device/MQTT integration. Never commit `.env`.

```bash
docker compose up --build -d
```

Dashboard: http://localhost:3000 · API: http://localhost:8000 · OpenAPI: http://localhost:8000/docs

## Operator data entry

Create an asset and sensor in the dashboard, then use the manual observation form. The operator name is required and readings default to `unverified`. The optional device/MQTT ingestion route is not enabled by default and must be explicitly configured and authorized. See [docs/INTEGRATIONS.md](docs/INTEGRATIONS.md).

## Current limitations

Individual user authentication/RBAC, calibrated hydrological forecasting, out-of-sample model validation and production AI monitoring are **not implemented yet**. The shared admin token is only a basic protective layer. Treat forecasts and anomaly flags as decision support that a human must verify, not as operational truth.

## Development

- Backend: Python 3.12 — install `backend/requirements.txt`, then run `pytest -q` from `backend/` (with `PYTHONPATH=.`).
- Frontend: Node.js 22 — run `npm install`, `npm run typecheck` and `npm run build` from `frontend/`.

## Contributing

Contributions from anywhere are welcome — code, documentation, translations, tests and field experience. Start with [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md). Please keep changes small and reviewable, label demo data clearly, never commit secrets or production telemetry, and describe the safety implications of anything touching telemetry, maps or AI outputs. Autonomous control features are out of scope.

## License

[MIT](LICENSE) — free to use, study, share and improve.
