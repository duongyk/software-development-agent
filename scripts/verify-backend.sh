#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND_DIR="$ROOT_DIR/project/backend"

if [[ ! -x "$BACKEND_DIR/gradlew" ]]; then
  printf 'Gradle Wrapper is missing or not executable: %s\n' "$BACKEND_DIR/gradlew" >&2
  exit 1
fi

cd "$BACKEND_DIR"
./gradlew clean build
./gradlew clean test
