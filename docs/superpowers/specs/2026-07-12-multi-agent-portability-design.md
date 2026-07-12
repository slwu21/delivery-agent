# Multi-Agent Portability Design

## Goal

Turn Delivery Agent from a Codex-first plugin into an agent-portable delivery system using the same distribution pattern demonstrated by `DietrichGebert/ponytail`: one portable behavioral core, thin host-native adapters, instruction-file fallbacks, GitHub installation, and npm distribution for runtime-based hosts.

The design preserves Delivery Agent's safety guarantees. A host may advertise only the guarantees it can enforce. Missing subagent, hook, command, or persistent-state capabilities cause an explicit downgrade instead of a false full-support claim.

## Reference Model

Ponytail keeps canonical skills in `skills/` and adds host-specific manifests, runtime adapters, rule files, and an `AGENTS.md` fallback. Delivery Agent follows that structural principle without copying Ponytail's product behavior or implementation code.

The key differences are:

- Delivery Agent coordinates multiple roles instead of injecting one behavioral ruleset.
- Delivery Agent requires resumable state, artifact validation, independent reviews, and a human commit boundary.
- Adapter capability declarations therefore determine which guarantees are enforceable on each host.

## Architectural Principles

1. **One behavioral source:** platform-independent requirements live in `core/delivery-agent.md`; detailed reusable skills remain in `skills/`.
2. **Thin adapters:** native plugin manifests point at shared skills and scripts. Rule-only files contain generated compact guidance, not independently maintained behavior.
3. **Capability-based execution:** adapters declare skills, commands, hooks, subagents, and local-process support. The orchestrator selects the strongest valid execution tier.
4. **Honest degradation:** instruction-only hosts must not claim independent review, automatic role isolation, or resumable orchestration.
5. **Superpowers is optional:** hosts may reuse compatible Superpowers skills when installed; Delivery Agent includes its own planning, TDD, review, verification, and handoff requirements.
6. **Human commit boundary remains universal:** no adapter may commit, push, publish, deploy, or mutate production as part of the normal delivery flow.
7. **Generated copies are tested:** platform rule files are generated from the canonical core and fail CI when stale.

## Canonical Repository Structure

```text
delivery-agent/
├── core/
│   └── delivery-agent.md
├── skills/
│   ├── orchestrating-delivery/
│   ├── planning-delivery/
│   ├── executing-delivery/
│   └── auditing-delivery/
├── adapters/
│   ├── hosts.json
│   └── templates/
├── scripts/
│   ├── generate_adapters.py
│   ├── task_state.py
│   ├── check_artifacts.py
│   └── build_summary.py
├── .agents/
├── .claude-plugin/
├── .codex-plugin/
├── .cursor/rules/
├── .devin-plugin/
├── .github/plugin/
├── .kiro/steering/
├── .opencode/
├── .qoder-plugin/
├── .qoder/rules/
├── .windsurf/rules/
├── .clinerules/
├── pi-extension/
├── gemini-extension.json
├── plugin.yaml
├── opencode.json
├── package.json
├── AGENTS.md
└── tests/portability/
```

## Capability Model

`adapters/hosts.json` is the machine-readable compatibility contract. Each host entry declares:

- `distribution`: Git marketplace, Git extension, npm package, copied rule, or repository instructions.
- `skills`: whether the host discovers `SKILL.md` files.
- `commands`: whether named commands can invoke workflows.
- `hooks`: whether lifecycle hooks can inject or validate context.
- `subagents`: whether isolated worker/reviewer/verifier contexts are available.
- `local_processes`: whether Python state and validation scripts can run.
- `tier`: `orchestrated`, `assisted`, or `instruction`.

The declared tier must match the capabilities:

### Orchestrated

Requires skills, local processes, and isolated subagent contexts. Supports planning approval, resumable state, dependency-aware execution, independent specification review, quality review, independent verification, automatic repair loops, and the human commit handoff.

### Assisted

Supports skills or commands and local scripts, but cannot prove isolated role execution. It may plan, execute, persist state, validate artifacts, and guide sequential review. Output must state that independent review guarantees are unavailable on that host.

### Instruction

Loads only generated instructions. It provides the workflow, safety boundary, artifact expectations, and manual commands. It must not claim automatic orchestration, role isolation, resumability, or independent verification.

## Host Matrix

Initial adapters cover the same broad host families as Ponytail.

