#!/bin/sh
set -e

echo "[entrypoint] collectstatic..."
python manage.py collectstatic --noinput

echo "[entrypoint] migrate..."
python manage.py migrate --noinput

echo "[entrypoint] seed_owner (no-op if OWNER_USERNAME unset or already exists)..."
python manage.py seed_owner || true

echo "[entrypoint] starting: $@"
exec "$@"
