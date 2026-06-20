#!/usr/bin/env bash
set -e

echo "Waiting for PostgreSQL..."
until pg_isready -h "${POSTGRES_HOST:-db}" -p "${POSTGRES_PORT:-5432}" -U "${POSTGRES_USER:-postgres}"; do
  sleep 1
done

echo "Running migrations..."
alembic upgrade head

echo "Loading seed data..."
python -m app.seed.seed_data || true

echo "Starting API..."
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