| Host | Adapter | Maximum tier |
| --- | --- | --- |
| Codex App/CLI | `.codex-plugin`, `.agents/plugins`, shared skills/scripts | Orchestrated when multi-agent is enabled |
| Claude Code | `.claude-plugin`, shared skills and commands/hooks where supported | Orchestrated when subagents and local commands are enabled |
| GitHub Copilot CLI | `.github/plugin`, shared skills/commands | Assisted or orchestrated according to runtime subagent support |
| Gemini CLI | `gemini-extension.json`, `AGENTS.md`, shared skills/commands | Assisted; orchestrated only when isolated agents are available |
| Antigravity | Gemini extension or `.agents/rules` | Assisted or instruction |
| OpenCode | npm/runtime plugin plus shared skills/scripts | Assisted; orchestrated only with verified isolated-agent APIs |
| Pi | `pi-extension`, shared skills/scripts | Assisted; orchestrated only with a compatible subagent extension |
| Hermes Agent | `plugin.yaml`, Python entry point, shared skills | Assisted; orchestrated only with isolated-agent support |
| Devin CLI | `.devin-plugin`, shared skills | Assisted or orchestrated according to host capabilities |
| Qoder | `.qoder-plugin`, `.qoder/rules`, hooks template, shared skills | Assisted; instruction fallback |
| OpenClaw | generated skill packages or repository copy | Assisted |
| Swival | shared skill collection plus `AGENTS.md` | Assisted or instruction |
| Cursor | `.cursor/rules` | Instruction |
| Windsurf | `.windsurf/rules` | Instruction |
| Cline | `.clinerules` | Instruction |
| Kiro | `.kiro/steering` | Instruction |
| GitHub Copilot Chat | `.github/copilot-instructions.md` | Instruction |
| VS Code Codex extension | `AGENTS.md` | Instruction |
| CodeWhale | `AGENTS.md` | Instruction |
| JetBrains Junie | `AGENTS.md` guidance path | Instruction |
| Amp | `AGENTS.md` | Instruction |
| Jules | `AGENTS.md` | Instruction |
| Zed | `AGENTS.md` | Instruction |
| Aider and generic agents | `AGENTS.md` or direct skills | Instruction |

No host is promoted to a stronger tier until its adapter has a runnable contract test proving the required capabilities.

## Portable Core Content

`core/delivery-agent.md` defines:

- lifecycle states and legal transitions;
- requirement and plan approval gates;
- task DAG ownership and dependency rules;
- implementer, specification reviewer, quality reviewer, and verifier separation;
- TDD and evidence requirements;
- retry, repair, and repeated-blocker policy;
- required delivery artifacts;
- database and frontend conditional artifacts;
- human commit, push, publication, deployment, destructive-operation, and production-mutation boundaries;
- tier-specific wording and downgrade disclosures.

Existing `skills/*/SKILL.md` files reference this core contract and add role-specific procedures. They must not require Superpowers to be installed. When compatible Superpowers skills exist, the adapter may route to them as an optimization without weakening the core contract.

## Adapter Generation

`scripts/generate_adapters.py` reads the canonical core, `adapters/hosts.json`, and small templates. It generates only deterministic instruction adapters:

- `AGENTS.md`
- `.cursor/rules/delivery-agent.mdc`
- `.windsurf/rules/delivery-agent.md`
- `.clinerules/delivery-agent.md`
- `.kiro/steering/delivery-agent.md`
- `.qoder/rules/delivery-agent.md`
- `.github/copilot-instructions.md`
- `.agents/rules/delivery-agent.md`

Native manifests and runtime code remain hand-maintained because their schemas and event APIs differ, but tests verify that their versions, paths, package name, and declared tiers match the capability matrix.

The generator supports `--check`. In check mode it produces no writes and exits nonzero when a generated file differs from canonical output.

## GitHub Distribution

The existing Codex marketplace remains installable from `slwu21/delivery-agent`. Additional GitHub-native manifests enable host-specific repository installation commands where the host supports them.

README installation sections are generated or tested against the capability matrix. Each section states:

- exact installation commands;
- whether restart or a new task is required;
- the support tier;
- unavailable guarantees;
- update and uninstall commands when the host exposes them.

## npm Distribution

The public package name is `@slwu21/delivery-agent`.

`package.json` contains:

- version synchronized with `.codex-plugin/plugin.json` and other native manifests;
- `main` and `exports` pointing at the OpenCode runtime adapter;
- a public `publishConfig`;
- package file allowlist containing only runtime adapters, shared skills/scripts/core, generated rules required by consumers, metadata, README, and license;
- Pi metadata when the Pi adapter is implemented;
- test, adapter generation, adapter check, and package verification scripts.

`npm pack --dry-run --json` is the authoritative package-content check. Tests reject secrets, development artifacts, resumable `.agent-work` state, generated delivery reports, fixtures not required at runtime, and unexpected files.

The first package publication is manual:

```bash
npm login
npm whoami
npm publish --access public
```

The publishing identity must be `slwu21`. Passwords, two-factor codes, recovery codes, and tokens are never recorded in the repository or shared with an agent.

After the first package exists, npm Trusted Publisher is configured for:

- GitHub owner: `slwu21`
- repository: `delivery-agent`
- workflow: `publish.yml`
- allowed action: `npm publish`

`.github/workflows/publish.yml` uses a GitHub-hosted runner, `id-token: write`, a current supported Node/npm combination, tests, `npm pack --dry-run`, and `npm publish`. It triggers only on `v*` tags. Package and Git tag versions must match before publication.

## Testing Strategy

Portability tests include:

1. Parse every JSON, YAML, TOML, and package manifest.
2. Validate unique plugin/package names, synchronized versions, and correct relative paths.
3. Run adapter generation in `--check` mode.
4. Assert every host in `hosts.json` has documentation and required files.
5. Assert tier declarations do not exceed declared capabilities.
6. Test OpenCode, Pi, and Hermes runtime adapters with host API stubs.
7. Run the existing Python unit and integration suite.
8. Run `npm pack --dry-run --json` and validate the package allowlist.
9. Exercise repository installation commands in isolated temporary configuration directories where the host CLI is locally available.
10. Check README installation commands against locally installed CLI help output or schema fixtures.

## Delivery Phases

### Phase 1: Portable Core and Instruction Adapters

- Create the canonical core and capability matrix.
- Remove Superpowers as a hard requirement from skills and README.
- Build deterministic rule generation and drift tests.
- Add `AGENTS.md` and rule adapters for instruction hosts.
- Document the tier model and install/copy instructions.

Acceptance requires all generated adapters to be current, all existing tests to pass, and no instruction host to claim automated or independent guarantees.

### Phase 2: Native Plugin Manifests

- Add Claude Code, GitHub Copilot CLI, Gemini/Antigravity, Devin, Qoder, OpenClaw, and Swival repository adapters.
- Reuse shared skills/scripts instead of copying behavior.
- Add manifest, version, path, install, and capability contract tests.

Acceptance requires every native manifest to parse and every advertised GitHub installation path to be validated with an available CLI or a schema fixture.

### Phase 3: Runtime Adapters and npm

- Implement OpenCode, Pi, and Hermes runtime adapters.
- Add `@slwu21/delivery-agent` package metadata and content allowlist.
- Add runtime stub tests, package tests, and the OIDC publish workflow.
- Perform the first manual npm publication only after an explicit publish request and successful package review.
- Configure Trusted Publisher after the package exists.

Acceptance requires runtime adapter tests, package-content checks, existing Python tests, and a successful explicit first-publish workflow before automated tag publishing is enabled.

## Error Handling and Safety

- Unknown hosts fall back to `AGENTS.md` and instruction tier.
- Missing Python prevents resumable orchestration; the adapter reports assisted or instruction mode and provides manual artifact steps.
- Missing subagent support prohibits independent-review claims.
- Adapter generation refuses unknown capability keys or invalid tier combinations.
- Runtime adapters fail open only for instruction injection; they must not block the host from starting because an optional enhancement is unavailable.
- Publication never occurs as an implicit implementation step. It requires explicit user authorization after package inspection and verification.

## Documentation

README starts with a compact support matrix, then installation sections grouped by native plugin, runtime package, and instruction-only adapters. `docs/agent-portability.md` contains the detailed file-to-host map, tier definitions, limitations, and maintenance rules.

Every installation example uses the real GitHub repository or `@slwu21/delivery-agent`; no placeholder commands are allowed.

## Out of Scope

- Applying for inclusion in official third-party marketplaces.
- Maintaining separate behavioral forks per host.
- Claiming identical guarantees where host capabilities differ.
- Publishing to npm before explicit authorization and first-package review.
- Long-lived npm tokens in GitHub secrets.
