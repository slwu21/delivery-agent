# Native Plugin Adapters Phase 2 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add repository-installable native adapters for Claude Code, GitHub Copilot CLI, Gemini/Antigravity, Devin, Qoder, OpenClaw, and Swival while preserving honest capability tiers and the shared Delivery Agent skills.

**Architecture:** Native JSON manifests remain thin and point at the existing `skills/`, `AGENTS.md`, and generated rule files. `adapters/hosts.json` records installed capabilities and maximum advertised tier. OpenClaw copies are deterministically generated from canonical skills; Swival consumes the canonical `skills/` directory directly from GitHub.

**Tech Stack:** Python 3.10+ standard library, JSON, Markdown, host-native plugin manifests, existing `unittest` suite.

## Global Constraints

- Reuse the existing `skills/`, `AGENTS.md`, Python scripts, and instruction adapters; do not fork behavior per host.
- Keep version `0.1.0` synchronized across every versioned native manifest.
- Keep Superpowers optional.
- Do not add hooks until a host-specific executable hook contract is implemented and tested.
- Do not advertise orchestrated tier without tested isolated subagents and local Python process support.
- Do not add `package.json`, npm publishing, OpenCode, Pi, or Hermes work in Phase 2.
- Repository installation uses `slwu21/delivery-agent` and no official marketplace claim.
- OpenClaw skill descriptions must be one line and at most 160 characters.
- The human commit boundary remains unconditional.

---

### Task 1: Expand the Capability Matrix for Native Hosts

**Files:**
- Modify: `adapters/hosts.json`
- Modify: `tests/portability/test_capability_matrix.py`

**Interfaces:**
- Consumes: Phase 1 matrix schema.
- Produces: capability entries for `codex`, `claude-code`, `github-copilot-cli`, `gemini-cli`, `devin-cli`, `openclaw`, and `swival`; upgrades existing `antigravity` and `qoder` capabilities while preserving their generated rules and recording `native_manifest` separately.

- [ ] **Step 1: Add failing Phase 2 matrix tests**

Append to `CapabilityMatrixTests`:

```python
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
```

Replace `test_instruction_hosts_do_not_overclaim_capabilities` with:

```python
    def test_instruction_hosts_do_not_overclaim_capabilities(self):
        for host in self.hosts:
            if host["tier"] != "instruction":
                continue
            with self.subTest(host=host["id"]):
                self.assertFalse(host["subagents"])
                self.assertFalse(host["local_processes"])
```

Replace `test_phase_one_host_set_is_complete` with:

```python
    def test_supported_host_set_is_complete(self):
        expected = {
            "generic", "cursor", "windsurf", "cline", "kiro", "qoder",
            "github-copilot-chat", "antigravity", "vscode-codex",
            "codewhale", "junie", "amp", "jules", "zed", "aider",
            "codex", "claude-code", "github-copilot-cli", "gemini-cli",
            "devin-cli", "openclaw", "swival",
        }
        self.assertEqual({host["id"] for host in self.hosts}, expected)
```

- [ ] **Step 2: Run the matrix tests and observe failure**

Run:

```bash
python3 -m unittest tests.portability.test_capability_matrix -v
```

Expected: failures report missing Phase 2 host IDs and Qoder/Antigravity tier mismatches.

- [ ] **Step 3: Replace the Qoder and Antigravity entries**

In `adapters/hosts.json`, replace their current objects with:

```json
{"id":"qoder","display_name":"Qoder","distribution":"Git plugin and copied rule","skills":true,"commands":false,"hooks":false,"subagents":false,"local_processes":true,"tier":"assisted","adapter":".qoder/rules/delivery-agent.md","native_manifest":".qoder-plugin/plugin.json","format":"plain","generated":true},
{"id":"antigravity","display_name":"Antigravity","distribution":"Git extension and copied rule","skills":true,"commands":false,"hooks":false,"subagents":false,"local_processes":true,"tier":"assisted","adapter":".agents/rules/delivery-agent.md","native_manifest":"gemini-extension.json","format":"plain","generated":true},
```

- [ ] **Step 4: Add the new native host entries**

Append these objects to `hosts`:

```json
{"id":"codex","display_name":"Codex App/CLI","distribution":"Git marketplace","skills":true,"commands":false,"hooks":false,"subagents":true,"local_processes":true,"tier":"orchestrated","adapter":".codex-plugin/plugin.json","format":"plain","generated":false},
{"id":"claude-code","display_name":"Claude Code","distribution":"Git marketplace","skills":true,"commands":false,"hooks":false,"subagents":true,"local_processes":true,"tier":"orchestrated","adapter":".claude-plugin/plugin.json","format":"plain","generated":false},
{"id":"github-copilot-cli","display_name":"GitHub Copilot CLI","distribution":"Git marketplace","skills":true,"commands":false,"hooks":false,"subagents":false,"local_processes":true,"tier":"assisted","adapter":".github/plugin/plugin.json","format":"plain","generated":false},
{"id":"gemini-cli","display_name":"Gemini CLI","distribution":"Git extension","skills":true,"commands":false,"hooks":false,"subagents":false,"local_processes":true,"tier":"assisted","adapter":"gemini-extension.json","format":"plain","generated":false},
{"id":"devin-cli","display_name":"Devin CLI","distribution":"Git plugin","skills":true,"commands":false,"hooks":false,"subagents":false,"local_processes":true,"tier":"assisted","adapter":".devin-plugin/plugin.json","format":"plain","generated":false},
{"id":"openclaw","display_name":"OpenClaw","distribution":"copied skills","skills":true,"commands":false,"hooks":false,"subagents":false,"local_processes":false,"tier":"instruction","adapter":".openclaw/skills","format":"plain","generated":false},
{"id":"swival","display_name":"Swival","distribution":"Git skill collection","skills":true,"commands":false,"hooks":false,"subagents":false,"local_processes":false,"tier":"instruction","adapter":"skills","format":"plain","generated":false}
```

- [ ] **Step 5: Exclude native entries from instruction generation**

Add `"generated": true` to the Phase 1 entries `generic`, `cursor`, `windsurf`, `cline`, `kiro`, `qoder`, `github-copilot-chat`, `antigravity`, `vscode-codex`, `codewhale`, `junie`, `amp`, `jules`, `zed`, and `aider`. The new native-only entries already use `"generated": false`. Update `scripts/generate_adapters.py`:

```python
    for host in payload["hosts"]:
        if not host.get("generated", False):
            continue
        path = Path(host["adapter"])
```

Add to `test_adapter_formats_and_paths_are_valid`:

```python
                self.assertIsInstance(host["generated"], bool)
```

- [ ] **Step 6: Run matrix and generator tests**

Run:

```bash
python3 -m unittest tests.portability.test_capability_matrix tests.portability.test_adapter_generation -v
python3 scripts/generate_adapters.py --check
```

Expected: all 9 portability tests pass and generated instruction adapters remain current.

- [ ] **Step 7: Commit the expanded capability model**

```bash
git add adapters/hosts.json scripts/generate_adapters.py tests/portability
git commit -m "feat: declare native host capabilities"
```

---

### Task 2: Add Claude, Copilot, Gemini, Devin, and Qoder Manifests

**Files:**
- Create: `.claude-plugin/marketplace.json`
- Create: `.claude-plugin/plugin.json`
- Create: `.github/plugin/marketplace.json`
- Create: `.github/plugin/plugin.json`
- Create: `gemini-extension.json`
- Create: `.devin-plugin/plugin.json`
- Create: `.qoder-plugin/plugin.json`
- Create: `tests/portability/test_native_manifests.py`

**Interfaces:**
- Consumes: version `0.1.0`, canonical `skills/`, `AGENTS.md`, `.qoder/rules/`, and GitHub repository `slwu21/delivery-agent`.
- Produces: host-native manifests with synchronized names, versions, repository metadata, and valid relative paths.

- [ ] **Step 1: Write failing native-manifest tests**

Create `tests/portability/test_native_manifests.py`:

```python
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
```

- [ ] **Step 2: Run the tests and observe missing manifests**

Run:

```bash
python3 -m unittest tests.portability.test_native_manifests -v
```

Expected: errors identify the missing `.claude-plugin`, `.github/plugin`, Gemini, Devin, and Qoder manifests.

- [ ] **Step 3: Create the Claude Code manifests**

Create the manifest directories first:

```bash
mkdir -p .claude-plugin .github/plugin .devin-plugin .qoder-plugin
```

Create `.claude-plugin/marketplace.json`:

```json
{
  "$schema": "https://anthropic.com/claude-code/marketplace.schema.json",
  "name": "delivery-agent",
  "description": "Capability-aware planning, implementation, review, verification, and human commit handoff.",
  "owner": {"name": "slwu21", "url": "https://github.com/slwu21"},
  "plugins": [
    {
      "name": "delivery-agent",
      "description": "Portable software delivery workflow with resumable evidence and explicit safety gates.",
      "source": "./",
      "category": "productivity"
    }
  ]
}
```

