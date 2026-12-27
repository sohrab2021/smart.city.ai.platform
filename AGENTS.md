# Coding agent instructions — Smart City AI Platform

This repository is a modular decision-support platform, initially focused on water infrastructure. Human operators remain responsible for operational decisions.

## Non-negotiable safety boundaries

- Never add a path that directly controls a dam gate, pump, valve, switchgear, PLC, SCADA, or other critical equipment.
- Do not turn model predictions, anomaly scores, weather estimates, or unverified telemetry into automatic operational commands.
- Preserve the human-review workflow for alerts and operational data. Any proposal that changes this boundary requires a separate explicit architecture and safety review.
- Keep synthetic/demo data visibly labeled and isolated from real operational records.
- Preserve provenance, timestamps, units, quality state, event identifiers, and operator attribution for observations.

## Before editing

1. Read the relevant architecture, API, security, integration, migration, and deployment docs plus the code and tests.
2. Identify the data path affected (ingestion, validation, storage, analytics, alerting, API, UI, MQTT, or deployment).
3. Define acceptance criteria and a small test plan before changing files.
4. Use a task-specific branch and small commits. Avoid broad refactors, unbounded data backfills, and simultaneous changes to unrelated services.
5. Never run migrations or destructive operations against production data. Test migrations against disposable CI databases or a copy with sensitive data removed.

## Data, APIs, and infrastructure

- Validate units, ranges, timestamps, source labels, quality values, and event IDs at ingestion boundaries.
- Keep telemetry ingestion disabled unless its required authentication is configured. Do not weaken token checks or silently enable optional MQTT services.
- Keep secrets out of Git, logs, examples, browser bundles, and error responses. Use environment variables/secrets management and update `.env.example` with placeholders only.
- Bound network calls, message sizes, queue growth, retries, and worker concurrency. Use timeouts and bounded retries; avoid infinite loops and unbounded parallel agent jobs.
- Keep database changes versioned with Alembic. Add migration tests and preserve backward compatibility where practical.
- Treat model output as untrusted input. Validate structured output before storage or display; record model/version and evaluation context for analytical results.
- Avoid exposing operator or infrastructure details in public logs and demo fixtures.

## Validation

Run the existing checks for the affected layer:

```bash
[ -f .env ] || cp .env.example .env  # never overwrite an existing local .env
docker compose config --quiet
cd backend && alembic upgrade head
python -m py_compile app/analytics.py app/weather.py scripts/train_inflow_model.py
pytest -q
cd ../frontend && npm run typecheck && npm run build
```

Run `alembic upgrade head` only against a disposable local or CI database, never against production data. Run backend tests with `PYTHONPATH=.` where required by the existing CI workflow. Do not install or upgrade dependencies unless the change needs them. Report every check actually run and distinguish skipped checks.

## Pull requests and checkpoints

- Keep each PR to one bounded capability or documentation change.
- Use Draft until CI, migration validation, and any required operational review are complete.
- Review the full diff for secret leakage, unsafe defaults, unit/provenance loss, and accidental changes to production boundaries.
- Before merge, verify the current PR head SHA, no conflicts, and green required checks. Do not merge a stale head.
- For long-running work, checkpoint after each independently testable stage; cap retries and stop with a clear blocker rather than repeatedly running a failing command.

## Inspiration and attribution

Use https://github.com/flowith-ai/awesome-gpt-6.3-astra as a curated source of ideas, not as production evidence. Reproduce relevant examples in a controlled environment, check their source license and security, and credit original authors. Do not import the entire case dataset or copy third-party media.
