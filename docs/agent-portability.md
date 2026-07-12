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