Create `.claude-plugin/plugin.json`:

```json
{
  "name": "delivery-agent",
  "version": "0.1.0",
  "description": "Capability-aware software delivery with planning, implementation, review, verification, and human commit handoff.",
  "author": {"name": "slwu21", "url": "https://github.com/slwu21"},
  "homepage": "https://github.com/slwu21/delivery-agent",
  "repository": "https://github.com/slwu21/delivery-agent",
  "license": "MIT",
  "keywords": ["delivery", "planning", "tdd", "code-review", "verification"]
}
```

- [ ] **Step 4: Create the GitHub Copilot CLI manifests**

Create `.github/plugin/marketplace.json`:

```json
{
  "name": "delivery-agent",
  "description": "Capability-aware software delivery workflow.",
  "owner": {"name": "slwu21", "url": "https://github.com/slwu21"},
  "plugins": [
    {
      "name": "delivery-agent",
      "description": "Plan, implement, review, verify, and hand off software changes.",
      "source": "./",
      "category": "productivity",
      "tags": ["delivery", "planning", "tdd", "code-review", "verification"],
      "skills": "skills/"
    }
  ]
}
```

Create `.github/plugin/plugin.json`:

```json
{
  "name": "delivery-agent",
  "version": "0.1.0",
  "description": "Capability-aware software delivery with planning, implementation, review, verification, and human commit handoff.",
  "author": {"name": "slwu21", "url": "https://github.com/slwu21"},
  "homepage": "https://github.com/slwu21/delivery-agent",
  "repository": "https://github.com/slwu21/delivery-agent",
  "license": "MIT",
  "keywords": ["delivery", "planning", "tdd", "code-review", "verification"],
  "skills": "skills/"
}
```

- [ ] **Step 5: Create Gemini, Devin, and Qoder manifests**

Create `gemini-extension.json`:

```json
{
  "name": "delivery-agent",
  "version": "0.1.0",
  "description": "Capability-aware software delivery with explicit approval, evidence, review, verification, and human commit gates.",
  "contextFileName": "AGENTS.md"
}
```

Create `.devin-plugin/plugin.json`:

```json
{
  "name": "delivery-agent",
  "version": "0.1.0",
  "description": "Capability-aware software delivery with planning, implementation, review, verification, and human commit handoff.",
  "author": {"name": "slwu21", "url": "https://github.com/slwu21"},
  "homepage": "https://github.com/slwu21/delivery-agent",
  "repository": "https://github.com/slwu21/delivery-agent",
  "license": "MIT",
  "keywords": ["delivery", "planning", "tdd", "code-review", "verification"]
}
```

Create `.qoder-plugin/plugin.json`:

```json
{
  "name": "delivery-agent",
  "version": "0.1.0",
  "description": "Capability-aware software delivery with planning, implementation, review, verification, and human commit handoff.",
  "author": {"name": "slwu21", "url": "https://github.com/slwu21"},
  "homepage": "https://github.com/slwu21/delivery-agent",
  "repository": "https://github.com/slwu21/delivery-agent",
  "license": "MIT",
  "keywords": ["delivery", "planning", "tdd", "code-review", "verification"],
  "skills": "./skills/",
  "rules": "./.qoder/rules/"
}
```

- [ ] **Step 6: Run manifest tests**

Run:

```bash
python3 -m unittest tests.portability.test_native_manifests -v
python3 -m json.tool .claude-plugin/marketplace.json >/dev/null
python3 -m json.tool .github/plugin/marketplace.json >/dev/null
python3 -m json.tool gemini-extension.json >/dev/null
```

Expected: all 6 manifest tests pass and JSON parsing exits 0.

- [ ] **Step 7: Commit native manifests**

```bash
git add .claude-plugin .github/plugin gemini-extension.json .devin-plugin .qoder-plugin tests/portability/test_native_manifests.py
git commit -m "feat: add native plugin manifests"
```

---

### Task 3: Generate OpenClaw Skill Packages

**Files:**
- Create: `scripts/build_openclaw_skills.py`
- Create: `tests/portability/test_openclaw_skills.py`
- Create: `.openclaw/skills/auditing-delivery/SKILL.md`
- Create: `.openclaw/skills/executing-delivery/SKILL.md`
- Create: `.openclaw/skills/orchestrating-delivery/SKILL.md`
- Create: `.openclaw/skills/planning-delivery/SKILL.md`

