# Codex Installation Design

## Goal

Make `slwu21/delivery-agent` installable directly from GitHub in Codex, using the same self-contained Git Marketplace layout as `obra/superpowers`.

## Repository Structure

Keep the existing plugin at the repository root and add `.agents/plugins/marketplace.json`. The marketplace contains one `delivery-agent` entry whose URL source is `./`, so the repository root remains the plugin source and no directory move is required.

## Installation Documentation

Add an `Installation` section to `README.md` with:

1. Prerequisites: a current Codex App or Codex CLI, Git access to GitHub, Python 3.10+, and Superpowers installed.
2. Codex CLI commands to register `slwu21/delivery-agent` at `main` and install `delivery-agent` from the repository marketplace.
3. Codex App guidance to install the registered marketplace plugin from the Plugins screen.
4. Verification with `codex plugin marketplace list` and `codex plugin list`.
5. Update guidance: refresh the marketplace source and reinstall the plugin, using only commands supported by the installed Codex CLI.
6. A first-use example invoking `@delivery-agent` in a new task.

## Marketplace Metadata

- Marketplace name: `delivery-agent`
- Display name: `Delivery Agent`
- Plugin name: `delivery-agent`
- Source: `{ "source": "url", "url": "./" }`
- Installation policy: `AVAILABLE`
- Authentication policy: `ON_INSTALL`
- Category: `Developer Tools`

## Validation

- Parse both JSON manifests successfully.
- Validate the plugin with the bundled `plugin-creator` validator.
- Confirm every documented CLI command exists in `codex ... --help` output.
- Check README code blocks and repository URLs.
- Run the existing Python test suite to ensure the documentation/configuration change does not affect behavior.

## Scope

This change supports Codex only. Claude Code, OpenCode, and other harnesses are intentionally deferred.
