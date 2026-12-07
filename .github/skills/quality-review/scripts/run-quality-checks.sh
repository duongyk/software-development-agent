#!/usr/bin/env bash
set -u

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../../.." && pwd)"

if [[ $# -ne 1 || ! "$1" =~ ^[A-Za-z0-9][A-Za-z0-9-]*$ ]]; then
  printf 'Usage: %s <feature-id>\n' "$0" >&2
  exit 2
fi

FEATURE_ID="$1"
failures=0

run_check() {
  local name="$1"
  shift
  printf '\n== %s ==\n' "$name"
  if "$@"; then
    printf 'PASS: %s\n' "$name"
  else
    local status=$?
    printf 'FAIL (exit %s): %s\n' "$status" "$name"
    failures=$((failures + 1))
  fi
}

cd "$ROOT_DIR"
run_check 'Required documents' bash scripts/verify-documents.sh "$FEATURE_ID"
run_check 'Backend build' bash scripts/verify-backend.sh build
run_check 'Backend tests' bash scripts/verify-backend.sh test
run_check 'Frontend checks' bash scripts/verify-frontend.sh
run_check 'Traceability' bash scripts/verify-traceability.sh "$FEATURE_ID"

if [[ "${RUN_NPM_AUDIT:-0}" == "1" ]]; then
  run_check 'Dependency audit' bash -c 'cd project/frontend && npm audit --audit-level=moderate'
else
  printf '\nNOT EXECUTED: Dependency audit (requires explicit approval for the package-registry request under tool-policy.md; set RUN_NPM_AUDIT=1 after approval).\n'
  failures=$((failures + 1))
fi

if [[ "${RUN_E2E:-0}" == "1" ]]; then
  run_check 'Full-stack E2E' bash scripts/verify-fullstack.sh
else
  printf '\nNOT EXECUTED: Full-stack E2E (set RUN_E2E=1 only when the real local backend, PostgreSQL, and browser are ready).\n'
  failures=$((failures + 1))
fi

printf '\nManual mandatory gates still require review: requirement quality, design consistency, security, no-secret inspection, and delivery status.\n'
if [[ "$failures" -ne 0 ]]; then
  printf 'Quality checks have %s failed or unexecuted automated gate(s).\n' "$failures" >&2
  exit 1
fi

printf 'All automated checks in this runner passed. Manual gates remain to be evaluated.\n'