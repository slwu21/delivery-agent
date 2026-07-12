# Portable Core Phase 1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a platform-independent Delivery Agent core, an instruction-host capability matrix, deterministic adapter generation, honest instruction-tier fallbacks, and portability documentation without weakening the existing Codex workflow.

**Architecture:** `core/delivery-agent.md` becomes the canonical compact contract for instruction hosts. `adapters/hosts.json` declares every Phase 1 host and its generated adapter path; `scripts/generate_adapters.py` renders those files deterministically and supports a read-only `--check` mode. Existing detailed skills remain authoritative for skill-capable hosts, but no longer hard-require Superpowers.

**Tech Stack:** Python 3.10+ standard library, JSON, Markdown, existing `unittest` suite.

## Global Constraints

- Phase 1 supports instruction-tier adapters only; native plugin and runtime adapters remain Phase 2 and Phase 3 work.
- Superpowers is an optional enhancement, never a hard dependency.
- Instruction-tier hosts must not claim automatic orchestration, role isolation, resumability, or independent verification.
- The human commit boundary remains unconditional on every host.
- Generated adapter files are committed and must match `python3 scripts/generate_adapters.py --check`.
- Do not add Python or Node dependencies.
- Keep existing Codex marketplace installation working.
- Use `@slwu21/delivery-agent` only in future npm work; Phase 1 does not add or publish `package.json`.

---

### Task 1: Canonical Core and Phase 1 Capability Matrix

**Files:**
- Create: `core/delivery-agent.md`
- Create: `adapters/hosts.json`
- Create: `tests/portability/__init__.py`
- Create: `tests/portability/test_capability_matrix.py`

**Interfaces:**
- Consumes: approved tier definitions from `docs/superpowers/specs/2026-07-12-multi-agent-portability-design.md`.
- Produces: `core/delivery-agent.md` and a JSON object with `schema_version: 1` and `hosts: list[Host]`. Each `Host` has `id`, `display_name`, `distribution`, `skills`, `commands`, `hooks`, `subagents`, `local_processes`, `tier`, `adapter`, and `format`.

- [ ] **Step 1: Write the failing capability tests**

Create an empty `tests/portability/__init__.py` and add `tests/portability/test_capability_matrix.py`:

```python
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
```

- [ ] **Step 2: Run the tests and observe the missing-file failure**

Run:

```bash
python3 -m unittest tests.portability.test_capability_matrix -v
```

Expected: ERROR with `FileNotFoundError` for `adapters/hosts.json`.

- [ ] **Step 3: Create the canonical core**

Create `core/delivery-agent.md` with exactly:

```markdown
# Delivery Agent Portable Contract

Use this workflow for software changes that require planning, implementation, review, verification, or handoff.

## Capability Tier

This file provides instruction-tier guidance. It does not provide independent review, isolated subagents, automatic orchestration, or resumable state by itself. Use native host skills, local Python scripts, and isolated subagents when they are available. If they are unavailable, disclose the limitation before execution and never describe sequential self-review as independent verification.

Superpowers is optional. When compatible Superpowers skills are installed, they may strengthen brainstorming, planning, TDD, debugging, review, and verification. Their absence never removes the gates below.

## Delivery Gates

1. Discover the repository instructions and trace the affected flow before editing.
2. Write requirements, scope boundaries, observable acceptance criteria, conditional artifacts, and a dependency-aware task DAG.
3. Obtain explicit human approval before implementation.
4. Implement dependency-ready tasks with tests observed failing before production code.
5. Keep implementer, specification reviewer, quality reviewer, and verifier roles separate whenever isolated contexts exist.
6. Repair every finding and repeat specification review, quality review, and verification.
7. Validate required artifacts and generate the development summary.
8. Stop at `READY_FOR_HUMAN_COMMIT`.

## Required Evidence

- Record exact commands, exit codes, and acceptance results.
- Database work requires distinct upgrade and rollback files plus validation evidence.
- Operational work requires operations documentation.
- Unavailable frontend source requires a frontend handoff and cannot be declared implemented.
- Missing evidence is a failed gate, not a follow-up.

## Safety Boundary

The normal workflow must never commit, push, publish, or deploy. It must never perform destructive operations or production mutations. These actions require a separate explicit request outside Delivery Agent, and Delivery Agent still stops at the human commit gate.

Urgency, emergency authority, economic loss, green CI, or accepted risk never waive approval, evidence, artifact, role-separation, or verification requirements.
```

