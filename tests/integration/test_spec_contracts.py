import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.check_artifacts import check_manifest
from scripts.repository_context import exploration_strategy
from scripts.task_state import init_task, resume_route, transition


class SpecificationContractTests(unittest.TestCase):
    def test_cli_reopens_interrupted_state_in_a_fresh_process(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = init_task(Path(tmp), "RECOVER-001")
            for target in (
                "DISCOVERY", "PLAN_DRAFT", "PLAN_REVIEW",
                "WAITING_FOR_PLAN_APPROVAL", "EXECUTING", "SPEC_REVIEW",
            ):
                transition(path, target, f"enter {target}")
            result = subprocess.run(
                ["python3", "scripts/task_state.py", "status", str(path)],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertIn('"state": "SPEC_REVIEW"', result.stdout)

    def test_six_repository_fixtures_execute_their_contracts(self):
        fixtures = Path("tests/fixtures")
        self.assertEqual(exploration_strategy(fixtures / "plain-repo"), "fallback")
        self.assertEqual(exploration_strategy(fixtures / "codegraph-repo"), "codegraph-first")
        self.assertEqual(
            check_manifest(
                fixtures / "database-repo",
                fixtures / "database-repo/artifacts.json",
                {"database"},
            ),
            [],
        )
        self.assertTrue((fixtures / "gap-repair-repo").is_dir())
        self.assertTrue((fixtures / "interrupted-repo").is_dir())
        self.assertEqual(
            check_manifest(
                fixtures / "frontend-unavailable-repo",
                fixtures / "frontend-unavailable-repo/artifacts.json",
                {"frontend-handoff"},
            ),
            [],
        )

        with tempfile.TemporaryDirectory() as tmp:
            gap = init_task(Path(tmp), "GAP-FIXTURE")
            for target in (
                "DISCOVERY", "PLAN_DRAFT", "PLAN_REVIEW",
                "WAITING_FOR_PLAN_APPROVAL", "EXECUTING", "SPEC_REVIEW",
                "GAP_REPAIR",
            ):
                transition(gap, target, f"enter {target}")
            self.assertEqual(resume_route(gap), "executing-delivery")

            interrupted = init_task(Path(tmp), "INTERRUPTED-FIXTURE")
            for target in (
                "DISCOVERY", "PLAN_DRAFT", "PLAN_REVIEW",
                "WAITING_FOR_PLAN_APPROVAL", "EXECUTING", "SPEC_REVIEW",
                "QUALITY_REVIEW",
            ):
                transition(interrupted, target, f"enter {target}")
            self.assertEqual(resume_route(Path(str(interrupted))), "auditing-delivery")

    def test_readme_makes_human_commit_boundary_unconditional(self):
        readme = Path("README.md").read_text()
        self.assertIn("even with explicit or emergency authority", readme)
        self.assertIn("final commit is always performed by a human", readme)

    def test_superpowers_is_optional_across_delivery_skills(self):
        skill_paths = sorted(Path("skills").glob("*/SKILL.md"))
        combined = "\n".join(path.read_text() for path in skill_paths)
        self.assertNotIn("REQUIRED SUB-SKILLS", combined)
        self.assertIn("Superpowers is optional", combined)
        self.assertIn("instruction", Path("skills/orchestrating-delivery/SKILL.md").read_text())

    def test_readme_does_not_require_superpowers(self):
        readme = Path("README.md").read_text()
        self.assertNotIn("[Superpowers](https://github.com/obra/superpowers) installed", readme)

    def test_portability_docs_cover_every_supported_host(self):
        matrix = json.loads(Path("adapters/hosts.json").read_text())
        portability = Path("docs/agent-portability.md").read_text()
        for host in matrix["hosts"]:
            with self.subTest(host=host["id"]):
                self.assertIn(host["display_name"], portability)
                self.assertIn(host["adapter"], portability)
        self.assertIn("Instruction tier", portability)
        self.assertIn("does not provide independent review", portability)

        readme = Path("README.md").read_text()
        for command in (
            "/plugin marketplace add slwu21/delivery-agent",
            "copilot plugin marketplace add slwu21/delivery-agent",
            "gemini extensions install https://github.com/slwu21/delivery-agent",
            "agy plugin install https://github.com/slwu21/delivery-agent",
            "devin plugins install slwu21/delivery-agent",
            "swival skills add --global https://github.com/slwu21/delivery-agent",
        ):
            self.assertIn(command, readme)

    def test_phase_two_docs_do_not_overclaim_unverified_hosts(self):
        readme = Path("README.md").read_text()
        portability = Path("docs/agent-portability.md").read_text()
        self.assertIn("Assisted", readme)
        self.assertIn("OpenClaw", portability)
        self.assertIn("instruction tier", portability)
        self.assertIn("independent review", portability)

    def test_cli_domain_errors_are_concise_without_tracebacks(self):
        invalid_task = subprocess.run(
            ["python3", "scripts/task_state.py", "init", "/tmp", "bad/id"],
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(invalid_task.returncode, 0)
        self.assertNotIn("Traceback", invalid_task.stderr)
        self.assertIn("path-safe identifier", invalid_task.stderr)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = root / "artifacts.json"
            manifest.write_text("[]")
            invalid_manifest = subprocess.run(
                ["python3", "scripts/check_artifacts.py", str(root), str(manifest)],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(invalid_manifest.returncode, 0)
            self.assertNotIn("Traceback", invalid_manifest.stderr + invalid_manifest.stdout)
            self.assertIn("JSON object", invalid_manifest.stdout)

            state = root / "state.json"
            state.write_text("null")
            invalid_state = subprocess.run(
                ["python3", "scripts/task_state.py", "status", str(state)],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(invalid_state.returncode, 0)
            self.assertNotIn("Traceback", invalid_state.stderr)
            self.assertIn("JSON object", invalid_state.stderr)

            summary_input = root / "summary.json"
            summary_output = root / "summary.md"
            summary_input.write_text("null")
            invalid_summary = subprocess.run(
                ["python3", "scripts/build_summary.py", str(summary_input), str(summary_output)],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(invalid_summary.returncode, 0)
            self.assertNotIn("Traceback", invalid_summary.stderr)
            self.assertIn("JSON object", invalid_summary.stderr)