**Interfaces:**
- Consumes: `skills/*/SKILL.md` frontmatter and body.
- Produces: `render_skill(root: Path, name: str) -> str`, `build(root: Path, check: bool) -> list[Path]`, CLI `--check`, and four deterministic OpenClaw skill packages.

- [ ] **Step 1: Write failing OpenClaw generation tests**

Create `tests/portability/test_openclaw_skills.py`:

```python
import tempfile
import unittest
from pathlib import Path

from scripts.build_openclaw_skills import NAMES, build, render_skill


ROOT = Path(__file__).resolve().parents[2]


class OpenClawSkillTests(unittest.TestCase):
    def test_rendered_skills_wrap_canonical_bodies(self):
        for name in NAMES:
            with self.subTest(name=name):
                rendered = render_skill(ROOT, name)
                source = (ROOT / f"skills/{name}/SKILL.md").read_text()
                body = source.split("---", 2)[2].lstrip()
                self.assertTrue(rendered.endswith(body))
                description = rendered.splitlines()[2].removeprefix("description: ")
                self.assertLessEqual(len(description.strip('"')), 160)

    def test_build_then_check_is_clean(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in NAMES:
                target = root / f"skills/{name}"
                target.mkdir(parents=True)
                target.joinpath("SKILL.md").write_text(
                    (ROOT / f"skills/{name}/SKILL.md").read_text()
                )
            self.assertEqual(build(root, check=False), [])
            self.assertEqual(build(root, check=True), [])

    def test_committed_openclaw_skills_are_current(self):
        self.assertEqual(build(ROOT, check=True), [])


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run the tests and observe missing module failure**

Run:

```bash
python3 -m unittest tests.portability.test_openclaw_skills -v
```

Expected: ERROR with `ModuleNotFoundError: No module named 'scripts.build_openclaw_skills'`.

- [ ] **Step 3: Implement the OpenClaw generator**

Create `scripts/build_openclaw_skills.py`:

```python
import argparse
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
NAMES = (
    "auditing-delivery",
    "executing-delivery",
    "orchestrating-delivery",
    "planning-delivery",
)
DESCRIPTIONS = {
    "auditing-delivery": "Review implementation against specification, quality, verification, conditional artifacts, repair loops, and final evidence.",
    "executing-delivery": "Execute an approved delivery DAG with dependency-aware scheduling, failing-test-first implementation, and review handoff.",
    "orchestrating-delivery": "Route resumable delivery through planning, execution, review, verification, repair, and the human commit handoff.",
    "planning-delivery": "Turn a request into approved requirements, impact analysis, a dependency DAG, acceptance evidence, and conditional artifacts.",
}


def _frontmatter(source: str) -> tuple[dict[str, str], str]:
    first, metadata, body = source.split("---", 2)
    if first.strip():
        raise ValueError("skill must start with frontmatter")
    fields = {}
    for line in metadata.strip().splitlines():
        key, value = line.split(":", 1)
        fields[key.strip()] = value.strip()
    return fields, body.lstrip()


def render_skill(root: Path, name: str) -> str:
    source = (root / f"skills/{name}/SKILL.md").read_text()
    fields, body = _frontmatter(source)
    description = DESCRIPTIONS[name]
    if "\n" in description or len(description) > 160:
        raise ValueError(f"OpenClaw description invalid: {name}")
    return (
        "---\n"
        f"name: {fields['name']}\n"
        f'description: "{description}"\n'
        "homepage: https://github.com/slwu21/delivery-agent\n"
        "license: MIT\n"
        "---\n\n"
        + body
    )


def build(root: Path, check: bool) -> list[Path]:
    stale = []
    for name in NAMES:
        relative = Path(f".openclaw/skills/{name}/SKILL.md")
        target = root / relative
        content = render_skill(root, name)
        if target.exists() and target.read_text() == content:
            continue
        if check:
            stale.append(relative)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content)
    return stale


def main() -> int:
    parser = argparse.ArgumentParser(description="Build OpenClaw skill packages")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    stale = build(args.root.resolve(), args.check)
    if stale:
        print("stale OpenClaw skills:")
        for path in stale:
            print(path)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

- [ ] **Step 4: Run tests and observe committed-copy failure**

Run:

```bash
python3 -m unittest tests.portability.test_openclaw_skills -v
```

Expected: rendering and temporary build tests pass; committed-copy test fails with four stale paths.

