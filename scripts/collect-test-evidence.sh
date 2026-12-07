#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"

if [[ $# -ne 1 || ! "$1" =~ ^[A-Za-z0-9][A-Za-z0-9-]*$ ]]; then
  printf 'Usage: %s <feature-id>\n' "$0" >&2
  exit 2
fi

FEATURE_DIR="$ROOT_DIR/features/$1"
PROJECT_DIR="$ROOT_DIR/project/backend"
if [[ ! -d "$FEATURE_DIR" || ! -x "$PROJECT_DIR/gradlew" ]]; then
  printf 'Feature directory or executable Gradle Wrapper is missing.\n' >&2
  exit 1
fi

EVIDENCE_DIR="$FEATURE_DIR/evidence"
mkdir -p "$EVIDENCE_DIR"
STAMP="$(date -u '+%Y%m%dT%H%M%SZ')"
LOG_FILE="$EVIDENCE_DIR/gradle-test-$STAMP.log"
EXIT_FILE="$EVIDENCE_DIR/gradle-test-$STAMP.exit-code"

set +e
(cd "$PROJECT_DIR" && ./gradlew clean test) 2>&1 | tee "$LOG_FILE"
test_status="${PIPESTATUS[0]}"
set -e

printf '%s\n' "$test_status" > "$EXIT_FILE"
printf 'Gradle exit code %s recorded in %s\n' "$test_status" "$EXIT_FILE"
exit "$test_status"
