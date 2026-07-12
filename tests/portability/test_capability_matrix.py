import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
MATRIX = ROOT / "adapters" / "hosts.json"
CORE = ROOT / "core" / "delivery-agent.md"


class CapabilityMatrixTests(unittest.TestCase):
    def setUp(self):
        self.payload = json.loads(MATRIX.read_text())
        self.hosts = self.payload["hosts"]

    def test_phase_one_host_set_is_complete(self):
        expected = {
            "generic", "cursor", "windsurf", "cline", "kiro", "qoder",
            "github-copilot-chat", "antigravity", "vscode-codex",
            "codewhale", "junie", "amp", "jules", "zed", "aider",
        }
        self.assertEqual({host["id"] for host in self.hosts}, expected)

    def test_instruction_hosts_do_not_overclaim_capabilities(self):
        for host in self.hosts:
            with self.subTest(host=host["id"]):
                self.assertEqual(host["tier"], "instruction")
                for capability in (
                    "skills", "commands", "hooks", "subagents", "local_processes"
                ):
                    self.assertIs(host[capability], False)

    def test_adapter_formats_and_paths_are_valid(self):
        allowed_formats = {"plain", "cursor", "kiro"}
        for host in self.hosts:
            with self.subTest(host=host["id"]):
                self.assertIn(host["format"], allowed_formats)
                path = Path(host["adapter"])
                self.assertFalse(path.is_absolute())
                self.assertNotIn("..", path.parts)

    def test_core_states_instruction_tier_limitations(self):
        core = CORE.read_text()
        self.assertIn("instruction-tier guidance", core)
        self.assertIn("does not provide independent review", core)
        self.assertIn("READY_FOR_HUMAN_COMMIT", core)
        self.assertIn("never commit, push, publish, or deploy", core)


if __name__ == "__main__":
    unittest.main()