- [ ] **Step 5: Generate and verify OpenClaw packages**

Run:

```bash
python3 scripts/build_openclaw_skills.py
python3 scripts/build_openclaw_skills.py --check
python3 -m unittest tests.portability.test_openclaw_skills -v
```

Expected: check exits 0 and all 3 OpenClaw tests pass.

- [ ] **Step 6: Commit OpenClaw packages**

```bash
git add scripts/build_openclaw_skills.py tests/portability/test_openclaw_skills.py .openclaw/skills
git commit -m "feat: add OpenClaw skill packages"
```

---

### Task 4: Document Native Installation and Swival Support

**Files:**
- Modify: `docs/agent-portability.md`
- Modify: `README.md`
- Modify: `tests/integration/test_spec_contracts.py`

**Interfaces:**
- Consumes: Phase 2 manifests, OpenClaw packages, and host matrix.
- Produces: exact GitHub installation commands, support tiers, restart guidance, and limitations for every Phase 2 host.

- [ ] **Step 1: Strengthen the documentation coverage test**

In `test_portability_docs_cover_every_phase_one_host`, rename the method to `test_portability_docs_cover_every_supported_host` and keep its matrix loop. Add:

```python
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
```

Add a new test:

```python
    def test_phase_two_docs_do_not_overclaim_unverified_hosts(self):
        readme = Path("README.md").read_text()
        portability = Path("docs/agent-portability.md").read_text()
        self.assertIn("Assisted", readme)
        self.assertIn("OpenClaw", portability)
        self.assertIn("instruction tier", portability)
        self.assertIn("independent review", portability)
```

- [ ] **Step 2: Run focused documentation tests and observe failure**

Run:

```bash
python3 -m unittest tests.integration.test_spec_contracts.SpecificationContractTests.test_portability_docs_cover_every_supported_host tests.integration.test_spec_contracts.SpecificationContractTests.test_phase_two_docs_do_not_overclaim_unverified_hosts -v
```

Expected: failures identify missing host entries and installation commands.

- [ ] **Step 3: Expand the README support table**

Replace the current support table with:

```markdown
| Tier | Hosts | Guarantees |
| --- | --- | --- |
| Orchestrated | Codex App/CLI and Claude Code with isolated subagents and Python enabled | Resumable orchestration, isolated roles, independent reviews, verification, and repair loops. |
| Assisted | GitHub Copilot CLI, Gemini CLI, Antigravity, Devin CLI, and Qoder with local scripts enabled | Skills, state, artifact checks, and guided review; no independent-review guarantee without isolated roles. |
| Instruction | OpenClaw, Swival, Cursor, Windsurf, Cline, Kiro, Copilot Chat, VS Code Codex, CodeWhale, Junie, Amp, Jules, Zed, Aider, and generic `AGENTS.md` readers | Workflow and safety guidance only; no automatic orchestration or independent-review guarantee. |
```

- [ ] **Step 4: Add native installation sections to README**

After the Codex section, add:

````markdown
### Claude Code

Send these as two separate prompts:

```text
/plugin marketplace add slwu21/delivery-agent
/plugin install delivery-agent@delivery-agent
```

Start a new Claude Code session after installation.

### GitHub Copilot CLI

```bash
copilot plugin marketplace add slwu21/delivery-agent
copilot plugin install delivery-agent@delivery-agent
```

### Gemini CLI and Antigravity

```bash
gemini extensions install https://github.com/slwu21/delivery-agent
agy plugin install https://github.com/slwu21/delivery-agent
```

Each command installs the same repository for its host. Start a new session afterward.

### Devin CLI

```bash
devin plugins install slwu21/delivery-agent
```

### Qoder

Qoder reads this repository's `AGENTS.md` automatically. For per-project activation, copy `.qoder/rules/delivery-agent.md` into the target project's `.qoder/rules/`. The `.qoder-plugin/plugin.json` manifest also exposes the shared `skills/` directory.

### OpenClaw

Copy the four directories under `.openclaw/skills/` into `~/.openclaw/skills/`. This repository-direct path does not require ClawHub.

### Swival

```bash
swival skills add --global https://github.com/slwu21/delivery-agent
swival skills add delivery-agent
```

The first command stages the repository skill collection; the second activates it in the current project.
````

- [ ] **Step 5: Expand `docs/agent-portability.md`**

Add this section to `docs/agent-portability.md`:

````markdown
## Phase 2 native adapters

