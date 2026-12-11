#!/usr/bin/env bash
# Generates src/shared/api/schema.d.ts from the API's OpenAPI schema (constitution: API types
# generated from OpenAPI). Runs in CI before lint and type checks, so a backend change that
# breaks the frontend fails `tsc`. Requires uv (backend toolchain).
set -euo pipefail
cd "$(dirname "$0")/.."

# Export only: no database connection is opened. These are placeholders, not secrets.
(
  cd ../backend
  FA_DATABASE_URL="${FA_DATABASE_URL:-postgresql+psycopg://openapi:openapi@localhost:5432/openapi}" \
  FA_JOBS_TOKEN="${FA_JOBS_TOKEN:-openapi-export-only}" \
    uv run --frozen python -c \
    "import json, sys; from app.main import create_app; json.dump(create_app().openapi(), sys.stdout, indent=2)"
) > openapi.json

npx openapi-typescript openapi.json -o src/shared/api/schema.d.ts
