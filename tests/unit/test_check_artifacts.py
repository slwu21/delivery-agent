import json
import tempfile
import unittest
from pathlib import Path

from scripts.build_summary import build_summary
from scripts.check_artifacts import check_manifest


class ArtifactTests(unittest.TestCase):
    def write(self, root: Path, relative: str, content: str = "ok") -> None:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)

    def test_database_label_requires_distinct_upgrade_and_rollback(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("review.md", "verification.md", "summary.md", "up.sql"):
                self.write(root, name)
            manifest = {
                "review": "review.md",
                "verification": "verification.md",
                "development_summary": "summary.md",
                "migration_up": "up.sql",
                "migration_down": "up.sql",
            }
            path = root / "artifacts.json"
            path.write_text(json.dumps(manifest))
            errors = check_manifest(root, path, {"database"})
            self.assertIn("migration_up and migration_down must be distinct", errors)

    def test_conditional_artifacts_pass_when_files_exist(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = {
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
                "development_summary": build_summary({
                    "task_id": "ARTIFACT-001",
                    "title": "Artifact fixture",
                    "goals": ["Validate artifacts"],
                    "changes": ["Created populated files"],
                    "agents": ["reviewers and verifier: PASS"],
                    "tests": ["artifact validation: PASS"],
                    "artifacts": ["fixture files"],
                    "risks": ["None"],
                    "not_executed": ["Git commit"],
                    "suggested_commit": "test: validate artifacts",
                }),
                "migration_up": "-- Prerequisites: maintenance window\n-- Execution order: first\n-- Validation: table exists\n-- Risk: low\nCREATE TABLE delivery_fixture(id INTEGER);\n",
                "migration_down": "-- Recovery: reverse upgrade\n-- Validation: table absent\nDROP TABLE delivery_fixture;\n",
                "operations": "# Operations\n\n## Purpose\n\nTest.\n\n## Authorization\n\nTest.\n\n## Invocation\n\nTest.\n\n## Responses and Metrics\n\nTest.\n\n## Failure Handling\n\nTest.\n\n## Rollback\n\nTest.\n",
                "frontend_handoff": "# Frontend Handoff\n\n## API Contract\n\nTest.\n\n## Pages and Components\n\nTest.\n\n## States and Errors\n\nTest.\n\n## Implementation Order\n\nTest.\n\n## Acceptance Cases\n\nTest.\n",
            }
            for key, relative in manifest.items():
                self.write(root, relative, contents[key])
            path = root / "artifacts.json"
            path.write_text(json.dumps(manifest))
            self.assertEqual(
                check_manifest(root, path, {"database", "operations", "frontend-handoff"}),
                [],
            )

    def test_paths_cannot_escape_repository(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "artifacts.json"
            path.write_text(json.dumps({
                "review": "../review.md",
                "verification": "verification.md",
                "development_summary": "summary.md",
            }))
            errors = check_manifest(root, path, set())
            self.assertTrue(any("outside repository" in error for error in errors))

    def test_empty_required_artifacts_fail_content_validation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = {
                "review": "review.md",
                "verification": "verification.md",
                "development_summary": "summary.md",
                "migration_up": "up.sql",
                "migration_down": "down.sql",
                "operations": "operations.md",
                "frontend_handoff": "frontend.md",
            }
            for relative in manifest.values():
                self.write(root, relative, "")
            path = root / "artifacts.json"
            path.write_text(json.dumps(manifest))
            errors = check_manifest(
                root, path, {"database", "operations", "frontend-handoff"}
            )
            self.assertTrue(any("empty" in error for error in errors))

    def test_missing_sections_and_pass_verdicts_fail_validation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = {
                "review": "review.md",
                "verification": "verification.md",
                "development_summary": "summary.md",
                "operations": "operations.md",
                "frontend_handoff": "frontend.md",
            }
            for relative in manifest.values():
                self.write(root, relative, "non-empty but incomplete")
            path = root / "artifacts.json"
            path.write_text(json.dumps(manifest))
            errors = check_manifest(root, path, {"operations", "frontend-handoff"})
            self.assertTrue(any("required content" in error for error in errors))

    def test_untouched_templates_and_marker_only_evidence_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = {
                "review": "review.md",
                "verification": "verification.md",
                "development_summary": "summary.md",
                "operations": "operations.md",
                "frontend_handoff": "frontend.md",
            }
            self.write(root, manifest["review"], Path("templates/review.md").read_text())
            self.write(root, manifest["verification"], Path("templates/verification.md").read_text())
            self.write(root, manifest["operations"], Path("templates/operations.md").read_text())
            self.write(root, manifest["frontend_handoff"], Path("templates/frontend-handoff.md").read_text())
            self.write(
                root,
                manifest["development_summary"],
                "READY_FOR_HUMAN_COMMIT\n## Verification and Tests\n",
            )
            path = root / "artifacts.json"
            path.write_text(json.dumps(manifest))
            errors = check_manifest(root, path, {"operations", "frontend-handoff"})
            self.assertTrue(any("section is empty" in error for error in errors))

    def test_comment_only_or_undocumented_migrations_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = {
                "review": "review.md",
                "verification": "verification.md",
                "development_summary": "summary.md",
                "migration_up": "up.sql",
                "migration_down": "down.sql",
            }
            self.write(root, "review.md", "# Review\n## Specification Verdict\nPASS\n## Quality Verdict\nPASS\n## Findings\nNone\n## Scope and Impact\nChecked\n")
            self.write(root, "verification.md", "# Verification\n## Requirement Evidence\nYes\n## Commands and Results\nPASS\n## Critical Paths\nYes\n## Verdict\nPASS\n")
            self.write(root, "summary.md", "READY_FOR_HUMAN_COMMIT\n## Verification and Tests\nPASS\n")
            self.write(root, "up.sql", "-- upgrade later\n")
            self.write(root, "down.sql", "-- rollback later\n")
            path = root / "artifacts.json"
            path.write_text(json.dumps(manifest))
            errors = check_manifest(root, path, {"database"})
            self.assertTrue(any("executable SQL" in error for error in errors))
            self.assertTrue(any("migration evidence" in error for error in errors))

    def test_semantic_placeholders_do_not_count_as_section_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = {
                "review": "review.md",
                "verification": "verification.md",
                "development_summary": "summary.md",
            }
            self.write(root, "review.md", "# Review\n## Specification Verdict\nPASS\n## Quality Verdict\nPASS\n## Findings\n<!-- TODO -->\n## Scope and Impact\nTBD\n")
            self.write(root, "verification.md", "# Verification\n## Requirement Evidence\nTBD\n## Commands and Results\n<!-- TODO -->\n## Critical Paths\nTBD\n## Verdict\nPASS\n")
            self.write(root, "summary.md", "READY_FOR_HUMAN_COMMIT\n## Goals\nTBD\n## Changes\nTBD\n## Agent Work and Reviews\nTBD\n## Verification and Tests\nTBD\n## Artifact Index\nTBD\n## Risks and Remaining Notes\nTBD\n## Intentionally Not Executed\nTBD\n## Suggested Commit\nTBD\n")
            path = root / "artifacts.json"
            path.write_text(json.dumps(manifest))
            errors = check_manifest(root, path, set())
            self.assertTrue(any("placeholder" in error for error in errors))

    def test_block_comment_only_sql_is_not_executable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = {
                "review": "review.md",
                "verification": "verification.md",
                "development_summary": "summary.md",
                "migration_up": "up.sql",
                "migration_down": "down.sql",
            }
            self.write(root, "review.md", "# Review\n## Specification Verdict\nPASS\n## Quality Verdict\nPASS\n## Findings\nNone\n## Scope and Impact\nChecked\n")
            self.write(root, "verification.md", "# Verification\n## Requirement Evidence\nYes\n## Commands and Results\nPASS\n## Critical Paths\nYes\n## Verdict\nPASS\n")
            self.write(root, "summary.md", "READY_FOR_HUMAN_COMMIT\n## Goals\nGoal\n## Changes\nChange\n## Agent Work and Reviews\nPASS\n## Verification and Tests\nPASS\n## Artifact Index\nFiles\n## Risks and Remaining Notes\nNone\n## Intentionally Not Executed\nCommit\n## Suggested Commit\nMessage\n")
            self.write(root, "up.sql", "/* Prerequisites: x\nExecution order: x\nValidation: x\nRisk: x\nSELECT 1;\n*/")
            self.write(root, "down.sql", "/* Recovery: x\nValidation: x\nSELECT 1;\n*/")
            path = root / "artifacts.json"
            path.write_text(json.dumps(manifest))
            errors = check_manifest(root, path, {"database"})
            self.assertTrue(any("executable SQL" in error for error in errors))

    def test_commented_or_fenced_markdown_headings_are_not_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = {
                "review": "review.md",
                "verification": "verification.md",
                "development_summary": "summary.md",
            }
            hidden = "<!--\n# Review\n## Specification Verdict\nPASS\n## Quality Verdict\nPASS\n## Findings\nNone\n## Scope and Impact\nChecked\n-->\n```md\n# Review\n## Specification Verdict\nPASS\n```\n"
            self.write(root, "review.md", hidden)
            self.write(root, "verification.md", hidden.replace("Review", "Verification"))
            self.write(root, "summary.md", "READY_FOR_HUMAN_COMMIT\n```md\n## Goals\nFake\n## Changes\nFake\n## Agent Work and Reviews\nFake\n## Verification and Tests\nFake\n## Artifact Index\nFake\n## Risks and Remaining Notes\nFake\n## Intentionally Not Executed\nFake\n## Suggested Commit\nFake\n```\n")
            path = root / "artifacts.json"
            path.write_text(json.dumps(manifest))
            errors = check_manifest(root, path, set())
            self.assertTrue(any("review=review.md" in error for error in errors))

    def test_empty_statement_and_literal_semicolon_are_not_sql(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = {
                "review": "review.md",
                "verification": "verification.md",
                "development_summary": "summary.md",
                "migration_up": "up.sql",
                "migration_down": "down.sql",
            }
            self.write(root, "review.md", "# Review\n## Specification Verdict\nPASS\n## Quality Verdict\nPASS\n## Findings\nNone\n## Scope and Impact\nChecked\n")
            self.write(root, "verification.md", "# Verification\n## Requirement Evidence\nYes\n## Commands and Results\nPASS\n## Critical Paths\nYes\n## Verdict\nPASS\n")
            self.write(root, "summary.md", "READY_FOR_HUMAN_COMMIT\n## Goals\nGoal\n## Changes\nChange\n## Agent Work and Reviews\nPASS\n## Verification and Tests\nPASS\n## Artifact Index\nFiles\n## Risks and Remaining Notes\nNone\n## Intentionally Not Executed\nCommit\n## Suggested Commit\nMessage\n")
            self.write(root, "up.sql", "-- Prerequisites: x\n-- Execution order: x\n-- Validation: x\n-- Risk: x\n';';\n")
            self.write(root, "down.sql", "-- Recovery: x\n-- Validation: x\n;\n")
            path = root / "artifacts.json"
            path.write_text(json.dumps(manifest))
            errors = check_manifest(root, path, {"database"})
            self.assertGreaterEqual(sum("executable SQL" in error for error in errors), 2)

    def test_non_object_manifest_returns_domain_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "artifacts.json"
            path.write_text("[]")
            self.assertEqual(check_manifest(root, path, set()), ["artifact manifest must be a JSON object"])

    def test_indented_code_block_headings_are_not_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = {
                "review": "review.md",
                "verification": "verification.md",
                "development_summary": "summary.md",
            }
            review = "# Review\n## Specification Verdict\nPASS\n## Quality Verdict\nPASS\n## Findings\nNone\n## Scope and Impact\nChecked\n"
            verification = "# Verification\n## Requirement Evidence\nYes\n## Commands and Results\nPASS\n## Critical Paths\nYes\n## Verdict\nPASS\n"
            summary = "Status: `READY_FOR_HUMAN_COMMIT`\n## Goals\nGoal\n## Changes\nChange\n## Agent Work and Reviews\nPASS\n## Verification and Tests\nPASS\n## Artifact Index\nFiles\n## Risks and Remaining Notes\nNone\n## Intentionally Not Executed\nCommit\n## Suggested Commit\nMessage\n"
            self.write(root, "review.md", "\n".join("    " + line for line in review.splitlines()))
            self.write(root, "verification.md", "\n".join("    " + line for line in verification.splitlines()))
            self.write(root, "summary.md", "\n".join("    " + line for line in summary.splitlines()))
            path = root / "artifacts.json"
            path.write_text(json.dumps(manifest))
            errors = check_manifest(root, path, set())
            self.assertTrue(any("required content" in error for error in errors))

    def test_bare_sql_verb_without_statement_target_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = {
                "review": "review.md",
                "verification": "verification.md",
                "development_summary": "summary.md",
                "migration_up": "up.sql",
                "migration_down": "down.sql",
            }
            self.write(root, "review.md", "# Review\n## Specification Verdict\nPASS\n## Quality Verdict\nPASS\n## Findings\nNone\n## Scope and Impact\nChecked\n")
            self.write(root, "verification.md", "# Verification\n## Requirement Evidence\nYes\n## Commands and Results\nPASS\n## Critical Paths\nYes\n## Verdict\nPASS\n")
            self.write(root, "summary.md", "Status: `READY_FOR_HUMAN_COMMIT`\n## Goals\nGoal\n## Changes\nChange\n## Agent Work and Reviews\nPASS\n## Verification and Tests\nPASS\n## Artifact Index\nFiles\n## Risks and Remaining Notes\nNone\n## Intentionally Not Executed\nCommit\n## Suggested Commit\nMessage\n")
            self.write(root, "up.sql", "-- Prerequisites: x\n-- Execution order: x\n-- Validation: x\n-- Risk: x\nCREATE;\n")
            self.write(root, "down.sql", "-- Recovery: x\n-- Validation: x\nDROP;\n")
            path = root / "artifacts.json"
            path.write_text(json.dumps(manifest))
            errors = check_manifest(root, path, {"database"})
            self.assertGreaterEqual(sum("executable SQL" in error for error in errors), 2)

    def test_raw_html_block_headings_are_not_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = {
                "review": "review.md",
                "verification": "verification.md",
                "development_summary": "summary.md",
            }
            review = "<script>\n# Review\n## Specification Verdict\nPASS\n## Quality Verdict\nPASS\n## Findings\nNone\n## Scope and Impact\nChecked\n</script>"
            verification = "<div>\n# Verification\n## Requirement Evidence\nYes\n## Commands and Results\nPASS\n## Critical Paths\nYes\n## Verdict\nPASS\n</div>"
            summary = "<template>\nStatus: `READY_FOR_HUMAN_COMMIT`\n## Goals\nGoal\n## Changes\nChange\n## Agent Work and Reviews\nPASS\n## Verification and Tests\nPASS\n## Artifact Index\nFiles\n## Risks and Remaining Notes\nNone\n## Intentionally Not Executed\nCommit\n## Suggested Commit\nMessage\n</template>"
            self.write(root, "review.md", review)
            self.write(root, "verification.md", verification)
            self.write(root, "summary.md", summary)
            path = root / "artifacts.json"
            path.write_text(json.dumps(manifest))
            errors = check_manifest(root, path, set())
            self.assertTrue(any("required content" in error for error in errors))

    def test_dollar_quoted_fake_sql_is_not_executable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = {
                "review": "review.md",
                "verification": "verification.md",
                "development_summary": "summary.md",
                "migration_up": "up.sql",
                "migration_down": "down.sql",
            }
            self.write(root, "review.md", "# Review\n## Specification Verdict\nPASS\n## Quality Verdict\nPASS\n## Findings\nNone\n## Scope and Impact\nChecked\n")
            self.write(root, "verification.md", "# Verification\n## Requirement Evidence\nYes\n## Commands and Results\nPASS\n## Critical Paths\nYes\n## Verdict\nPASS\n")
            self.write(root, "summary.md", "Status: `READY_FOR_HUMAN_COMMIT`\n## Goals\nGoal\n## Changes\nChange\n## Agent Work and Reviews\nPASS\n## Verification and Tests\nPASS\n## Artifact Index\nFiles\n## Risks and Remaining Notes\nNone\n## Intentionally Not Executed\nCommit\n## Suggested Commit\nMessage\n")
            self.write(root, "up.sql", "-- Prerequisites: x\n-- Execution order: x\n-- Validation: x\n-- Risk: x\nCREATE TABLE $tag$fake$tag$;\n")
            self.write(root, "down.sql", "-- Recovery: x\n-- Validation: x\nDROP TABLE $$fake$$;\n")
            path = root / "artifacts.json"
            path.write_text(json.dumps(manifest))
            errors = check_manifest(root, path, {"database"})
            self.assertGreaterEqual(sum("executable SQL" in error for error in errors), 2)


if __name__ == "__main__":
    unittest.main()
