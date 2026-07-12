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

    def test_supported_host_set_is_complete(self):
        expected = {
            "generic", "cursor", "windsurf", "cline", "kiro", "qoder",
            "github-copilot-chat", "antigravity", "vscode-codex",
            "codewhale", "junie", "amp", "jules", "zed", "aider",
            "codex", "claude-code", "github-copilot-cli", "gemini-cli",
            "devin-cli", "openclaw", "swival",
        }
        self.assertEqual({host["id"] for host in self.hosts}, expected)

    def test_instruction_hosts_do_not_overclaim_capabilities(self):
        for host in self.hosts:
            if host["tier"] != "instruction":
                continue
            with self.subTest(host=host["id"]):
                self.assertFalse(host["subagents"])
                self.assertFalse(host["local_processes"])

    def test_phase_two_native_hosts_are_declared(self):
        expected = {
            "codex", "claude-code", "github-copilot-cli", "gemini-cli",
            "antigravity", "devin-cli", "qoder", "openclaw", "swival",
        }
        by_id = {host["id"]: host for host in self.hosts}
        self.assertTrue(expected <= set(by_id))
        self.assertEqual(by_id["codex"]["tier"], "orchestrated")
        self.assertEqual(by_id["claude-code"]["tier"], "orchestrated")
        for host_id in (
            "github-copilot-cli", "gemini-cli", "antigravity",
            "devin-cli", "qoder",
        ):
            self.assertEqual(by_id[host_id]["tier"], "assisted")
        for host_id in ("openclaw", "swival"):
            self.assertEqual(by_id[host_id]["tier"], "instruction")

    def test_advertised_tiers_have_required_capabilities(self):
        for host in self.hosts:
            with self.subTest(host=host["id"]):
                if host["tier"] == "orchestrated":
                    self.assertTrue(host["skills"])
                    self.assertTrue(host["subagents"])
                    self.assertTrue(host["local_processes"])
                elif host["tier"] == "assisted":
                    self.assertTrue(host["skills"] or host["commands"])
                    self.assertTrue(host["local_processes"])
                elif host["tier"] == "instruction":
                    self.assertFalse(host["subagents"])
                else:
                    self.fail(f"unknown tier: {host['tier']}")

    def test_adapter_formats_and_paths_are_valid(self):
        allowed_formats = {"plain", "cursor", "kiro"}
        for host in self.hosts:
            with self.subTest(host=host["id"]):
                self.assertIn(host["format"], allowed_formats)
                path = Path(host["adapter"])
                self.assertFalse(path.is_absolute())
                self.assertNotIn("..", path.parts)
                self.assertIsInstance(host["generated"], bool)

    def test_core_states_instruction_tier_limitations(self):
        core = CORE.read_text()
        self.assertIn("instruction-tier guidance", core)
        self.assertIn("does not provide independent review", core)
        self.assertIn("READY_FOR_HUMAN_COMMIT", core)
        self.assertIn("never commit, push, publish, or deploy", core)


if __name__ == "__main__":
    unittest.main()
