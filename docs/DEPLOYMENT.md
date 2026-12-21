# Deployment

## Local setup
1. Install Docker Engine and the Compose plugin.
2. Clone the repository and copy .env.example to .env.
3. Set a unique high-entropy PostgreSQL password and use the same value in POSTGRES_PASSWORD and DATABASE_URL.
4. Start services with docker compose up --build -d.
5. Check docker compose ps and open the dashboard/API URLs in README.

## Optional MQTT
Create infra/mosquitto/passwordfile using mosquitto_passwd, then run docker compose --profile iot up -d mqtt. This file is intentionally excluded from Git. MQTT is bound to localhost by default.

## Production checklist
- Use a supported host OS, firewall and automatic security updates.
- Terminate TLS at a maintained reverse proxy; expose only required public ports.
- Configure real authentication and authorization before exposing the dashboard/API.
- Move secrets to a managed secret store and rotate them.
- Configure off-host backups and restore drills.
- Pin container images to reviewed versions/digests and scan dependencies.
- Monitor disk, CPU, memory, service health and backups.
- Keep database/broker ports private; test upgrades and rollback in staging.

## Resource profile
The initial stack is a lightweight development foundation. Do not add large local language models, ThingsBoard, Kubernetes or heavy observability stacks to a small VPS without measuring resource capacity.
