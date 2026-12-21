#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"
BACKUP="${1:-}"
if [[ -z "$BACKUP" || ! -f "$BACKUP" ]]; then
  echo "Usage: $0 backups/backup-file.dump" >&2
  exit 2
fi

echo "WARNING: this replaces objects in the configured database."
read -r -p "Type RESTORE to continue: " CONFIRM
if [[ "$CONFIRM" != "RESTORE" ]]; then
  echo "Cancelled."
  exit 1
fi

restart_services() {
  docker compose start api dashboard >/dev/null 2>&1 || true
}
docker compose stop api dashboard
trap restart_services EXIT

docker compose exec -T db sh -c 'pg_restore --clean --if-exists --no-owner --no-privileges -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < "$BACKUP"
echo "Restore completed. Application services will be restarted."
