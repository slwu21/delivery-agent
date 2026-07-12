import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
VERSIONED = (
    ".codex-plugin/plugin.json",
    ".claude-plugin/plugin.json",
    ".github/plugin/plugin.json",
    "gemini-extension.json",
    ".devin-plugin/plugin.json",
    ".qoder-plugin/plugin.json",
)


def load_json(path: str) -> dict:
    return json.loads((ROOT / path).read_text())


class NativeManifestTests(unittest.TestCase):
    def test_versions_and_names_are_synchronized(self):
        manifests = [load_json(path) for path in VERSIONED]
        self.assertEqual({item["name"] for item in manifests}, {"delivery-agent"})
        self.assertEqual({item["version"] for item in manifests}, {"0.1.0"})

    def test_claude_marketplace_points_at_repository_root(self):
        market = load_json(".claude-plugin/marketplace.json")
        self.assertEqual(market["name"], "delivery-agent")
        self.assertEqual(market["plugins"][0]["source"], "./")
        self.assertEqual(market["plugins"][0]["name"], "delivery-agent")

    def test_copilot_manifest_reuses_shared_skills(self):
        manifest = load_json(".github/plugin/plugin.json")
        market = load_json(".github/plugin/marketplace.json")
        self.assertEqual(manifest["skills"], "skills/")
        self.assertTrue((ROOT / manifest["skills"]).is_dir())
        self.assertEqual(market["plugins"][0]["skills"], "skills/")

    def test_gemini_context_resolves_to_portable_contract(self):
        manifest = load_json("gemini-extension.json")
        context = (ROOT / manifest["contextFileName"]).read_text()
        self.assertIn("Delivery Agent Portable Contract", context)
        self.assertFalse((ROOT / "hooks/hooks.json").exists())

    def test_qoder_reuses_shared_skills_and_generated_rules(self):
        manifest = load_json(".qoder-plugin/plugin.json")
        self.assertEqual(manifest["skills"], "./skills/")
        self.assertEqual(manifest["rules"], "./.qoder/rules/")
        self.assertTrue((ROOT / "skills/orchestrating-delivery/SKILL.md").is_file())
        self.assertTrue((ROOT / ".qoder/rules/delivery-agent.md").is_file())
        self.assertNotIn("hooks", manifest)

    def test_repository_metadata_is_exact(self):
        for path in VERSIONED:
            if path == "gemini-extension.json":
                continue
            manifest = load_json(path)
            if path == ".codex-plugin/plugin.json":
                continue
            self.assertEqual(manifest["repository"], "https://github.com/slwu21/delivery-agent")


if __name__ == "__main__":
    unittest.main()
