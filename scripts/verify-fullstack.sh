#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
FRONTEND_DIR="$ROOT_DIR/project/frontend"

if ! command -v curl >/dev/null 2>&1; then
  printf 'curl is required to verify the local backend before full-stack E2E.\n' >&2
  exit 1
fi

backend_status="$(curl --noproxy '*' --silent --show-error --output /dev/null --write-out '%{http_code}' \
  http://localhost:8080/api/v1/users)" || {
  printf 'Backend is unavailable at http://localhost:8080; full-stack E2E was not run.\n' >&2
  exit 1
}

if [[ "$backend_status" != "405" ]]; then
  printf 'Expected the backend create-user route to reject GET with HTTP 405; got %s.\n' "$backend_status" >&2
  exit 1
fi

cd "$FRONTEND_DIR"
npm run test:e2e
