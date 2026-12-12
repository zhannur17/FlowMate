#!/usr/bin/env bash

set -e

echo "Initializing FlowMate database..."
python -m backend.seed
python -m backend.seed_extended

echo "Starting FlowMate API..."
exec python -m uvicorn backend.main:app \
    --host 0.0.0.0 \
    --port "${PORT:-8000}" \
    --workers 1