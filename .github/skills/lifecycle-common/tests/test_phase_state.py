from __future__ import annotations

import contextlib
import copy
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[4]
SCRIPT_PATH = ROOT / ".github/skills/lifecycle-common/scripts/phase_state.py"
SCHEMA_PATH = ROOT / ".github/agent-config/state-schema.yaml"
SPEC = importlib.util.spec_from_file_location("lifecycle_phase_state", SCRIPT_PATH)
assert SPEC is not None and SPEC.loader is not None
PHASE_STATE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = PHASE_STATE
SPEC.loader.exec_module(PHASE_STATE)
SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


class PhaseStateTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary_directory.name)
        self.feature_dir = self.root / "features" / "FTR-001-demo"
        self.feature_dir.mkdir(parents=True)
        self.schema = copy.deepcopy(SCHEMA)
        self.manager = PHASE_STATE.LifecycleState(root=self.root, schema=self.schema)
        self._create_configured_artifacts()

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def _create_configured_artifacts(self) -> None:
        for phase in self.schema["phaseOrder"]:
            definition = self.schema["phases"][phase]
            for kind in ("inputs", "outputs"):
                for artifact in definition[kind]:
                    if kind == "inputs" and artifact.get("optional"):
                        continue
                    base = self.root if artifact["scope"] == "root" else self.feature_dir
                    path = base / artifact["path"]
                    if artifact.get("section"):
                        path.parent.mkdir(parents=True, exist_ok=True)
                        current = path.read_text(encoding="utf-8") if path.exists() else ""
                        if artifact["section"] not in current:
                            path.write_text(
                                current.rstrip()
                                + "\n\n"
                                + artifact["section"]
                                + "\n\nFixture section.\n",
                                encoding="utf-8",
                            )
                    elif path.suffix:
                        path.parent.mkdir(parents=True, exist_ok=True)
                        if not path.exists():
                            path.write_text(f"fixture: {path.name}\n", encoding="utf-8")
                    else:
                        path.mkdir(parents=True, exist_ok=True)
                        marker = path / "fixture.txt"
                        if not marker.exists():
                            marker.write_text("fixture\n", encoding="utf-8")

    def _initialize(self, migrated: bool = False) -> dict:
        self.manager.initialize("FTR-001", migrated=migrated)
        return self.manager.load_state("FTR-001", self.feature_dir)

    def _complete_requirement(self) -> dict:
        self._initialize()
        self.manager.start("FTR-001", "requirement-document")
        state, invalidated = self.manager.complete(
            "FTR-001",
            "requirement-document",
            "passed",
            checks=["requirement-structure", "acceptance-criteria"],
        )
        self.assertEqual([], invalidated)
        return state

    def test_resolves_exact_feature_directory(self) -> None:
        resolved = self.manager.resolve_feature("FTR-001")
        self.assertEqual(self.feature_dir, resolved)
        self.assertEqual(self.feature_dir.name, resolved.name)

    def test_missing_feature_is_reported(self) -> None:
        with self.assertRaisesRegex(PHASE_STATE.StateError, "No feature directory"):
            self.manager.resolve_feature("FTR-999")

    def test_multiple_feature_matches_are_ambiguous(self) -> None:
        (self.root / "features" / "FTR-001-another").mkdir()
        with self.assertRaisesRegex(PHASE_STATE.StateError, "ambiguous"):
            self.manager.resolve_feature("FTR-001")

    def test_missing_state_detects_initial_without_writing(self) -> None:
        inspection = self.manager.inspect_phase("FTR-001", "requirement-document")
        self.assertEqual("initial", inspection["mode"])
        self.assertEqual([], inspection["blockers"])
        self.assertFalse(inspection["stateExists"])
        self.assertFalse((self.feature_dir / "state.yaml").exists())

    def test_migration_initializes_pending_state_without_inferred_pass(self) -> None:
        self.manager.initialize("FTR-001", migrated=True)
        state = self.manager.load_state("FTR-001", self.feature_dir)
        self.assertTrue(state["migration"]["migrated"])
        self.assertIn("no phase", state["migration"]["notes"][0].lower())
        self.assertTrue(
            all(
                record["status"] == "pending"
                and record["validation"]["status"] == "not_executed"
                for record in state["phases"].values()
            )
        )

    def test_every_phase_accepts_optional_feedback_and_addition_inputs(self) -> None:
        for phase, definition in self.schema["phases"].items():
            with self.subTest(phase=phase):
                input_paths = {
                    artifact["path"]
                    for artifact in definition["inputs"]
                    if artifact.get("optional")
                }
                self.assertIn(f"{phase}/feedback.md", input_paths)
                self.assertIn(f"{phase}/addition.md", input_paths)

    def test_refresh_pending_updates_observations_without_completing_phases(self) -> None:
        self._initialize(migrated=True)
        changed_input = self.feature_dir / "feature.md"
        changed_input.write_text("updated input\n", encoding="utf-8")
        _, refreshed = self.manager.refresh_pending_observations("FTR-001")
        self.assertGreater(refreshed, 0)
        state = self.manager.load_state("FTR-001", self.feature_dir)
        self.assertTrue(
            all(
                record["status"] == "pending"
                and record["validation"]["status"] == "not_executed"
                for record in state["phases"].values()
            )
        )
        self.assertTrue(
            any("no validation or completion" in note for note in state["migration"]["notes"])
        )

    def test_review_detected_for_unchanged_valid_phase(self) -> None:
        self._complete_requirement()
        inspection = self.manager.inspect_phase("FTR-001", "requirement-document")
        self.assertEqual("review", inspection["mode"])
        self.assertFalse(inspection["inputsChanged"])
        self.assertFalse(inspection["outputsChanged"])

    def test_input_change_detects_update(self) -> None:
        self._complete_requirement()
        feature_request = self.feature_dir / "feature.md"
        feature_request.write_text("updated input\n", encoding="utf-8")
        inspection = self.manager.inspect_phase("FTR-001", "requirement-document")
        self.assertEqual("update", inspection["mode"])
        self.assertTrue(inspection["inputsChanged"])

    def test_phase_feedback_and_addition_files_trigger_update(self) -> None:
        self._complete_requirement()
        phase_directory = self.feature_dir / "requirement-document"
        (phase_directory / "feedback.md").write_text(
            "Clarify the requirement behavior.\n", encoding="utf-8"
        )
        (phase_directory / "addition.md").write_text(
            "Add one observable requirement.\n", encoding="utf-8"
        )
        inspection = self.manager.inspect_phase("FTR-001", "requirement-document")
        self.assertEqual("update", inspection["mode"])
        self.assertTrue(inspection["inputsChanged"])
        self.assertTrue(
            any(entry["path"].endswith("/feedback.md") for entry in inspection["inputs"])
        )
        self.assertTrue(
            any(entry["path"].endswith("/addition.md") for entry in inspection["inputs"])
        )

    def test_external_output_change_detects_update(self) -> None:
        self._complete_requirement()
        requirement = self.feature_dir / "requirement-document" / "requirement-definition.md"
        requirement.write_text("manual edit\n", encoding="utf-8")
        inspection = self.manager.inspect_phase("FTR-001", "requirement-document")
        self.assertEqual("update", inspection["mode"])
        self.assertTrue(inspection["outputsChanged"])

    def test_force_detects_forced_without_deleting_output(self) -> None:
        self._complete_requirement()
        requirement = self.feature_dir / "requirement-document" / "requirement-definition.md"
        original = requirement.read_text(encoding="utf-8")
        inspection = self.manager.inspect_phase(
            "FTR-001", "requirement-document", force=True
        )
        self.assertEqual("forced", inspection["mode"])
        self.assertTrue(requirement.exists())
        self.assertEqual(original, requirement.read_text(encoding="utf-8"))

    def test_incomplete_prerequisite_blocks_dependent_phase(self) -> None:
        self._initialize()
        inspection = self.manager.inspect_phase("FTR-001", "basic-design")
        self.assertTrue(inspection["blockers"])
        self.assertEqual("initial", inspection["mode"])
        self.assertIn("requirement-document", inspection["blockers"][0])
        self.assertIn(
            "/requirement-document",
            inspection["blockerDetails"][0]["requiredAction"],
        )
        started, did_start = self.manager.start("FTR-001", "basic-design")
        self.assertFalse(did_start)
        state = self.manager.load_state("FTR-001", self.feature_dir)
        self.assertEqual("blocked", state["phases"]["basic-design"]["status"])
        self.assertTrue(state["phases"]["basic-design"]["blockers"])
        self._complete_requirement()
        retry_inspection, retry_started = self.manager.start(
            "FTR-001", "basic-design"
        )
        self.assertFalse(retry_started)
        self.assertIn("confirmation", retry_inspection["blockers"][0])
        _, retry_started = self.manager.start(
            "FTR-001", "basic-design", confirm_unblocked=True
        )
        self.assertTrue(retry_started)

    def test_downstream_invalidation_preserves_outputs_and_records_reason(self) -> None:
        self._initialize()
        self.manager.start("FTR-001", "requirement-document")
        output = self.feature_dir / "requirement-document" / "requirement-definition.md"
        output.write_text("new requirement result\n", encoding="utf-8")
        state, invalidated = self.manager.complete(
            "FTR-001", "requirement-document", "passed", checks=["manual-review"]
        )
        self.assertEqual(self.schema["phaseOrder"][1:], invalidated)
        self.assertTrue(output.exists())
        for phase in invalidated:
            self.assertEqual("needs_update", state["phases"][phase]["status"])
            self.assertTrue(
                any("Invalidated by requirement-document" in note for note in state["phases"][phase]["notes"])
            )

    def test_safe_state_write_replaces_complete_file_atomically(self) -> None:
        state = self._initialize()
        state_path = self.feature_dir / "state.yaml"
        state_path.write_text('{"old": true}\n', encoding="utf-8")
        with mock.patch.object(PHASE_STATE.os, "replace", side_effect=OSError("simulated")):
            with self.assertRaisesRegex(PHASE_STATE.StateError, "safely write"):
                self.manager.write_state(self.feature_dir, state)
        self.assertEqual({"old": True}, json.loads(state_path.read_text(encoding="utf-8")))
        self.assertEqual([], list(self.feature_dir.glob(".state.yaml.*.tmp")))

    def test_invalid_state_schema_is_rejected(self) -> None:
        state = self._initialize()
        state["phases"]["requirement-document"]["status"] = "done"
        state_path = self.feature_dir / "state.yaml"
        state_path.write_text(json.dumps(state), encoding="utf-8")
        with self.assertRaisesRegex(PHASE_STATE.StateError, "Invalid status"):
            self.manager.load_state("FTR-001", self.feature_dir)

    def test_status_output_reports_phase_state_and_is_read_only(self) -> None:
        self._complete_requirement()
        state_path = self.feature_dir / "state.yaml"
        before = state_path.read_bytes()
        report = self.manager.status_report("FTR-001")
        self.assertIn("Feature: FTR-001", report)
        self.assertIn("Requirement analysis", report)
        self.assertIn("COMPLETED", report)
        self.assertIn("Last mode", report)
        self.assertIn("Basic design", report)
        self.assertIn("BLOCKED", report)
        self.assertEqual(before, state_path.read_bytes())

    def test_dry_run_does_not_create_or_modify_state_or_artifacts(self) -> None:
        output = self.feature_dir / "requirement-document" / "requirement-definition.md"
        original_output = output.read_bytes()
        inspection, started = self.manager.start(
            "FTR-001", "requirement-document", dry_run=True
        )
        self.assertTrue(started)
        self.assertEqual("dry_run", inspection["mode"])
        self.assertFalse((self.feature_dir / "state.yaml").exists())
        self.assertEqual(original_output, output.read_bytes())

    def test_review_only_does_not_create_or_modify_state_or_artifacts(self) -> None:
        output = self.feature_dir / "requirement-document" / "requirement-definition.md"
        original_output = output.read_bytes()
        inspection, started = self.manager.start(
            "FTR-001", "requirement-document", review_only=True
        )
        self.assertTrue(started)
        self.assertEqual("review_only", inspection["mode"])
        self.assertFalse((self.feature_dir / "state.yaml").exists())
        self.assertEqual(original_output, output.read_bytes())

    def test_start_rejects_completion_if_input_changes_mid_execution(self) -> None:
        self._initialize()
        self.manager.start("FTR-001", "requirement-document")
        (self.feature_dir / "feature.md").write_text("changed while running\n", encoding="utf-8")
        state, invalidated = self.manager.complete(
            "FTR-001", "requirement-document", "passed"
        )
        self.assertEqual("needs_update", state["phases"]["requirement-document"]["status"])
        self.assertEqual([], invalidated)
        self.assertIn(
            "changed or became unavailable",
            state["phases"]["requirement-document"]["notes"][-1],
        )

    def test_database_section_fingerprint_ignores_other_design_sections(self) -> None:
        self._complete_requirement()
        self.manager.start("FTR-001", "basic-design")
        self.manager.complete("FTR-001", "basic-design", "passed")
        database_section = "## Database and transaction design"
        self.manager.start("FTR-001", "database-design")
        self.manager.complete("FTR-001", "database-design", "passed")
        design = self.feature_dir / "basic-design" / "basic-design.md"
        original = design.read_text(encoding="utf-8")
        design.write_text(
            original.replace(
                "## Frontend design overview\n\nFixture section.",
                "## Frontend design overview\n\nChanged frontend section.",
            ),
            encoding="utf-8",
        )
        design_start, did_start = self.manager.start("FTR-001", "basic-design")
        self.assertTrue(did_start)
        self.assertEqual("update", design_start["mode"])
        _, invalidated = self.manager.complete(
            "FTR-001", "basic-design", "passed", checks=["design-review"]
        )
        self.assertEqual(
            ["frontend-implementation", "testing", "quality-review"], invalidated
        )
        inspection = self.manager.inspect_phase("FTR-001", "database-design")
        self.assertEqual("review", inspection["mode"])
        self.assertFalse(inspection["outputsChanged"])
        self.assertIn(database_section, original)

    def test_every_basic_design_section_output_has_an_impact_rule(self) -> None:
        basic_design = SCHEMA["phases"]["basic-design"]
        routed = {
            rule["artifact"].split("#", 1)[1]
            for rule in basic_design["outputImpactRules"]
            if "#" in rule["artifact"]
        }
        unrouted = [
            section
            for section in (
                output["section"].lstrip("#").strip()
                for output in basic_design["outputs"]
                if output.get("section")
            )
            if section not in routed
        ]
        self.assertEqual([], unrouted)