- [ ] **Step 4: Create the Phase 1 host matrix**

Create `adapters/hosts.json`:

```json
{
  "schema_version": 1,
  "hosts": [
    {"id":"generic","display_name":"Generic agents","distribution":"repository instructions","skills":false,"commands":false,"hooks":false,"subagents":false,"local_processes":false,"tier":"instruction","adapter":"AGENTS.md","format":"plain"},
    {"id":"cursor","display_name":"Cursor","distribution":"copied rule","skills":false,"commands":false,"hooks":false,"subagents":false,"local_processes":false,"tier":"instruction","adapter":".cursor/rules/delivery-agent.mdc","format":"cursor"},
    {"id":"windsurf","display_name":"Windsurf","distribution":"copied rule","skills":false,"commands":false,"hooks":false,"subagents":false,"local_processes":false,"tier":"instruction","adapter":".windsurf/rules/delivery-agent.md","format":"plain"},
    {"id":"cline","display_name":"Cline","distribution":"copied rule","skills":false,"commands":false,"hooks":false,"subagents":false,"local_processes":false,"tier":"instruction","adapter":".clinerules/delivery-agent.md","format":"plain"},
    {"id":"kiro","display_name":"Kiro","distribution":"copied rule","skills":false,"commands":false,"hooks":false,"subagents":false,"local_processes":false,"tier":"instruction","adapter":".kiro/steering/delivery-agent.md","format":"kiro"},
    {"id":"qoder","display_name":"Qoder","distribution":"copied rule","skills":false,"commands":false,"hooks":false,"subagents":false,"local_processes":false,"tier":"instruction","adapter":".qoder/rules/delivery-agent.md","format":"plain"},
    {"id":"github-copilot-chat","display_name":"GitHub Copilot Chat","distribution":"repository instructions","skills":false,"commands":false,"hooks":false,"subagents":false,"local_processes":false,"tier":"instruction","adapter":".github/copilot-instructions.md","format":"plain"},
    {"id":"antigravity","display_name":"Antigravity","distribution":"copied rule","skills":false,"commands":false,"hooks":false,"subagents":false,"local_processes":false,"tier":"instruction","adapter":".agents/rules/delivery-agent.md","format":"plain"},
    {"id":"vscode-codex","display_name":"VS Code Codex extension","distribution":"repository instructions","skills":false,"commands":false,"hooks":false,"subagents":false,"local_processes":false,"tier":"instruction","adapter":"AGENTS.md","format":"plain"},
    {"id":"codewhale","display_name":"CodeWhale","distribution":"repository instructions","skills":false,"commands":false,"hooks":false,"subagents":false,"local_processes":false,"tier":"instruction","adapter":"AGENTS.md","format":"plain"},
    {"id":"junie","display_name":"JetBrains Junie","distribution":"repository instructions","skills":false,"commands":false,"hooks":false,"subagents":false,"local_processes":false,"tier":"instruction","adapter":"AGENTS.md","format":"plain"},
    {"id":"amp","display_name":"Amp","distribution":"repository instructions","skills":false,"commands":false,"hooks":false,"subagents":false,"local_processes":false,"tier":"instruction","adapter":"AGENTS.md","format":"plain"},
    {"id":"jules","display_name":"Jules","distribution":"repository instructions","skills":false,"commands":false,"hooks":false,"subagents":false,"local_processes":false,"tier":"instruction","adapter":"AGENTS.md","format":"plain"},
    {"id":"zed","display_name":"Zed","distribution":"repository instructions","skills":false,"commands":false,"hooks":false,"subagents":false,"local_processes":false,"tier":"instruction","adapter":"AGENTS.md","format":"plain"},
    {"id":"aider","display_name":"Aider","distribution":"repository instructions","skills":false,"commands":false,"hooks":false,"subagents":false,"local_processes":false,"tier":"instruction","adapter":"AGENTS.md","format":"plain"}
  ]
}
```

- [ ] **Step 5: Run the capability tests**

