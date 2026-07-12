# Codex Installation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make `slwu21/delivery-agent` directly installable as a Codex Git Marketplace and document installation, verification, updating, and first use.

**Architecture:** The repository root remains the Codex plugin. A new `.agents/plugins/marketplace.json` advertises that root with a relative `./` URL source, matching the self-contained structure used by `obra/superpowers`; `README.md` exposes the supported Codex CLI and App workflows.

**Tech Stack:** Codex plugin manifest JSON, Codex CLI, Markdown, Python 3.10+.

## Global Constraints

- Support Codex only; do not add Claude Code, OpenCode, or other harness instructions.
- Marketplace name, display name, and plugin name are `delivery-agent`, `Delivery Agent`, and `delivery-agent` respectively.
- Plugin source is `{ "source": "url", "url": "./" }`.
- Installation and authentication policies are `AVAILABLE` and `ON_INSTALL`.
- Preserve the existing plugin at the repository root.

---

### Task 1: Self-contained Codex Marketplace and installation guide

**Files:**
- Create: `.agents/plugins/marketplace.json`
- Modify: `README.md`
- Test: existing JSON validation and Python test suite

**Interfaces:**
- Consumes: `.codex-plugin/plugin.json` with plugin name `delivery-agent`; GitHub repository `slwu21/delivery-agent` on branch `main`.
- Produces: a Git marketplace named `delivery-agent` and documented selectors `delivery-agent@delivery-agent`.

- [ ] **Step 1: Add the Marketplace manifest**

Create `.agents/plugins/marketplace.json` with exactly:

```json
{
  "name": "delivery-agent",
  "interface": {
    "displayName": "Delivery Agent"
  },
  "plugins": [
    {
      "name": "delivery-agent",
      "source": {
        "source": "url",
        "url": "./"
      },
      "policy": {
        "installation": "AVAILABLE",
        "authentication": "ON_INSTALL"
      },
      "category": "Developer Tools"
    }
  ]
}
```

- [ ] **Step 2: Add the Codex installation guide**

Insert an `Installation` section after the project introduction in `README.md`. It must contain:

````markdown
## Installation

### Prerequisites

- A current Codex App or Codex CLI release with plugin support.
- Git access to GitHub.
- Python 3.10 or newer.
- [Superpowers](https://github.com/obra/superpowers) installed.

### Codex CLI

Register this repository as a Git marketplace:

```bash
codex plugin marketplace add slwu21/delivery-agent --ref main
```

Install Delivery Agent from the registered marketplace:

```bash
codex plugin add delivery-agent@delivery-agent
```

Start a new Codex task after installation so the plugin skills are loaded.

### Codex App

After registering the marketplace with the CLI command above, open **Plugins** in the Codex sidebar, find **Delivery Agent**, click **+**, and follow the prompts. Start a new task after installation.

### Verify the installation

```bash
codex plugin marketplace list
codex plugin list --marketplace delivery-agent
```

Both commands should list `delivery-agent`.

### Update

Refresh the Git marketplace snapshot, then reinstall the plugin:

```bash
codex plugin marketplace upgrade delivery-agent
codex plugin add delivery-agent@delivery-agent
```

Start a new Codex task to load the updated version.

### First use

Invoke the plugin explicitly in a new task:

```text
@delivery-agent Implement this requirement, run independent review and verification, and stop at the human commit gate.
```
````

- [ ] **Step 3: Validate JSON and plugin structure**

Run:

```bash
python3 -m json.tool .agents/plugins/marketplace.json >/dev/null
python3 -m json.tool .codex-plugin/plugin.json >/dev/null
python3 /Users/ilin/.codex/skills/.system/plugin-creator/scripts/validate_plugin.py .
```

Expected: both JSON commands exit 0 and plugin validation reports success.

- [ ] **Step 4: Validate documented CLI commands**

Run:

```bash
codex plugin marketplace add --help
codex plugin add --help
codex plugin marketplace list --help
codex plugin list --help
codex plugin marketplace upgrade --help
```

Expected: every command exits 0 and exposes the documented subcommand/options.

- [ ] **Step 5: Run regression checks**

Run:

```bash
git diff --check
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

Expected: `git diff --check` exits 0 and all 38 tests pass.

- [ ] **Step 6: Review the final diff**

Run:

```bash
git diff -- README.md .agents/plugins/marketplace.json
```

Expected: only the approved Marketplace manifest and Codex installation guide are present.
