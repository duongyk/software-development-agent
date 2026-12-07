#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"

if [[ $# -ne 1 || ! "$1" =~ ^[A-Za-z0-9][A-Za-z0-9-]*$ ]]; then
  printf 'Usage: %s <feature-id>\n' "$0" >&2
  exit 2
fi

resolve_feature_dir() {
  local id="$1"
  local matches=()
  if [[ -d "$ROOT_DIR/features/$id" ]]; then
    printf '%s' "$ROOT_DIR/features/$id"
    return 0
  fi
  shopt -s nullglob
  matches=("$ROOT_DIR/features/$id"-*)
  shopt -u nullglob
  if [[ ${#matches[@]} -eq 1 && -d "${matches[0]}" ]]; then
    printf '%s' "${matches[0]}"
    return 0
  fi
  return 1
}

FEATURE_DIR="$(resolve_feature_dir "$1" || true)"
REQUIRED_FILES=(
  feature.md
  requirement-document/requirement-definition.md
  requirement-document/traceability.md
  basic-design/basic-design.md
  basic-design/task-list.md
  testing/test-plan.md
  testing/test-report.md
  quality-review/delivery-report.md
)

if [[ -z "$FEATURE_DIR" ]]; then
  printf 'Feature directory does not exist or is ambiguous for: %s\n' "$1" >&2
  exit 1
fi

missing=0
for file in "${REQUIRED_FILES[@]}"; do
  path="$FEATURE_DIR/$file"
  if [[ ! -s "$path" ]]; then
    printf 'Missing or empty required document: %s\n' "$path" >&2
    missing=1
  fi
done

if [[ ! -d "$FEATURE_DIR/evidence" ]]; then
  printf 'Missing evidence directory: %s/evidence\n' "$FEATURE_DIR" >&2
  missing=1
fi

if [[ "$missing" -ne 0 ]]; then
  exit 1
fi

printf 'All required documents exist and are non-empty for %s.\n' "$1"
