# Security

## Current baseline
- No real API keys, passwords or certificates belong in Git.
- `.env`, MQTT password files, SQLite files and private keys are ignored.
- PostgreSQL and MQTT host ports bind to loopback by default.
- MQTT anonymous access is disabled; the optional ingestion worker authenticates to the broker and API.
- Telemetry ingestion supports `X-Ingest-Token`; production mode refuses ingestion when the token is not configured.
- CI uses read-only repository permissions, tests backend behavior, checks frontend types/build and fails on moderate-or-higher npm advisories.
- Manual observations require `X-Admin-Token`, record the operator-supplied name in `entered_by`, and default to `unverified`; this name is attribution metadata, not proof of identity.\n- Operator mutations require `X-Admin-Token` in every non-test environment. The API fails closed with HTTP 503 when `ADMIN_API_TOKEN` is missing; only the automated test environment bypasses this guard. The dashboard keeps the entered token in memory only.
- This shared-token gate is not individual identity, MFA, RBAC, session management or audit attribution. Keep the service on a trusted network until full identity and authorization are deployed.

## Before production
- Replace the shared admin token with individual user authentication, MFA for privileged roles and server-side RBAC for asset, sensor and alert writes.
- Put public traffic behind TLS termination, rate limiting and a hardened reverse proxy.
- Restrict database/broker network paths; rotate credentials and use a secret manager.
- Configure MQTT TLS, per-device identities, topic ACLs and credential revocation.
- Configure encrypted backups, retention policies and tested restore procedures.
- Add audit logs, security monitoring and dependency/image scanning.
- Define data classification, retention, privacy and incident response.
- Threat-model integrations and AI workflows; validate outputs and require human approval.

## Critical infrastructure boundary
Never connect this platform directly to actuator networks. Do not implement autonomous commands to gates, pumps, valves or other critical equipment. Maintain separation from certified control and safety systems.