class PhaseStateCommandTests(unittest.TestCase):
    def test_status_and_dry_run_commands_do_not_write_state(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            feature_dir = root / "features" / "FTR-001-demo"
            feature_dir.mkdir(parents=True)
            for phase in SCHEMA["phaseOrder"]:
                for kind in ("inputs", "outputs"):
                    for artifact in SCHEMA["phases"][phase][kind]:
                        base = root if artifact["scope"] == "root" else feature_dir
                        path = base / artifact["path"]
                        if artifact.get("section"):
                            path.parent.mkdir(parents=True, exist_ok=True)
                            path.write_text(
                                "## Backend design overview\n\nAPI.\n"
                                "## Database and transaction design\n\nDB.\n",
                                encoding="utf-8",
                            )
                        elif path.suffix:
                            path.parent.mkdir(parents=True, exist_ok=True)
                            path.write_text("fixture\n", encoding="utf-8")
                        else:
                            path.mkdir(parents=True, exist_ok=True)
                            (path / "fixture.txt").write_text("fixture\n", encoding="utf-8")
            manager = PHASE_STATE.LifecycleState(root=root, schema=copy.deepcopy(SCHEMA))
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                status_code = PHASE_STATE.main(["status", "FTR-001"], manager=manager)
            self.assertEqual(0, status_code)
            self.assertIn("Workflow:", output.getvalue())
            self.assertFalse((feature_dir / "state.yaml").exists())
            with contextlib.redirect_stdout(io.StringIO()):
                dry_run_code = PHASE_STATE.main(
                    [
                        "start",
                        "--feature",
                        "FTR-001",
                        "--phase",
                        "requirement-document",
                        "--mode",
                        "dry_run",
                    ],
                    manager=manager,
                )
            self.assertEqual(0, dry_run_code)
            self.assertFalse((feature_dir / "state.yaml").exists())


class PromptArchitectureTests(unittest.TestCase):
    def test_all_supported_commands_have_thin_wrappers_and_agent_routing(self) -> None:
        routes = {
            "requirement-document": "requirement-document",
            "basic-design": "basic-design",
            "database-design": "database-design",
            "backend-implementation": "spring-backend",
            "frontend-implementation": "vue-frontend",
            "testing": "testing",
            "quality-review": "quality-review",
            "feature-status": "lifecycle-common",
            "feature-all": "state-schema.yaml",
        }
        agent = (ROOT / ".github/agents/development-lifecycle.agent.md").read_text(
            encoding="utf-8"
        )
        for command, route in routes.items():
            with self.subTest(command=command):
                prompt = ROOT / ".github/prompts" / f"{command}.prompt.md"
                content = prompt.read_text(encoding="utf-8")
                self.assertIn("agent: Development Lifecycle", content)
                self.assertIn(f"/{command}", content)
                self.assertIn(route, content)
                self.assertIn(route, agent)

    def test_phase_skills_delegate_common_state_behavior(self) -> None:
        skill_names = [
            "requirement-document",
            "basic-design",
            "database-design",
            "spring-backend",
            "vue-frontend",
            "testing",
            "quality-review",
        ]
        for skill_name in skill_names:
            with self.subTest(skill=skill_name):
                skill = (
                    ROOT / ".github/skills" / skill_name / "SKILL.md"
                ).read_text(encoding="utf-8")
                self.assertIn(".github/skills/lifecycle-common/SKILL.md", skill)


if __name__ == "__main__":
    unittest.main()