Run:

```bash
python3 -m unittest tests.portability.test_capability_matrix -v
```

Expected: 4 tests pass.

- [ ] **Step 6: Commit the canonical contract and matrix**

```bash
git add core/delivery-agent.md adapters/hosts.json tests/portability docs/superpowers/plans/2026-07-12-portable-core-phase-1.md
git commit -m "feat: add portable delivery contract"
```

---

### Task 2: Deterministic Adapter Generator

**Files:**
- Create: `adapters/templates/plain.md`
- Create: `adapters/templates/cursor.md`
- Create: `adapters/templates/kiro.md`
- Create: `scripts/generate_adapters.py`
- Create: `tests/portability/test_adapter_generation.py`

**Interfaces:**
- Consumes: `core/delivery-agent.md` and `adapters/hosts.json`.
- Produces: `render_outputs(root: Path) -> dict[Path, str]`, `generate(root: Path, check: bool) -> list[Path]`, CLI flags `--check` and `--root`.

- [ ] **Step 1: Write failing generator tests**

Create `tests/portability/test_adapter_generation.py`:

```python
import subprocess
import shutil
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
```

- [ ] **Step 2: Run the test and observe the missing-module failure**

Run:

```bash
python3 -m unittest tests.portability.test_adapter_generation -v
```

Expected: ERROR with `ModuleNotFoundError: No module named 'scripts.generate_adapters'`.

- [ ] **Step 3: Create the adapter templates**

Create `adapters/templates/plain.md`:

```markdown
{{content}}
```

Create `adapters/templates/cursor.md`:

```markdown
---
description: Delivery Agent instruction-tier workflow and safety gates.
globs:
alwaysApply: true
---

{{content}}
```

Create `adapters/templates/kiro.md`:

```markdown
---
title: Delivery Agent instruction-tier workflow
inclusion: always
---

{{content}}
```

- [ ] **Step 4: Implement the generator**

Create `scripts/generate_adapters.py`:

```python
import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def _wrap(root: Path, content: str, output_format: str) -> str:
    template_path = root / "adapters/templates" / f"{output_format}.md"
    if not template_path.is_file():
        raise ValueError(f"unsupported adapter format: {output_format}")
    template = template_path.read_text()
    if template.count("{{content}}") != 1:
        raise ValueError(f"adapter template must contain one content marker: {template_path}")
    return template.replace("{{content}}", content.strip()).rstrip() + "\n"


def render_outputs(root: Path) -> dict[Path, str]:
    core = (root / "core/delivery-agent.md").read_text()
    payload = json.loads((root / "adapters/hosts.json").read_text())
    outputs: dict[Path, str] = {}
    for host in payload["hosts"]:
        path = Path(host["adapter"])
        rendered = _wrap(root, core, host["format"])
        previous = outputs.setdefault(path, rendered)
        if previous != rendered:
            raise ValueError(f"conflicting output for {path}")
    return outputs


def generate(root: Path, check: bool) -> list[Path]:
    stale: list[Path] = []
    for relative, content in sorted(render_outputs(root).items(), key=lambda item: str(item[0])):
        target = root / relative
        if target.exists() and target.read_text() == content:
            continue
        if check:
            stale.append(relative)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content)
    return stale


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate instruction-tier adapters")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    stale = generate(args.root.resolve(), args.check)
    if stale:
        print("stale generated adapters:")
        for path in stale:
            print(path)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

- [ ] **Step 5: Run focused tests and observe the repository-current test fail**

Run:

```bash
python3 -m unittest tests.portability.test_adapter_generation -v
```

Expected: the first two tests pass; `test_repository_generated_files_are_current` fails and lists eight missing adapters.

- [ ] **Step 6: Commit the generator before generated outputs**

```bash
git add adapters/templates scripts/generate_adapters.py tests/portability/test_adapter_generation.py
git commit -m "feat: generate instruction adapters"
```

---

### Task 3: Generate and Verify Instruction Adapters

**Files:**
- Create: `AGENTS.md`
- Create: `.agents/rules/delivery-agent.md`
- Create: `.cursor/rules/delivery-agent.mdc`
- Create: `.windsurf/rules/delivery-agent.md`
- Create: `.clinerules/delivery-agent.md`
- Create: `.kiro/steering/delivery-agent.md`
- Create: `.qoder/rules/delivery-agent.md`
- Create: `.github/copilot-instructions.md`

**Interfaces:**
- Consumes: `scripts/generate_adapters.py`, `core/delivery-agent.md`, and `adapters/hosts.json`.
- Produces: exactly eight committed generated files whose content is reproducible by the generator.

- [ ] **Step 1: Generate all Phase 1 adapters**

Run:

```bash
python3 scripts/generate_adapters.py
```

Expected: exit 0 and eight files are created.

- [ ] **Step 2: Verify generator check mode and tests**

Run:

```bash
python3 scripts/generate_adapters.py --check
python3 -m unittest tests.portability.test_adapter_generation -v
```

Expected: check exits 0 and all 3 generator tests pass.

- [ ] **Step 3: Verify generated content does not overclaim**

Run:

```bash
rg -n "does not provide independent review|never commit, push, publish, or deploy" AGENTS.md .agents/rules .cursor/rules .windsurf/rules .clinerules .kiro/steering .qoder/rules .github/copilot-instructions.md
```

Expected: both limitation and safety phrases appear in every generated adapter.

- [ ] **Step 4: Commit generated adapters**

```bash
git add AGENTS.md .agents/rules .cursor/rules .windsurf/rules .clinerules .kiro/steering .qoder/rules .github/copilot-instructions.md
git commit -m "feat: add instruction host adapters"
```

---

### Task 4: Make Superpowers Optional in Detailed Skills

**Files:**
- Modify: `skills/orchestrating-delivery/SKILL.md`
- Modify: `skills/planning-delivery/SKILL.md`
- Modify: `skills/executing-delivery/SKILL.md`
- Modify: `skills/auditing-delivery/SKILL.md`
- Modify: `tests/integration/test_spec_contracts.py`

**Interfaces:**
- Consumes: `core/delivery-agent.md` tier definitions.
- Produces: detailed skills that work without Superpowers and may use compatible Superpowers skills only when installed.

- [ ] **Step 1: Add failing optional-dependency contract tests**

Append to `SpecificationContractTests` in `tests/integration/test_spec_contracts.py`:

```python
    def test_superpowers_is_optional_across_delivery_skills(self):
        skill_paths = sorted(Path("skills").glob("*/SKILL.md"))
        combined = "\n".join(path.read_text() for path in skill_paths)
        self.assertNotIn("REQUIRED SUB-SKILLS", combined)
        self.assertIn("Superpowers is optional", combined)
        self.assertIn("instruction", Path("skills/orchestrating-delivery/SKILL.md").read_text())

    def test_readme_does_not_require_superpowers(self):
        readme = Path("README.md").read_text()
        self.assertNotIn("[Superpowers](https://github.com/obra/superpowers) installed", readme)
```

- [ ] **Step 2: Run the focused contract tests and observe failure**

Run:

```bash
python3 -m unittest tests.integration.test_spec_contracts.SpecificationContractTests.test_superpowers_is_optional_across_delivery_skills tests.integration.test_spec_contracts.SpecificationContractTests.test_readme_does_not_require_superpowers -v
```

Expected: both tests fail against the current hard dependency wording.

- [ ] **Step 3: Add capability-tier routing to the orchestrator**

Insert after `## Core Rule` in `skills/orchestrating-delivery/SKILL.md`:

```markdown
## Capability Tier

Read the active host adapter or `AGENTS.md` before starting. Use orchestrated mode only when isolated subagents and local Python processes are available. Use assisted mode when scripts run but independent roles cannot be proven. On instruction-tier hosts, disclose that the host does not provide automatic orchestration, resumable state, or independent review; guide the workflow without claiming those guarantees.

Superpowers is optional. Reuse compatible Superpowers skills when installed, but enforce this plugin's approval, TDD, review, verification, evidence, and human commit gates without them.
```

- [ ] **Step 4: Replace the planning hard dependency**

Replace the `**REQUIRED SUB-SKILLS:**` line in `skills/planning-delivery/SKILL.md` with:

