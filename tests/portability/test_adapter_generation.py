import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.generate_adapters import generate, render_outputs


ROOT = Path(__file__).resolve().parents[2]


class AdapterGenerationTests(unittest.TestCase):
    def test_outputs_are_deduplicated_and_host_formatted(self):
        outputs = render_outputs(ROOT)
        self.assertEqual(len(outputs), 8)
        self.assertTrue(outputs[Path("AGENTS.md")].startswith("# Delivery Agent"))
        self.assertTrue(
            outputs[Path(".cursor/rules/delivery-agent.mdc")].startswith("---\n")
        )
        self.assertIn(
            "inclusion: always",
            outputs[Path(".kiro/steering/delivery-agent.md")],
        )

    def test_generate_then_check_is_clean(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "core").mkdir()
            (root / "adapters").mkdir()
            (root / "core/delivery-agent.md").write_text(
                (ROOT / "core/delivery-agent.md").read_text()
            )
            (root / "adapters/hosts.json").write_text(
                (ROOT / "adapters/hosts.json").read_text()
            )
            shutil.copytree(
                ROOT / "adapters/templates",
                root / "adapters/templates",
                dirs_exist_ok=True,
            )
            self.assertEqual(generate(root, check=False), [])
            self.assertEqual(generate(root, check=True), [])
            (root / "AGENTS.md").write_text("stale\n")
            self.assertEqual(generate(root, check=True), [Path("AGENTS.md")])

    def test_repository_generated_files_are_current(self):
        result = subprocess.run(
            ["python3", "scripts/generate_adapters.py", "--check"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
