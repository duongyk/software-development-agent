#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
FRONTEND_DIR="$ROOT_DIR/project/frontend"

if [[ ! -s "$FRONTEND_DIR/package-lock.json" ]]; then
  printf 'Frontend package-lock.json is missing or empty.\n' >&2
  exit 1
fi

cd "$FRONTEND_DIR"
npm ci
npm run type-check
npm run lint
npm run format:check
npm run test:unit
npm run build
