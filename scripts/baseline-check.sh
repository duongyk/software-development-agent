#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
PROJECT_DIR="$ROOT_DIR/project/backend"
MODE="${1:-build}"

if [[ "$MODE" != "build" && "$MODE" != "test" ]]; then
  printf 'Usage: %s [build|test]\n' "$0" >&2
  exit 2
fi

if ! command -v java >/dev/null 2>&1; then
  printf 'Java 21 or newer is required but java was not found on PATH.\n' >&2
  exit 1
fi

JAVA_VERSION_OUTPUT="$(java -version 2>&1)"
JAVA_MAJOR="$(printf '%s\n' "$JAVA_VERSION_OUTPUT" | sed -nE '1s/.*version "([0-9]+).*/\1/p')"
if [[ -z "$JAVA_MAJOR" || "$JAVA_MAJOR" -lt 21 ]]; then
  printf 'Java 21 or newer is required. Detected: %s\n' "${JAVA_VERSION_OUTPUT%%$'\n'*}" >&2
  exit 1
fi

if [[ ! -x "$PROJECT_DIR/gradlew" ]]; then
  printf 'Gradle Wrapper is missing or not executable: %s\n' "$PROJECT_DIR/gradlew" >&2
  exit 1
fi

cd "$PROJECT_DIR"
if [[ "$MODE" == "test" ]]; then
  ./gradlew clean test
else
  ./gradlew clean build
fi