```markdown
Superpowers is optional. When available, use its brainstorming and writing-plans skills. Otherwise perform the discovery, one-question-at-a-time clarification, alternatives, reviewed design, and exact implementation planning defined below before implementation.
```

- [ ] **Step 5: Replace the execution hard dependency**

Replace the `**REQUIRED SUB-SKILLS:**` line in `skills/executing-delivery/SKILL.md` with:

```markdown
Superpowers is optional. When available, use its subagent-driven-development, test-driven-development, and systematic-debugging skills. Otherwise enforce the same failing-test-first cycle, root-cause debugging, dependency scheduling, and fresh-role review contracts directly. A host without isolated subagents runs serially and must disclose that independent review is unavailable.
```

- [ ] **Step 6: Add the optional enhancement statement to auditing**

Insert before `## Separate Gates` in `skills/auditing-delivery/SKILL.md`:

```markdown
## Capability Tier

Superpowers is optional. Use compatible review and verification skills when installed. Without isolated reviewer and verifier contexts, label the result assisted rather than independent, preserve all artifact and evidence checks, and require human independent review before `READY_FOR_HUMAN_COMMIT`.
```

- [ ] **Step 7: Run the skill contract test**

Run:

```bash
python3 -m unittest tests.integration.test_spec_contracts.SpecificationContractTests.test_superpowers_is_optional_across_delivery_skills -v
```

Expected: PASS.

- [ ] **Step 8: Commit the portable skill changes**

Stage only the four skills and the new test; leave README for Task 5:

```bash
git add skills/orchestrating-delivery/SKILL.md skills/planning-delivery/SKILL.md skills/executing-delivery/SKILL.md skills/auditing-delivery/SKILL.md tests/integration/test_spec_contracts.py
git commit -m "feat: make delivery skills host portable"
```

---

### Task 5: Portability Documentation and Full Verification

**Files:**
- Create: `docs/agent-portability.md`
- Modify: `README.md`
- Modify: `tests/integration/test_spec_contracts.py`

**Interfaces:**
- Consumes: the Phase 1 host matrix, generated adapter paths, and tier limitations.
- Produces: user-facing support/install guidance and documentation-to-matrix contract tests.

- [ ] **Step 1: Add a failing documentation coverage test**

Append to `SpecificationContractTests`:

```python
    def test_portability_docs_cover_every_phase_one_host(self):
        matrix = json.loads(Path("adapters/hosts.json").read_text())
        portability = Path("docs/agent-portability.md").read_text()
        for host in matrix["hosts"]:
            with self.subTest(host=host["id"]):
                self.assertIn(host["display_name"], portability)
                self.assertIn(host["adapter"], portability)
        self.assertIn("Instruction tier", portability)
        self.assertIn("does not provide independent review", portability)
```

Add `import json` beside the existing imports at the top of the file.

- [ ] **Step 2: Run the focused test and observe the missing-document failure**

Run:

```bash
python3 -m unittest tests.integration.test_spec_contracts.SpecificationContractTests.test_portability_docs_cover_every_phase_one_host -v
```

Expected: ERROR with `FileNotFoundError` for `docs/agent-portability.md`.

- [ ] **Step 3: Create detailed portability documentation**

Create `docs/agent-portability.md` with:

