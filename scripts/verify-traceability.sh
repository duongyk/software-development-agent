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
if [[ -z "$FEATURE_DIR" ]]; then
  printf 'Feature directory does not exist or is ambiguous for: %s\n' "$1" >&2
  exit 1
fi

TRACE_FILE="$FEATURE_DIR/requirement-document/traceability.md"
if [[ ! -s "$TRACE_FILE" ]]; then
  printf 'Traceability file is missing or empty: %s\n' "$TRACE_FILE" >&2
  exit 1
fi

for pattern in 'FR-[0-9]{3}' 'TASK-[0-9]{3}' 'TC-[0-9]{3}'; do
  if ! grep -Eq "$pattern" "$TRACE_FILE"; then
    printf 'Traceability file has no identifiers matching %s.\n' "$pattern" >&2
    exit 1
  fi
done

if grep -Eiq '(^|[^[:alnum:]_])(TBD|TODO|<[^>]+>)([^[:alnum:]_]|$)' "$TRACE_FILE"; then
  printf 'Traceability file contains an unresolved placeholder.\n' >&2
  exit 1
fi

if ! awk -F'|' '
  /^[|][[:space:]]*FR-[0-9][0-9][0-9][[:space:]]*[|]/ {
    requirement = $2
    gsub(/^[[:space:]]+|[[:space:]]+$/, "", requirement)
    test_links = $8 " " $9 " " $10
    result = tolower($11)
    if ($4 !~ /[^[:space:]]/ || $5 !~ /TASK-[0-9][0-9][0-9]/ ||
        ($6 !~ /project\/(backend|frontend)\// &&
         $7 !~ /project\/(backend|frontend)\//) ||
        test_links !~ /TC-[0-9][0-9][0-9]/ ||
        result !~ /(pass|fail|blocked|not executed)/) {
      print "Incomplete requirement traceability row: " $0 > "/dev/stderr"
      invalid = 1
    }
    found = 1
  }
  END { if (!found || invalid) exit 1 }
' "$TRACE_FILE"; then
  printf 'Each functional requirement must map to design, task, source, test cases, and an actual or explicitly unexecuted result.\n' >&2
  exit 1
fi

printf 'Traceability identifiers and requirement links are complete for %s.\n' "$1"
