# Security

## Current baseline
- No real API keys, passwords or certificates belong in Git.
- .env, MQTT password files and private keys are ignored.
- PostgreSQL and MQTT host ports bind to loopback by default.
- MQTT anonymous access is disabled.
- CI uses read-only repository permissions.
- The API currently exposes starter/health endpoints only; it is not production-ready.

## Before production
- Add user authentication, MFA for privileged roles and server-side authorization.
- Put public traffic behind TLS termination, rate limiting and a hardened reverse proxy.
- Restrict database/broker network paths; rotate credentials and use a secret manager.
- Configure MQTT TLS, per-device identities, topic ACLs and credential revocation.
- Add database migrations, encrypted backups and tested restore procedures.
- Add audit logs, security monitoring and dependency/image scanning.
- Define data classification, retention, privacy and incident response.
- Threat-model integrations and AI workflows; validate outputs and require human approval.

## Critical infrastructure boundary
Never connect this starter platform directly to actuator networks. Do not implement autonomous commands to gates, pumps, valves or other critical equipment. Maintain separation from certified control and safety systems.
