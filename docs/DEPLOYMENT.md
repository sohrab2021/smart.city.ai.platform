# Deployment

## Local setup
1. Install Docker Engine and the Compose plugin.
2. Clone the repository and copy `.env.example` to `.env`.
3. Set a unique high-entropy PostgreSQL password and use the same value in `POSTGRES_PASSWORD` and `DATABASE_URL`.
4. Set separate random values for `ADMIN_API_TOKEN` (operator writes) and `INGEST_API_TOKEN` (device ingestion). Never reuse either as the database or MQTT password.
5. Run `docker compose up --build -d`. The `migrate` service applies the Alembic schema before the API starts.
6. Check `docker compose ps` and open the dashboard/API URLs in README.

## Database backups and restore
- Create a PostgreSQL custom-format backup with `bash scripts/backup.sh`. Files are written under `backups/`, excluded from Git, and created with restrictive permissions.
- Copy backups to encrypted off-host storage; a backup on the same host is not disaster recovery.
- Restore with `bash scripts/restore.sh backups/your-backup.dump`. The script requires typing `RESTORE`, stops the API/dashboard during restore, and restarts them afterward. Restore replaces database objects; test it on a separate database before production use.

## Database migrations
The API no longer creates tables implicitly at startup. Compose runs `alembic upgrade head` through the one-shot `migrate` service. For local development, run `alembic upgrade head` from `backend/` after installing `requirements.txt`. Back up the database before applying production migrations.

## Optional MQTT
Create `infra/mosquitto/passwordfile` using `mosquitto_passwd`, matching `MQTT_USERNAME` and `MQTT_PASSWORD` in `.env`, then run `docker compose --profile iot up --build -d`. The password file is excluded from Git. MQTT is bound to localhost by default; configure TLS and per-device ACLs before production.

## Production checklist
- Use a supported host OS, firewall and automatic security updates.
- Terminate TLS at a maintained reverse proxy; expose only required public ports.
- Set `ADMIN_API_TOKEN` as a baseline gate for operator writes; this shared token is not user authentication. Add individual user authentication, MFA and RBAC before broad exposure.
- Move secrets to a managed secret store and rotate them.
- Configure MQTT TLS, per-device identities, topic ACLs and credential revocation.
- Configure off-host backups and restore drills.
- Pin container images to reviewed versions/digests and scan dependencies.
- Monitor disk, CPU, memory, service health and backups.
- Test upgrades and rollback in staging.

## Resource profile
The initial stack is designed as a lightweight foundation. Do not add large local language models, ThingsBoard, Kubernetes or heavy observability stacks to a small VPS without measuring resource capacity.
