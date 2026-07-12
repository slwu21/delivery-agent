import json
import tempfile
import unittest
from pathlib import Path

from scripts.build_summary import build_summary
from scripts.check_artifacts import check_manifest
from scripts.task_state import finalize_delivery, init_task, load_state, transition


class DeliveryFlowTests(unittest.TestCase):
    def test_delivery_repairs_gap_and_stops_for_human_commit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            state_path = init_task(root, "FLOW-001")
            for target in (
                "DISCOVERY", "PLAN_DRAFT", "PLAN_REVIEW",
                "WAITING_FOR_PLAN_APPROVAL", "EXECUTING", "SPEC_REVIEW",
                "GAP_REPAIR", "EXECUTING", "SPEC_REVIEW",
                "QUALITY_REVIEW", "VERIFYING",
            ):
                transition(state_path, target, f"enter {target}")

            files = {
                "review": "docs/review.md",
                "verification": "docs/verification.md",
                "development_summary": "docs/summary.md",
                "migration_up": "db/up.sql",
                "migration_down": "db/down.sql",
                "operations": "docs/operations.md",
                "frontend_handoff": "docs/frontend-handoff.md",
            }
            contents = {
                "review": "# Review\n\n## Specification Verdict\n\nPASS\n\n## Quality Verdict\n\nPASS\n\n## Findings\n\nNone.\n\n## Scope and Impact\n\nChecked.\n",
                "verification": "# Verification\n\n## Requirement Evidence\n\nVerified.\n\n## Commands and Results\n\nPASS.\n\n## Critical Paths\n\nChecked.\n\n## Verdict\n\nPASS\n",
                "development_summary": "summary pending",
                "migration_up": "-- Prerequisites: maintenance window\n-- Execution order: first\n-- Validation: table exists\n-- Risk: low\nCREATE TABLE delivery_fixture(id INTEGER);\n",
                "migration_down": "-- Recovery: reverse upgrade\n-- Validation: table absent\nDROP TABLE delivery_fixture;\n",
                "operations": "# Operations\n\n## Purpose\n\nTest.\n\n## Authorization\n\nTest.\n\n## Invocation\n\nTest.\n\n## Responses and Metrics\n\nTest.\n\n## Failure Handling\n\nTest.\n\n## Rollback\n\nTest.\n",
                "frontend_handoff": "# Frontend Handoff\n\n## API Contract\n\nTest.\n\n## Pages and Components\n\nTest.\n\n## States and Errors\n\nTest.\n\n## Implementation Order\n\nTest.\n\n## Acceptance Cases\n\nTest.\n",
            }
            for key, relative in files.items():
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(contents[key])
            manifest = root / "artifacts.json"
            manifest.write_text(json.dumps(files))
            self.assertTrue(check_manifest(
                root, manifest, {"database", "operations", "frontend-handoff"}
            ))

            summary = build_summary({
                "task_id": "FLOW-001",
                "title": "Integration fixture",
                "goals": ["Exercise full lifecycle"],
                "changes": ["Created fixture files"],
                "agents": ["implementer, two reviewers, verifier"],
                "tests": ["integration fixture: PASS"],
                "artifacts": list(files.values()),
                "risks": ["None"],
                "not_executed": ["Git commit"],
                "suggested_commit": "test: add delivery flow fixture",
            })
            (root / files["development_summary"]).write_text(summary)
            self.assertEqual(
                check_manifest(root, manifest, {"database", "operations", "frontend-handoff"}),
                [],
            )
            finalize_delivery(
                state_path,
                root,
                manifest,
                {"database", "operations", "frontend-handoff"},
            )
            self.assertEqual(load_state(state_path)["state"], "READY_FOR_HUMAN_COMMIT")
            self.assertEqual(load_state(state_path)["iteration"], 1)


if __name__ == "__main__":
    unittest.main()
