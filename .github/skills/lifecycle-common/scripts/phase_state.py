#!/usr/bin/env python3
"""Resolve features and manage phase state without third-party dependencies.

The state/schema files use JSON-compatible YAML 1.2 so Python's standard-library
JSON parser can read and write them deterministically without PyYAML.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable


ROOT = Path(__file__).resolve().parents[4]
SCHEMA_PATH = ROOT / ".github" / "agent-config" / "state-schema.yaml"
HASH_PATTERN = re.compile(r"^[0-9a-f]{64}$")
IGNORED_DIRECTORIES = {
    ".git",
    ".gradle",
    ".venv",
    "__pycache__",
    "build",
    "coverage",
    "dist",
    "node_modules",
    "target",
}


class StateError(Exception):
    """A safe, user-actionable lifecycle-state error."""


def timestamp() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace(
        "+00:00", "Z"
    )


def is_iso_timestamp(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    return parsed.tzinfo is not None


def _read_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        raise StateError(f"Required file is missing: {path}") from error
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise StateError(f"Cannot read valid JSON-compatible YAML: {path}") from error


class LifecycleState:
    """Lifecycle operations for one repository root."""

    def __init__(
        self,
        root: Path | str = ROOT,
        schema_path: Path | str | None = None,
        schema: dict[str, Any] | None = None,
    ) -> None:
        self.root = Path(root).resolve()
        self.schema_path = Path(schema_path or self.root / SCHEMA_PATH.relative_to(ROOT))
        self.schema = schema if schema is not None else _read_json(self.schema_path)
        self._validate_schema()

    def _validate_schema(self) -> None:
        phases = self.schema.get("phases")
        order = self.schema.get("phaseOrder")
        if not isinstance(phases, dict) or not isinstance(order, list):
            raise StateError("State schema must define phaseOrder and phases.")
        if len(order) != len(set(order)) or set(order) != set(phases):
            raise StateError("State schema phaseOrder must list every phase exactly once.")
        allowed_statuses = self.schema.get("phaseStatuses")
        allowed_modes = self.schema.get("executionModes")
        if not isinstance(allowed_statuses, list) or not isinstance(allowed_modes, list):
            raise StateError("State schema must define phaseStatuses and executionModes.")
        for phase in order:
            definition = phases[phase]
            dependencies = definition.get("dependsOn")
            if not isinstance(dependencies, list) or any(
                dependency not in phases for dependency in dependencies
            ):
                raise StateError(f"Invalid dependencies for phase '{phase}'.")
            phase_index = order.index(phase)
            if any(order.index(dependency) >= phase_index for dependency in dependencies):
                raise StateError(f"Phase order is not topological for '{phase}'.")
            for kind in ("inputs", "outputs"):
                if not isinstance(definition.get(kind), list):
                    raise StateError(f"Phase '{phase}' must define {kind}.")
            output_keys = {
                self._artifact_key(spec) for spec in definition["outputs"]
            }
            for rule in definition.get("outputImpactRules", []):
                if rule.get("artifact") not in output_keys:
                    raise StateError(
                        f"Invalid output-impact artifact for phase '{phase}'."
                    )
                if not isinstance(rule.get("downstream"), list) or any(
                    target not in phases for target in rule["downstream"]
                ):
                    raise StateError(f"Invalid output-impact target for phase '{phase}'.")

    @property
    def phase_order(self) -> list[str]:
        return self.schema["phaseOrder"]

    @property
    def phases(self) -> dict[str, dict[str, Any]]:
        return self.schema["phases"]

    @property
    def phase_statuses(self) -> list[str]:
        return self.schema["phaseStatuses"]

    @property
    def execution_modes(self) -> list[str]:
        return self.schema["executionModes"]

    def resolve_feature(self, feature_id: str) -> Path:
        pattern = re.compile(self.schema["featureIdPattern"])
        if not pattern.fullmatch(feature_id):
            raise StateError(f"Invalid feature ID: {feature_id}")
        feature_root = (self.root / self.schema["featureRoot"]).resolve()
        try:
            feature_root.relative_to(self.root)
        except ValueError as error:
            raise StateError("Configured feature root resolves outside the repository.") from error
        if not feature_root.is_dir():
            raise StateError(f"Feature root is missing: {self.schema['featureRoot']}")
        matches = sorted(
            candidate
            for candidate in feature_root.iterdir()
            if candidate.is_dir() and not candidate.is_symlink()
            and (
                candidate.name == feature_id
                or candidate.name.startswith(f"{feature_id}-")
            )
        )
        if not matches:
            raise StateError(f"No feature directory found for ID '{feature_id}'.")
        if len(matches) > 1:
            names = ", ".join(candidate.name for candidate in matches)
            raise StateError(
                f"Feature ID '{feature_id}' is ambiguous; matching directories: {names}"
            )
        return matches[0]

    def _state_path(self, feature_dir: Path) -> Path:
        return feature_dir / self.schema["stateFile"]

    def _safe_artifact_path(self, feature_dir: Path, spec: dict[str, Any]) -> Path:
        scope = spec.get("scope")
        relative = Path(spec.get("path", ""))
        if scope not in {"root", "feature"} or not relative.parts:
            raise StateError(f"Invalid artifact definition: {spec}")
        if relative.is_absolute() or ".." in relative.parts:
            raise StateError(f"Artifact path escapes its allowed scope: {spec}")
        base = self.root if scope == "root" else feature_dir
        path = (base / relative).resolve()
        try:
            path.relative_to(base.resolve())
        except ValueError as error:
            raise StateError(f"Artifact path escapes its allowed scope: {spec}") from error
        return path

    @staticmethod
    def _artifact_key(spec: dict[str, Any]) -> str:
        key = f"{spec['scope']}:{Path(spec['path']).as_posix()}"
        if spec.get("section"):
            key += f"#{spec['section'].lstrip('#').strip()}"
        elif spec.get("selector"):
            key += f"#selector:{spec['selector']}"
        return key

    @staticmethod
    def _markdown_section(content: str, heading: str) -> str | None:
        lines = content.splitlines(keepends=True)
        heading_level = len(heading) - len(heading.lstrip("#"))
        starts = [
            index
            for index, line in enumerate(lines)
            if line.rstrip("\r\n") == heading
        ]
        if not starts:
            return None
        sections: list[str] = []
        for start in starts:
            end = len(lines)
            for index in range(start + 1, len(lines)):
                match = re.match(r"^(#{1,6})\s+", lines[index])
                if match and len(match.group(1)) <= heading_level:
                    end = index
                    break
            sections.append("".join(lines[start:end]))
        return "\n---\n".join(sections)

    @staticmethod
    def _markdown_without_sections(content: str, excluded_headings: list[str]) -> str:
        lines = content.splitlines(keepends=True)
        excluded = set(excluded_headings)
        ranges: list[tuple[int, int]] = []
        for start, line in enumerate(lines):
            if line.rstrip("\r\n") not in excluded:
                continue
            level = len(line) - len(line.lstrip("#"))
            end = len(lines)
            for index in range(start + 1, len(lines)):
                match = re.match(r"^(#{1,6})\s+", lines[index])
                if match and len(match.group(1)) <= level:
                    end = index
                    break
            ranges.append((start, end))
        removed: set[int] = set()
        for start, end in ranges:
            removed.update(range(start, end))
        return "".join(line for index, line in enumerate(lines) if index not in removed)

    @staticmethod
    def _directory_files(directory: Path) -> list[Path]:
        files: list[Path] = []
        for current, directory_names, file_names in os.walk(directory, followlinks=False):
            directory_names[:] = sorted(
                name for name in directory_names if name not in IGNORED_DIRECTORIES
            )
            current_path = Path(current)
            for file_name in sorted(file_names):
                path = current_path / file_name
                if path.is_file() and not path.is_symlink() and file_name != ".DS_Store":
                    files.append(path)
        return sorted(files)

    def _fingerprint(self, feature_dir: Path, spec: dict[str, Any]) -> str | None:
        path = self._safe_artifact_path(feature_dir, spec)
        if spec.get("selector") == "other-sections":
            if not path.is_file():
                return None
            try:
                content = path.read_text(encoding="utf-8")
            except (OSError, UnicodeError):
                return None
            remainder = self._markdown_without_sections(
                content, spec.get("excludeSections", [])
            )
            return hashlib.sha256(remainder.encode("utf-8")).hexdigest()
        if spec.get("section"):
            if not path.is_file():
                return None
            try:
                content = path.read_text(encoding="utf-8")
            except (OSError, UnicodeError):
                return None
            section = self._markdown_section(content, spec["section"])
            return hashlib.sha256(section.encode("utf-8")).hexdigest() if section else None
        if path.is_file():
            try:
                return hashlib.sha256(path.read_bytes()).hexdigest()
            except OSError:
                return None
        if path.is_dir():
            digest = hashlib.sha256()
            for file_path in self._directory_files(path):
                relative = file_path.relative_to(path).as_posix().encode("utf-8")
                try:
                    file_digest = hashlib.sha256(file_path.read_bytes()).hexdigest()
                except OSError:
                    return None
                digest.update(len(relative).to_bytes(8, "big"))
                digest.update(relative)
                digest.update(file_digest.encode("ascii"))
            return digest.hexdigest()
        return None

    def fingerprints(
        self, feature_dir: Path, specs: Iterable[dict[str, Any]]
    ) -> tuple[list[dict[str, str]], list[str]]:
        fingerprints: list[dict[str, str]] = []
        missing: list[str] = []
        for spec in specs:
            key = self._artifact_key(spec)
            value = self._fingerprint(feature_dir, spec)
            if value is None:
                if not spec.get("optional", False):
                    missing.append(key)
            else:
                fingerprints.append({"path": key, "sha256": value})
        return fingerprints, missing

    @staticmethod
    def _fingerprint_map(entries: list[dict[str, str]]) -> dict[str, str]:
        return {entry["path"]: entry["sha256"] for entry in entries}

    def _new_phase_record(self, feature_dir: Path, phase: str) -> dict[str, Any]:
        definition = self.phases[phase]
        inputs, _ = self.fingerprints(feature_dir, definition["inputs"])
        outputs, _ = self.fingerprints(feature_dir, definition["outputs"])
        return {
            "status": "pending",
            "executionMode": None,
            "dependsOn": list(definition["dependsOn"]),
            "inputFiles": inputs,
            "outputFiles": outputs,
            "startedAt": None,
            "completedAt": None,
            "validation": {"status": "not_executed", "checks": []},
            "notes": [],
            "blockers": [],
        }

    def new_state(
        self, feature_id: str, feature_dir: Path, migrated: bool = False
    ) -> dict[str, Any]:
        phase_records = {
            phase: self._new_phase_record(feature_dir, phase) for phase in self.phase_order
        }
        migration_notes = (
            [
                "Existing artifacts were fingerprinted for comparison only; no phase "
                "completion or validation result was inferred."
            ]
            if migrated
            else []
        )
        return {
            "schemaVersion": self.schema["schemaVersion"],
            "feature": {"id": feature_id, "directory": feature_dir.name},
            "workflow": {
                "status": "pending",
                "currentPhase": self.phase_order[0],
                "lastUpdatedAt": timestamp(),
            },
            "phases": phase_records,
            "migration": {
                "migrated": migrated,
                "source": "existing repository artifacts" if migrated else "new state",
                "notes": migration_notes,
            },
        }

    def validate_state(self, state: Any, feature_id: str, feature_dir: Path) -> None:
        if not isinstance(state, dict):
            raise StateError("State file must contain a mapping/object.")
        required_top = self.schema["stateRecord"]["requiredTopLevel"]
        missing = [field for field in required_top if field not in state]
        if missing:
            raise StateError(f"State file is missing required fields: {', '.join(missing)}")
        if state["schemaVersion"] != self.schema["schemaVersion"]:
            raise StateError(
                f"Unsupported state schemaVersion: {state['schemaVersion']!r}."
            )
        feature = state["feature"]
        if (
            not isinstance(feature, dict)
            or feature.get("id") != feature_id
            or feature.get("directory") != feature_dir.name
        ):
            raise StateError("State feature identity does not match the resolved directory.")
        workflow = state["workflow"]
        allowed_workflow = self.schema["workflowStatuses"]
        if (
            not isinstance(workflow, dict)
            or workflow.get("status") not in allowed_workflow
            or workflow.get("currentPhase") not in self.phase_order + [None]
            or not is_iso_timestamp(workflow.get("lastUpdatedAt"))
        ):
            raise StateError("State workflow record is invalid.")
        migration = state["migration"]
        if (
            not isinstance(migration, dict)
            or not isinstance(migration.get("migrated"), bool)
            or not isinstance(migration.get("source"), str)
            or not isinstance(migration.get("notes"), list)
            or any(not isinstance(note, str) for note in migration["notes"])
        ):
            raise StateError("State migration record is invalid.")
        phases = state["phases"]
        if not isinstance(phases, dict) or set(phases) != set(self.phase_order):
            raise StateError("State phases must contain every configured phase exactly once.")
        phase_fields = self.schema["stateRecord"]["phaseFields"]
        for phase in self.phase_order:
            record = phases[phase]
            if not isinstance(record, dict):
                raise StateError(f"State entry for '{phase}' must be an object.")
            missing_phase = [field for field in phase_fields if field not in record]
            if missing_phase:
                raise StateError(
                    f"State entry for '{phase}' is missing: {', '.join(missing_phase)}"
                )
            if record["status"] not in self.phase_statuses:
                raise StateError(f"Invalid status for phase '{phase}'.")
            mode = record["executionMode"]
            if mode is not None and mode not in self.execution_modes:
                raise StateError(f"Invalid execution mode for phase '{phase}'.")
            if record["dependsOn"] != self.phases[phase]["dependsOn"]:
                raise StateError(f"Dependencies in state do not match schema for '{phase}'.")
            for field in ("startedAt", "completedAt"):
                if record[field] is not None and not is_iso_timestamp(record[field]):
                    raise StateError(f"{field} for phase '{phase}' must be a timestamp or null.")
            for field in ("inputFiles", "outputFiles"):
                entries = record[field]
                if not isinstance(entries, list):
                    raise StateError(f"{field} for phase '{phase}' must be a list.")
                allowed_paths = {
                    self._artifact_key(spec)
                    for spec in self.phases[phase][
                        "inputs" if field == "inputFiles" else "outputs"
                    ]
                }
                seen_paths: set[str] = set()
                for entry in entries:
                    if (
                        not isinstance(entry, dict)
                        or not isinstance(entry.get("path"), str)
                        or not isinstance(entry.get("sha256"), str)
                        or not HASH_PATTERN.fullmatch(entry["sha256"])
                        or entry["path"] not in allowed_paths
                        or entry["path"] in seen_paths
                    ):
                        raise StateError(f"Invalid {field} fingerprint for phase '{phase}'.")
                    seen_paths.add(entry["path"])
            validation = record["validation"]
            if (
                not isinstance(validation, dict)
                or validation.get("status") not in self.schema["validationStatuses"]
                or not isinstance(validation.get("checks"), list)
            ):
                raise StateError(f"Invalid validation record for phase '{phase}'.")
            for check in validation["checks"]:
                if (
                    not isinstance(check, dict)
                    or not isinstance(check.get("id"), str)
                    or check.get("status") not in self.schema["validationStatuses"]
                ):
                    raise StateError(f"Invalid validation check for phase '{phase}'.")
            if not isinstance(record["notes"], list) or any(
                not isinstance(note, str) for note in record["notes"]
            ):
                raise StateError(f"Notes for phase '{phase}' must be strings.")
            if not isinstance(record["blockers"], list):
                raise StateError(f"Blockers for phase '{phase}' must be a list.")
            for blocker in record["blockers"]:
                if (
                    not isinstance(blocker, dict)
                    or not isinstance(blocker.get("reason"), str)
                    or not isinstance(blocker.get("affected"), str)
                    or not isinstance(blocker.get("requiredAction"), str)
                ):
                    raise StateError(f"Invalid blocker record for phase '{phase}'.")
            if (
                record["status"] == "completed"
                and (
                    record["completedAt"] is None
                    or record["validation"]["status"] != "passed"
                    or not record["outputFiles"]
                )
            ):
                raise StateError(f"Completed phase '{phase}' must have passed validation and timestamp.")
            if record["status"] == "completed":
                for field, spec_name in (
                    ("inputFiles", "inputs"),
                    ("outputFiles", "outputs"),
                ):
                    required_paths = {
                        self._artifact_key(spec)
                        for spec in self.phases[phase][spec_name]
                        if not spec.get("optional", False)
                    }
                    recorded_paths = {
                        entry["path"] for entry in record[field]
                    }
                    if not required_paths.issubset(recorded_paths):
                        raise StateError(
                            f"Completed phase '{phase}' lacks required {field} fingerprints."
                        )

    def load_state(
        self, feature_id: str, feature_dir: Path, allow_missing: bool = False
    ) -> dict[str, Any] | None:
        path = self._state_path(feature_dir)
        if path.is_symlink():
            raise StateError(f"Refusing to read symlinked state file: {path}")
        if not path.exists():
            if allow_missing:
                return None
            raise StateError(f"Feature state has not been initialized: {path}")
        state = _read_json(path)
        self.validate_state(state, feature_id, feature_dir)
        return state

    def write_state(self, feature_dir: Path, state: dict[str, Any]) -> None:
        self.validate_state(state, state["feature"]["id"], feature_dir)
        path = self._state_path(feature_dir)
        if path.is_symlink():
            raise StateError(f"Refusing to replace symlinked state file: {path}")
        temporary_path: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                newline="\n",
                dir=feature_dir,
                prefix=f".{path.name}.",
                suffix=".tmp",
                delete=False,
            ) as temporary:
                temporary_path = Path(temporary.name)
                json.dump(state, temporary, ensure_ascii=False, indent=2, sort_keys=False)
                temporary.write("\n")
                temporary.flush()
                os.fsync(temporary.fileno())
            os.replace(temporary_path, path)
            temporary_path = None
            try:
                directory_fd = os.open(feature_dir, os.O_RDONLY)
                try:
                    os.fsync(directory_fd)
                finally:
                    os.close(directory_fd)
            except OSError:
                # Directory fsync is not available on every supported filesystem.
                pass
        except OSError as error:
            raise StateError(f"Could not safely write state file: {path}") from error
        finally:
            if temporary_path is not None:
                try:
                    temporary_path.unlink(missing_ok=True)
                except OSError:
                    pass

    def initialize(
        self, feature_id: str, migrated: bool = False, dry_run: bool = False
    ) -> tuple[Path, str]:
        feature_dir = self.resolve_feature(feature_id)
        existing = self.load_state(feature_id, feature_dir, allow_missing=True)
        if existing is not None:
            return feature_dir, "State already exists; no changes made."
        state = self.new_state(feature_id, feature_dir, migrated=migrated)
        if dry_run:
            return feature_dir, "DRY RUN: state would be initialized; no files changed."
        self.write_state(feature_dir, state)
        return feature_dir, "Initialized state conservatively; no phase was marked completed."

    def refresh_pending_observations(self, feature_id: str) -> tuple[Path, int]:
        """Refresh fingerprints only for phases that have never been started."""
        feature_dir = self.resolve_feature(feature_id)
        state = self.load_state(feature_id, feature_dir)
        refreshed = 0
        for phase in self.phase_order:
            record = state["phases"][phase]
            if (
                record["status"] != "pending"
                or record["startedAt"] is not None
                or record["validation"]["status"] != "not_executed"
            ):
                continue
            inputs, _ = self.fingerprints(feature_dir, self.phases[phase]["inputs"])
            outputs, _ = self.fingerprints(feature_dir, self.phases[phase]["outputs"])
            if record["inputFiles"] != inputs or record["outputFiles"] != outputs:
                record["inputFiles"] = inputs
                record["outputFiles"] = outputs
                refreshed += 1
        if refreshed:
            note = (
                "Fingerprint observations refreshed for never-started pending phases; "
                "no validation or completion was inferred."
            )
            if note not in state["migration"]["notes"]:
                state["migration"]["notes"].append(note)
            self._refresh_workflow(state)
            self.write_state(feature_dir, state)
        return feature_dir, refreshed

    def _phase_record(
        self, state: dict[str, Any] | None, phase: str
    ) -> dict[str, Any] | None:
        return state["phases"].get(phase) if state else None

    def _compare_fingerprints(
        self,
        feature_dir: Path,
        phase: str,
        state_record: dict[str, Any] | None,
        kind: str,
    ) -> dict[str, Any]:
        specs = self.phases[phase]["inputs" if kind == "input" else "outputs"]
        current, missing = self.fingerprints(feature_dir, specs)
        previous = state_record.get(
            "inputFiles" if kind == "input" else "outputFiles", []
        ) if state_record else []
        previous_map = self._fingerprint_map(previous)
        current_map = self._fingerprint_map(current)
        changed = current_map != previous_map
        return {
            "changed": changed,
            "known": state_record is not None,
            "missing": missing,
            "current": current,
            "previous": previous,
            "currentMap": current_map,
            "previousMap": previous_map,
        }

    def _dependency_issues(
        self,
        feature_dir: Path,
        state: dict[str, Any] | None,
        phase: str,
        seen: set[str] | None = None,
    ) -> list[str]:
        visited = set(seen or ())
        if phase in visited:
            return [f"Dependency cycle detected at '{phase}'."]
        visited.add(phase)
        issues: list[str] = []
        for dependency in self.phases[phase]["dependsOn"]:
            record = self._phase_record(state, dependency)
            if not record or record["status"] != "completed":
                record_status = record["status"] if record else "pending"
                status = record_status
                issues.append(
                    f"Prerequisite '{dependency}' is {status}, not completed."
                )
                continue
            if record["validation"]["status"] != "passed":
                issues.append(f"Prerequisite '{dependency}' validation did not pass.")
                continue
            input_result = self._compare_fingerprints(
                feature_dir, dependency, record, "input"
            )
            output_result = self._compare_fingerprints(
                feature_dir, dependency, record, "output"
            )
            if input_result["changed"]:
                issues.append(f"Prerequisite '{dependency}' has changed inputs.")
            if output_result["changed"] or output_result["missing"]:
                issues.append(f"Prerequisite '{dependency}' output is stale or missing.")
            if record["status"] == "completed":
                issues.extend(
                    self._dependency_issues(feature_dir, state, dependency, visited)
                )
        return list(dict.fromkeys(issues))

    def inspect_phase(
        self,
        feature_id: str,
        phase: str,
        force: bool = False,
        execution_mode: str | None = None,
    ) -> dict[str, Any]:
        if phase not in self.phases:
            raise StateError(f"Unknown phase '{phase}'.")
        feature_dir = self.resolve_feature(feature_id)
        state = self.load_state(feature_id, feature_dir, allow_missing=True)
        record = self._phase_record(state, phase)
        input_result = self._compare_fingerprints(feature_dir, phase, record, "input")
        output_result = self._compare_fingerprints(feature_dir, phase, record, "output")
        blockers = self._dependency_issues(feature_dir, state, phase)
        blockers.extend(
            f"Required input is missing: {path}" for path in input_result["missing"]
        )
        blockers = list(dict.fromkeys(blockers))
        blocker_details = [
            {
                "reason": blocker,
                "affected": phase,
                "requiredAction": self._unblock_action(blocker),
            }
            for blocker in blockers
        ]
        existing_outputs = bool(output_result["current"])
        record_status = record["status"] if record else "pending"
        status = record_status
        if blockers:
            status = "blocked"
        elif record and record["status"] == "completed" and (
            input_result["changed"]
            or output_result["changed"]
            or output_result["missing"]
        ):
            status = "needs_update"

        if force:
            inferred_mode = "forced"
        elif record is None or record_status in {"pending", "skipped"}:
            inferred_mode = "initial"
        elif status == "completed" and not output_result["current"]:
            inferred_mode = "initial"
        elif blockers:
            inferred_mode = "update" if existing_outputs else "initial"
        elif (
            record_status == "completed"
            and record["validation"]["status"] == "passed"
            and not input_result["changed"]
            and not output_result["changed"]
            and not output_result["missing"]
        ):
            inferred_mode = "review"
        elif record_status in {"failed", "in_progress", "needs_update", "blocked"}:
            inferred_mode = "update" if existing_outputs else "initial"
        else:
            inferred_mode = "update" if existing_outputs else "initial"

        requested_mode = execution_mode
        if requested_mode is not None and requested_mode not in self.execution_modes:
            raise StateError(f"Unsupported execution mode '{requested_mode}'.")
        mode = requested_mode or inferred_mode
        if mode in {"review_only", "dry_run"}:
            pass
        elif mode == "forced":
            pass
        elif requested_mode is not None and requested_mode != inferred_mode:
            raise StateError(
                f"Requested mode '{requested_mode}' conflicts with detected mode "
                f"'{inferred_mode}'. Use --mode forced only when forcing re-evaluation."
            )
        return {
            "featureId": feature_id,
            "directory": feature_dir,
            "phase": phase,
            "status": status,
            "mode": mode,
            "detectedMode": inferred_mode,
            "inputsChanged": input_result["changed"],
            "outputsChanged": output_result["changed"],
            "inputsKnown": input_result["known"],
            "outputsKnown": output_result["known"],
            "missingInputs": input_result["missing"],
            "missingOutputs": output_result["missing"],
            "inputs": input_result["current"],
            "outputs": output_result["current"],
            "validation": (
                record["validation"] if record else {"status": "not_executed", "checks": []}
            ),
            "blockers": blockers,
            "blockerDetails": blocker_details,
            "dependsOn": self.phases[phase]["dependsOn"],
            "downstream": self.downstream_phases(phase),
            "stateExists": state is not None,
        }

    def downstream_phases(self, phase: str) -> list[str]:
        affected: list[str] = []
        frontier = [phase]
        seen = {phase}
        while frontier:
            parent = frontier.pop(0)
            for candidate in self.phase_order:
                if (
                    parent in self.phases[candidate]["dependsOn"]
                    and candidate not in seen
                ):
                    seen.add(candidate)
                    affected.append(candidate)
                    frontier.append(candidate)
        return affected

    def _invalidation_targets(
        self, phase: str, changed_output_keys: set[str]
    ) -> list[str]:
        definition = self.phases[phase]
        rules = definition.get("outputImpactRules", [])
        if not rules or not changed_output_keys:
            return self.downstream_phases(phase)

        rule_map = {rule["artifact"]: rule["downstream"] for rule in rules}
        section_keys = {
            self._artifact_key(spec)
            for spec in definition["outputs"]
            if spec.get("section")
        }
        selector_keys = {
            self._artifact_key(spec)
            for spec in definition["outputs"]
            if spec.get("selector")
        }
        whole_artifact_keys = {
            self._artifact_key(spec)
            for spec in definition["outputs"]
            if not spec.get("section")
        }
        changed_sections = changed_output_keys.intersection(section_keys)
        unmatched_sections = changed_sections.difference(rule_map)
        unexpected = changed_output_keys.difference(
            section_keys.union(whole_artifact_keys).union(selector_keys)
        )
        if (
            not changed_sections
            or unmatched_sections
            or unexpected
            or changed_output_keys.intersection(selector_keys)
        ):
            return self.downstream_phases(phase)

        targets: list[str] = []
        for artifact in sorted(changed_sections):
            for target in rule_map[artifact]:
                if target not in targets:
                    targets.append(target)
                for descendant in self.downstream_phases(target):
                    if descendant not in targets:
                        targets.append(descendant)
        return [candidate for candidate in self.phase_order if candidate in targets]

    def _append_note(self, record: dict[str, Any], note: str) -> None:
        if note not in record["notes"]:
            record["notes"].append(note)

    def _refresh_workflow(self, state: dict[str, Any]) -> None:
        current = None
        for phase in self.phase_order:
            record = state["phases"][phase]
            if record["status"] != "completed":
                current = phase
                break
        state["workflow"]["currentPhase"] = current
        if current is None:
            workflow_status = "completed"
        else:
            status = state["phases"][current]["status"]
            if status == "blocked":
                workflow_status = "blocked"
            elif status == "failed":
                workflow_status = "failed"
            elif all(
                state["phases"][candidate]["status"]
                in {"pending", "blocked", "skipped"}
                and state["phases"][candidate]["startedAt"] is None
                for candidate in self.phase_order
            ):
                workflow_status = "pending"
            else:
                workflow_status = "in_progress"
        state["workflow"]["status"] = workflow_status
        state["workflow"]["lastUpdatedAt"] = timestamp()

    def _new_if_missing(
        self, feature_id: str, feature_dir: Path
    ) -> dict[str, Any]:
        state = self.load_state(feature_id, feature_dir, allow_missing=True)
        return state if state is not None else self.new_state(feature_id, feature_dir)

    def start(
        self,
        feature_id: str,
        phase: str,
        mode: str | None = None,
        dry_run: bool = False,
        review_only: bool = False,
        confirm_unblocked: bool = False,
    ) -> tuple[dict[str, Any], bool]:
        feature_dir = self.resolve_feature(feature_id)
        state = self._new_if_missing(feature_id, feature_dir)
        if phase not in self.phases:
            raise StateError(f"Unknown phase '{phase}'.")
        selected_mode = "dry_run" if dry_run else "review_only" if review_only else mode
        inspection = self.inspect_phase(
            feature_id, phase, execution_mode=selected_mode
        )
        previous_blockers = state["phases"][phase]["blockers"]
        requires_confirmation = (
            state["phases"][phase]["status"] == "blocked"
            and bool(previous_blockers)
            and not inspection["blockers"]
            and not confirm_unblocked
        )
        if requires_confirmation:
            for previous in previous_blockers:
                reason = (
                    "Previously recorded blocker needs explicit resolution confirmation: "
                    + previous["reason"]
                )
                inspection["blockers"].append(reason)
                inspection["blockerDetails"].append(
                    {
                        "reason": reason,
                        "affected": phase,
                        "requiredAction": (
                            "Verify the recorded condition is resolved, then retry with "
                            "--confirm-unblocked."
                        ),
                    }
                )
        if inspection["blockers"]:
            if dry_run or review_only or selected_mode in {"dry_run", "review_only"}:
                return inspection, False
            if requires_confirmation:
                return inspection, False
            record = state["phases"][phase]
            record["status"] = "blocked"
            record["executionMode"] = inspection["mode"]
            record["blockers"] = [
                {
                    "reason": blocker,
                    "affected": phase,
                    "requiredAction": self._unblock_action(blocker),
                }
                for blocker in inspection["blockers"]
            ]
            self._refresh_workflow(state)
            self.write_state(feature_dir, state)
            return inspection, False
        if dry_run or review_only or selected_mode in {"dry_run", "review_only"}:
            return inspection, True

        record = state["phases"][phase]
        record["status"] = "in_progress"
        record["executionMode"] = inspection["mode"]
        record["startedAt"] = timestamp()
        record["completedAt"] = None
        record["inputFiles"] = inspection["inputs"]
        record["blockers"] = []
        record["validation"] = {"status": "not_executed", "checks": []}
        self._refresh_workflow(state)
        state["workflow"]["currentPhase"] = phase
        self.write_state(feature_dir, state)
        return inspection, True

    @staticmethod
    def _unblock_action(blocker: str) -> str:
        match = re.search(r"Prerequisite '([^']+)'", blocker)
        if match:
            return f"Run /{match.group(1)} <feature-id> and pass its required validation."
        missing_input = re.search(r"Required input is missing: (.+)$", blocker)
        if missing_input:
            return (
                f"Restore or create '{missing_input.group(1)}' in its configured scope, "
                "then rerun this phase."
            )
        if "changed inputs" in blocker or "stale or missing" in blocker:
            return "Review and complete the named prerequisite, then retry this phase."
        return "Restore the required input or resolve the stated prerequisite before retrying."

    def complete(
        self,
        feature_id: str,
        phase: str,
        validation: str,
        checks: list[str] | None = None,
        notes: list[str] | None = None,
    ) -> tuple[dict[str, Any], list[str]]:
        if validation not in self.schema["validationStatuses"]:
            raise StateError(f"Unsupported validation status '{validation}'.")
        feature_dir = self.resolve_feature(feature_id)
        state = self.load_state(feature_id, feature_dir)
        if phase not in self.phases:
            raise StateError(f"Unknown phase '{phase}'.")
        record = state["phases"][phase]
        if record["status"] != "in_progress":
            raise StateError(f"Phase '{phase}' must be in_progress before completion.")
        record["validation"] = {
            "status": validation,
            "checks": [{"id": item, "status": validation} for item in (checks or [])],
        }
        record["notes"].extend(item for item in (notes or []) if item not in record["notes"])
        if validation != "passed":
            record["status"] = "failed" if validation == "failed" else "blocked"
            record["blockers"] = (
                [
                    {
                        "reason": f"Phase validation is {validation}.",
                        "affected": phase,
                        "requiredAction": "Resolve the validation findings and rerun this phase.",
                    }
                ]
                if validation != "failed"
                else []
            )
            record["completedAt"] = None
            self._refresh_workflow(state)
            self.write_state(feature_dir, state)
            return state, []

        current_inputs, missing_inputs = self.fingerprints(
            feature_dir, self.phases[phase]["inputs"]
        )
        started_inputs = self._fingerprint_map(record["inputFiles"])
        current_input_map = self._fingerprint_map(current_inputs)
        if missing_inputs or current_input_map != started_inputs:
            record["status"] = "needs_update"
            record["completedAt"] = None
            reason = (
                "Phase inputs changed or became unavailable during execution; rerun against "
                "the current inputs."
            )
            self._append_note(record, reason)
            record["blockers"] = [
                {
                    "reason": reason,
                    "affected": phase,
                    "requiredAction": "Reinspect current inputs and rerun this phase.",
                }
            ]
            self._refresh_workflow(state)
            self.write_state(feature_dir, state)
            return state, []

        current_outputs, missing_outputs = self.fingerprints(
            feature_dir, self.phases[phase]["outputs"]
        )
        if missing_outputs:
            record["status"] = "blocked"
            record["completedAt"] = None
            record["validation"] = {"status": "blocked", "checks": record["validation"]["checks"]}
            record["blockers"] = [
                {
                    "reason": f"Required phase output is missing: {path}",
                    "affected": phase,
                    "requiredAction": "Create or restore the expected phase output, then validate again.",
                }
                for path in missing_outputs
            ]
            self._refresh_workflow(state)
            self.write_state(feature_dir, state)
            return state, []

        previous_outputs = self._fingerprint_map(record["outputFiles"])
        current_output_map = self._fingerprint_map(current_outputs)
        output_changed = previous_outputs != current_output_map
        changed_output_keys = {
            key
            for key in set(previous_outputs).union(current_output_map)
            if previous_outputs.get(key) != current_output_map.get(key)
        }
        record["inputFiles"] = current_inputs
        record["outputFiles"] = current_outputs
        record["status"] = "completed"
        record["completedAt"] = timestamp()
        record["blockers"] = []
        invalidated: list[str] = []
        if output_changed:
            invalidated = self._invalidate(
                state,
                phase,
                f"Output fingerprint changed after {phase} completed.",
                changed_output_keys=changed_output_keys,
            )
        self._refresh_workflow(state)
        self.write_state(feature_dir, state)
        return state, invalidated

    def fail(
        self, feature_id: str, phase: str, reason: str, blocked: bool = False
    ) -> dict[str, Any]:
        feature_dir = self.resolve_feature(feature_id)
        state = self._new_if_missing(feature_id, feature_dir)
        if phase not in self.phases:
            raise StateError(f"Unknown phase '{phase}'.")
        record = state["phases"][phase]
        record["status"] = "blocked" if blocked else "failed"
        record["completedAt"] = None
        record["validation"] = {
            "status": "blocked" if blocked else "failed",
            "checks": [],
        }
        self._append_note(record, reason)
        record["blockers"] = (
            [
                {
                    "reason": reason,
                    "affected": phase,
                    "requiredAction": "Resolve this blocker and rerun the phase.",
                }
            ]
            if blocked
            else []
        )
        self._refresh_workflow(state)
        self.write_state(feature_dir, state)
        return state

    def _invalidate(
        self,
        state: dict[str, Any],
        phase: str,
        reason: str,
        changed_output_keys: set[str] | None = None,
    ) -> list[str]:
        affected = (
            self._invalidation_targets(phase, changed_output_keys)
            if changed_output_keys is not None
            else self.downstream_phases(phase)
        )
        for downstream in affected:
            record = state["phases"][downstream]
            record["status"] = "needs_update"
            self._append_note(record, f"Invalidated by {phase}: {reason}")
        return affected

    def invalidate_downstream(
        self, feature_id: str, phase: str, reason: str
    ) -> tuple[dict[str, Any], list[str]]:
        feature_dir = self.resolve_feature(feature_id)
        state = self._new_if_missing(feature_id, feature_dir)
        if phase not in self.phases:
            raise StateError(f"Unknown phase '{phase}'.")
        affected = self._invalidate(state, phase, reason)
        self._refresh_workflow(state)
        self.write_state(feature_dir, state)
        return state, affected

    def phase_status_view(
        self, feature_id: str, phase: str, state: dict[str, Any] | None
    ) -> dict[str, Any]:
        record = self._phase_record(state, phase)
        inspection = self.inspect_phase(feature_id, phase)
        return {
            **inspection,
            "lastMode": record["executionMode"] if record else None,
            "validation": record["validation"] if record else {"status": "not_executed"},
            "blockerDetails": record["blockers"] if record else [],
            "currentBlockerDetails": inspection["blockerDetails"],
            "notes": record["notes"] if record else [],
        }

    def status_report(self, feature_id: str) -> str:
        feature_dir = self.resolve_feature(feature_id)
        state = self.load_state(feature_id, feature_dir, allow_missing=True)
        views = [
            self.phase_status_view(feature_id, phase, state) for phase in self.phase_order
        ]
        statuses = [view["status"] for view in views]
        current_phase = next(
            (
                view["phase"]
                for view in views
                if view["status"] != "completed"
            ),
            None,
        )
        if current_phase is None:
            workflow_status = "completed"
        elif statuses[self.phase_order.index(current_phase)] == "blocked":
            workflow_status = "blocked"
        elif "failed" in statuses:
            workflow_status = "failed"
        elif state is None or all(
            state["phases"][phase]["status"] in {"pending", "blocked", "skipped"}
            and state["phases"][phase]["startedAt"] is None
            for phase in self.phase_order
        ):
            workflow_status = "pending"
        else:
            workflow_status = "in_progress"
        lines = [
            f"Feature: {feature_id}",
            f"Directory: {feature_dir.relative_to(self.root).as_posix()}",
            f"Workflow: {workflow_status.upper()}",
            f"Current phase: {current_phase or 'none'}",
            "",
            f"{'Phase':<27} {'Status':<14} {'Last mode':<13} {'Inputs':<10} "
            f"{'Outputs':<10} Validation",
        ]
        for view in views:
            last_mode = (view["lastMode"] or "-").upper()
            input_status = (
                "UNKNOWN"
                if not view["inputsKnown"]
                else "CHANGED"
                if view["inputsChanged"]
                else "UNCHANGED"
            )
            output_status = (
                "MISSING"
                if view["missingOutputs"]
                else "UNKNOWN"
                if not view["outputsKnown"]
                else "CHANGED"
                if view["outputsChanged"]
                else "UNCHANGED"
            )
            validation = view["validation"].get("status", "not_executed").upper()
            name = self.phases[view["phase"]]["displayName"]
            lines.append(
                f"{name:<27} {view['status'].upper():<14} {last_mode:<13} "
                f"{input_status:<10} {output_status:<10} {validation}"
            )
            if view["blockers"]:
                for blocker in view["blockers"]:
                    lines.append(f"  Blocker: {blocker}")
            for blocker in view["currentBlockerDetails"]:
                lines.append(f"  Required action: {blocker['requiredAction']}")
            for blocker in view["blockerDetails"]:
                lines.append(f"  Blocker detail: {blocker['reason']}")
            for note in view["notes"]:
                if "Invalidated by" in note:
                    lines.append(f"  Invalidation: {note}")
        lines.extend(["", "Recommended next command:"])
        if current_phase is None:
            lines.append(f"/quality-review {feature_id} --review-only (status is read-only)")
        else:
            blockers = views[self.phase_order.index(current_phase)]["blockers"]
            if blockers:
                dependency = self._first_incomplete_dependency(
                    feature_id, current_phase, state
                )
                if dependency:
                    lines.append(f"/{dependency} {feature_id}")
                else:
                    lines.append(f"/{current_phase} {feature_id}")
            else:
                lines.append(f"/{current_phase} {feature_id}")
        if state is None:
            lines.extend(
                [
                    "",
                    "State file is absent; status did not create or modify it.",
                    f"Initialize with: python .github/skills/lifecycle-common/scripts/phase_state.py initialize --feature {feature_id} --migrated",
                ]
            )
        return "\n".join(lines)

    def _first_incomplete_dependency(
        self, feature_id: str, phase: str, state: dict[str, Any] | None
    ) -> str | None:
        for dependency in self.phases[phase]["dependsOn"]:
            record = self._phase_record(state, dependency)
            if not record or record["status"] != "completed":
                return dependency
            if record["validation"]["status"] != "passed":
                return dependency
            if self._compare_fingerprints(
                self.resolve_feature(feature_id), dependency, record, "input"
            )["changed"]:
                return dependency
        return None


def _format_inspection(result: dict[str, Any]) -> str:
    feature_dir: Path = result["directory"]
    lines = [
        f"Feature: {result['featureId']}",
        f"Directory: {feature_dir.as_posix()}",
        f"Phase: {result['phase']}",
        f"Status: {result['status']}",
        f"Execution mode: {result['mode']} (detected: {result['detectedMode']})",
        "Input change: "
        + (
            "UNKNOWN"
            if not result["inputsKnown"]
            else "CHANGED"
            if result["inputsChanged"]
            else "UNCHANGED"
        ),
        "Output change: "
        + (
            "UNKNOWN"
            if not result["outputsKnown"]
            else "CHANGED"
            if result["outputsChanged"]
            else "UNCHANGED"
        ),
        f"Validation: {result['validation'].get('status', 'not_executed')}",
        f"Prerequisites: {', '.join(result['dependsOn']) or 'none'}",
        "Inputs:",
    ]
    lines.extend(f"- {entry['path']} ({entry['sha256']})" for entry in result["inputs"])
    lines.append("Outputs:")
    lines.extend(f"- {entry['path']} ({entry['sha256']})" for entry in result["outputs"])
    if result["missingInputs"]:
        lines.append("Missing inputs:")
        lines.extend(f"- {path}" for path in result["missingInputs"])
    if result["missingOutputs"]:
        lines.append("Missing outputs:")
        lines.extend(f"- {path}" for path in result["missingOutputs"])
    if result["blockers"]:
        lines.append("Blockers:")
        for blocker in result["blockerDetails"]:
            lines.append(f"- {blocker['reason']}")
            lines.append(f"  Required action: {blocker['requiredAction']}")
    else:
        lines.append("Blockers: none")
    downstream = result["downstream"]
    lines.append(
        "Downstream impact: "
        + (", ".join(downstream) if downstream else "none")
    )
    return "\n".join(lines)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Resolve feature directories and manage per-feature lifecycle state."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    resolve = subparsers.add_parser("resolve", help="Resolve a feature ID to one directory.")
    resolve.add_argument("feature_id")

    status = subparsers.add_parser("status", help="Print read-only phase status.")
    status.add_argument("feature_id")

    initialize = subparsers.add_parser("initialize", help="Create conservative phase state.")
    initialize.add_argument("--feature", required=True)
    initialize.add_argument("--migrated", action="store_true")
    initialize.add_argument("--dry-run", action="store_true")

    refresh = subparsers.add_parser(
        "refresh-pending",
        help="Refresh fingerprints only for phases that have never started.",
    )
    refresh.add_argument("--feature", required=True)

    inspect = subparsers.add_parser("inspect", help="Inspect fingerprints and execution mode.")
    inspect.add_argument("--feature", required=True)
    inspect.add_argument("--phase", required=True)
    inspect.add_argument("--force", action="store_true")
    inspect.add_argument(
        "--execution-mode",
        choices=[
            "initial",
            "review",
            "update",
            "forced",
            "review_only",
            "dry_run",
        ],
    )

    start = subparsers.add_parser("start", help="Start a phase after detecting its mode.")
    start.add_argument("--feature", required=True)
    start.add_argument("--phase", required=True)
    start.add_argument("--mode", choices=["initial", "review", "update", "forced", "review_only", "dry_run"])
    start.add_argument("--confirm-unblocked", action="store_true")

    complete = subparsers.add_parser("complete", help="Record validation and phase completion.")
    complete.add_argument("--feature", required=True)
    complete.add_argument("--phase", required=True)
    complete.add_argument("--validation", required=True, choices=["passed", "failed", "blocked", "not_executed"])
    complete.add_argument("--check", action="append", default=[], metavar="CHECK-ID")
    complete.add_argument("--note", action="append", default=[], metavar="NOTE")

    fail = subparsers.add_parser("fail", help="Record a failed or blocked phase.")
    fail.add_argument("--feature", required=True)
    fail.add_argument("--phase", required=True)
    fail.add_argument("--reason", required=True)
    fail.add_argument("--blocked", action="store_true")

    invalidate = subparsers.add_parser(
        "invalidate-downstream", help="Mark dependent phases for review/update."
    )
    invalidate.add_argument("--feature", required=True)
    invalidate.add_argument("--phase", required=True)
    invalidate.add_argument(
        "--reason", default="Upstream artifact changed; dependent results require review."
    )
    return parser


def main(argv: list[str] | None = None, manager: LifecycleState | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    lifecycle = manager or LifecycleState()
    try:
        if args.command == "resolve":
            feature_dir = lifecycle.resolve_feature(args.feature_id)
            print(feature_dir.relative_to(lifecycle.root).as_posix())
            return 0
        if args.command == "status":
            print(lifecycle.status_report(args.feature_id))
            return 0
        if args.command == "initialize":
            feature_dir, message = lifecycle.initialize(
                args.feature, migrated=args.migrated, dry_run=args.dry_run
            )
            print(f"Feature: {args.feature}")
            print(f"Directory: {feature_dir.relative_to(lifecycle.root).as_posix()}")
            print(message)
            return 0
        if args.command == "refresh-pending":
            feature_dir, refreshed = lifecycle.refresh_pending_observations(args.feature)
            print(f"Feature: {args.feature}")
            print(f"Directory: {feature_dir.relative_to(lifecycle.root).as_posix()}")
            print(
                f"Refreshed observations for {refreshed} never-started pending phase(s); "
                "no completion or validation was inferred."
            )
            return 0
        if args.command == "inspect":
            result = lifecycle.inspect_phase(
                args.feature,
                args.phase,
                force=args.force,
                execution_mode=getattr(args, "execution_mode", None),
            )
            print(_format_inspection(result))
            return 3 if result["blockers"] else 0
        if args.command == "start":
            result, started = lifecycle.start(
                args.feature,
                args.phase,
                mode=args.mode,
                dry_run=args.mode == "dry_run",
                review_only=args.mode == "review_only",
                confirm_unblocked=args.confirm_unblocked,
            )
            print(_format_inspection(result))
            if not started:
                print("Phase was not started; resolve blockers before execution.")
                return 3 if result["blockers"] else 0
            if args.mode not in {"dry_run", "review_only"}:
                print("Phase state recorded as in_progress.")
            else:
                print("Read-only mode; no phase state was changed.")
            return 0
        if args.command == "complete":
            state, invalidated = lifecycle.complete(
                args.feature,
                args.phase,
                args.validation,
                checks=args.check,
                notes=args.note,
            )
            phase_state = state["phases"][args.phase]["status"]
            print(f"Phase: {args.phase}")
            print(f"Status: {phase_state}")
            print(f"Validation: {state['phases'][args.phase]['validation']['status']}")
            print(f"Invalidated downstream: {', '.join(invalidated) or 'none'}")
            return 0 if phase_state == "completed" else 3
        if args.command == "fail":
            state = lifecycle.fail(
                args.feature, args.phase, args.reason, blocked=args.blocked
            )
            print(f"Phase: {args.phase}")
            print(f"Status: {state['phases'][args.phase]['status']}")
            print(f"Reason: {args.reason}")
            return 0
        if args.command == "invalidate-downstream":
            _, affected = lifecycle.invalidate_downstream(
                args.feature, args.phase, args.reason
            )
            print(
                f"Marked downstream phases needs_update: {', '.join(affected) or 'none'}"
            )
            return 0
        parser.error("Unknown command.")
    except StateError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