```markdown
# Agent Portability

Delivery Agent keeps detailed workflow skills in `skills/`, a compact portable contract in `core/delivery-agent.md`, and generated instruction adapters for hosts that do not expose compatible skill or subagent APIs.

## Support tiers

### Orchestrated tier

Requires isolated subagents and local Python processes. It can provide resumable state, role isolation, independent reviews, verification, repair loops, and the human commit handoff.

### Assisted tier

Can run skills or local scripts but cannot prove isolated roles. It must label reviews as assisted and require human independent review before handoff.

### Instruction tier

Loads workflow guidance only. It does not provide independent review, isolated subagents, automatic orchestration, or resumable state.

## Phase 1 adapters

| Host | Adapter | Install or activation |
| --- | --- | --- |
| Generic agents | `AGENTS.md` | Run from this repository or copy into a target project. |
| Cursor | `.cursor/rules/delivery-agent.mdc` | Copy into the target project's `.cursor/rules/`. |
| Windsurf | `.windsurf/rules/delivery-agent.md` | Copy into the target project's `.windsurf/rules/`. |
| Cline | `.clinerules/delivery-agent.md` | Copy into the target project's `.clinerules/`. |
| Kiro | `.kiro/steering/delivery-agent.md` | Copy into project or global Kiro steering. |
| Qoder | `.qoder/rules/delivery-agent.md` | Copy into the target project's `.qoder/rules/`. |
| GitHub Copilot Chat | `.github/copilot-instructions.md` | Copy into the target repository. |
| Antigravity | `.agents/rules/delivery-agent.md` | Copy into the target workspace's `.agents/rules/`. |
| VS Code Codex extension | `AGENTS.md` | Use at repository root or copy to `~/.codex/AGENTS.md`. |
| CodeWhale | `AGENTS.md` | Use at repository root. |
| JetBrains Junie | `AGENTS.md` | Select it as the project Guidelines Path. |
| Amp | `AGENTS.md` | Use at repository root or in Amp's global instruction location. |
| Jules | `AGENTS.md` | Use at repository root. |
| Zed | `AGENTS.md` | Use at the worktree root. |
| Aider | `AGENTS.md` | Load as the project's instruction file. |

All Phase 1 entries are instruction tier. They preserve planning, evidence, artifact, and safety guidance but cannot claim the full Codex plugin guarantees.

## Maintenance

Edit `core/delivery-agent.md`, then run:

```bash
python3 scripts/generate_adapters.py
python3 scripts/generate_adapters.py --check
```

Do not hand-edit generated adapters. Native plugin manifests and runtime adapters arrive in Phases 2 and 3.
```

- [ ] **Step 4: Update README positioning and prerequisites**

Replace the opening description with:

```markdown
Agent-portable development delivery orchestration with capability-aware planning, implementation, review, verification, resumable evidence, and a human commit handoff.
```

Remove the Superpowers prerequisite bullet and add below the remaining prerequisites:

```markdown
- Optional: [Superpowers](https://github.com/obra/superpowers) for enhanced planning, TDD, debugging, review, and verification workflows.
```

Insert before `## Installation`:

```markdown
## Support

| Tier | Hosts | Guarantees |
| --- | --- | --- |
| Orchestrated | Codex App/CLI with multi-agent and Python enabled | Resumable orchestration, isolated roles, independent reviews, verification, and repair loops. |
| Instruction | Cursor, Windsurf, Cline, Kiro, Qoder rules, Copilot Chat, Antigravity rules, VS Code Codex, CodeWhale, Junie, Amp, Jules, Zed, Aider, and generic `AGENTS.md` readers | Workflow and safety guidance only; no automatic orchestration or independent-review guarantee. |

See [Agent portability](docs/agent-portability.md) for adapter paths, activation instructions, and limitations. Native plugin and runtime adapters for additional hosts are planned for later phases.
```

After `### First use`, add:

```markdown
### Instruction-tier hosts

Use the matching generated adapter listed in [Agent portability](docs/agent-portability.md). These adapters guide the workflow but do not provide independent review or resumable orchestration by themselves.
```

- [ ] **Step 5: Run documentation and optional-dependency tests**

Run:

```bash
python3 -m unittest tests.integration.test_spec_contracts.SpecificationContractTests.test_portability_docs_cover_every_phase_one_host tests.integration.test_spec_contracts.SpecificationContractTests.test_readme_does_not_require_superpowers -v
```

Expected: both tests pass.

- [ ] **Step 6: Run all Phase 1 and regression verification**

Run:

```bash
python3 scripts/generate_adapters.py --check
python3 -m unittest discover -s tests -p 'test_*.py' -v
git diff --check
```

Expected: adapter check exits 0, all 48 tests pass, and `git diff --check` exits 0.

- [ ] **Step 7: Commit documentation and final tests**

```bash
git add README.md docs/agent-portability.md tests/integration/test_spec_contracts.py
git commit -m "docs: document portable agent support"
```

- [ ] **Step 8: Review the complete Phase 1 diff**

Run:

```bash
git status --short
git log --oneline --decorate -6
python3 scripts/generate_adapters.py --check
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

Expected: clean working tree, five Phase 1 commits after the design commit, generated adapters current, and all 48 tests passing.