| Host | Adapter | Install or activation | Tier |
| --- | --- | --- | --- |
| Codex App/CLI | `.codex-plugin/plugin.json` | `codex plugin marketplace add slwu21/delivery-agent` then `codex plugin add delivery-agent@delivery-agent` | Orchestrated when isolated subagents and Python are enabled |
| Claude Code | `.claude-plugin/plugin.json` | `/plugin marketplace add slwu21/delivery-agent` then `/plugin install delivery-agent@delivery-agent` | Orchestrated when isolated subagents and local commands are enabled |
| GitHub Copilot CLI | `.github/plugin/plugin.json` | `copilot plugin marketplace add slwu21/delivery-agent` then `copilot plugin install delivery-agent@delivery-agent` | Assisted |
| Gemini CLI | `gemini-extension.json` | `gemini extensions install https://github.com/slwu21/delivery-agent` | Assisted |
| Antigravity | `gemini-extension.json` | `agy plugin install https://github.com/slwu21/delivery-agent` | Assisted |
| Devin CLI | `.devin-plugin/plugin.json` | `devin plugins install slwu21/delivery-agent` | Assisted |
| Qoder | `.qoder-plugin/plugin.json` | Run from this checkout or copy `.qoder/rules/delivery-agent.md` into a target project | Assisted |
| OpenClaw | `.openclaw/skills` | Copy `.openclaw/skills/*` into `~/.openclaw/skills/` | Instruction |
| Swival | `skills` | `swival skills add --global https://github.com/slwu21/delivery-agent`, then `swival skills add delivery-agent` | Instruction |

OpenClaw and Swival remain instruction tier until their local-process and isolated-role capabilities are verified. Assisted hosts may run the shared Python scripts but must not describe same-context or sequential review as independent review.
````

- [ ] **Step 6: Run documentation tests**

Run:

```bash
python3 -m unittest tests.integration.test_spec_contracts.SpecificationContractTests.test_portability_docs_cover_every_supported_host tests.integration.test_spec_contracts.SpecificationContractTests.test_phase_two_docs_do_not_overclaim_unverified_hosts -v
```

Expected: both tests pass.

- [ ] **Step 7: Commit Phase 2 documentation**

```bash
git add README.md docs/agent-portability.md tests/integration/test_spec_contracts.py docs/superpowers/plans/2026-07-12-native-plugin-adapters-phase-2.md
git commit -m "docs: add native agent installation"
```

---

### Task 5: Full Phase 2 Verification

**Files:**
- Modify only if verification exposes a Phase 2 defect.

**Interfaces:**
- Consumes: all Phase 2 manifests, generators, generated packages, documentation, and tests.
- Produces: a clean repository with synchronized native adapters and no unsupported capability claims.

- [ ] **Step 1: Run generator checks**

```bash
python3 scripts/generate_adapters.py --check
python3 scripts/build_openclaw_skills.py --check
```

Expected: both exit 0 with no output.

- [ ] **Step 2: Parse every Phase 2 JSON manifest**

```bash
python3 -m json.tool .claude-plugin/marketplace.json >/dev/null
python3 -m json.tool .claude-plugin/plugin.json >/dev/null
python3 -m json.tool .github/plugin/marketplace.json >/dev/null
python3 -m json.tool .github/plugin/plugin.json >/dev/null
python3 -m json.tool gemini-extension.json >/dev/null
python3 -m json.tool .devin-plugin/plugin.json >/dev/null
python3 -m json.tool .qoder-plugin/plugin.json >/dev/null
```

Expected: every command exits 0.

- [ ] **Step 3: Run the complete test suite**

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

Expected: the existing 48 tests plus 12 new Phase 2 tests pass, for 60 total.

- [ ] **Step 4: Validate the existing Codex install path**

Use a fresh temporary `CODEX_HOME` and run:

```bash
TEMP_CODEX_HOME=$(mktemp -d /tmp/delivery-agent-phase2.XXXXXX)
CODEX_HOME="$TEMP_CODEX_HOME" codex plugin marketplace add . --json
CODEX_HOME="$TEMP_CODEX_HOME" codex plugin add delivery-agent@delivery-agent --json
```

Expected: marketplace registration and plugin installation both exit 0 with version `0.1.0`. Never use the user's real Codex configuration for this test.

- [ ] **Step 5: Inspect repository state**

```bash
git diff --check
git status --short
git log --oneline --decorate -6
```

Expected: no diff errors, clean working tree, and four Phase 2 implementation commits after the Phase 1 head.
