from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


ALWAYS = {"review", "verification", "development_summary"}
BY_LABEL = {
    "database": {"migration_up", "migration_down"},
    "operations": {"operations"},
    "frontend-handoff": {"frontend_handoff"},
}

TITLE_MARKERS = {
    "review": "# Review",
    "verification": "# Verification",
    "development_summary": "READY_FOR_HUMAN_COMMIT",
    "operations": "# Operations",
    "frontend_handoff": "# Frontend Handoff",
}
REQUIRED_SECTIONS = {
    "review": {
        "## Specification Verdict": "PASS",
        "## Quality Verdict": "PASS",
        "## Findings": None,
        "## Scope and Impact": None,
    },
    "verification": {
        "## Requirement Evidence": None,
        "## Commands and Results": None,
        "## Critical Paths": None,
        "## Verdict": "PASS",
    },
    "development_summary": {
        "## Goals": None,
        "## Changes": None,
        "## Agent Work and Reviews": None,
        "## Verification and Tests": None,
        "## Artifact Index": None,
        "## Risks and Remaining Notes": None,
        "## Intentionally Not Executed": None,
        "## Suggested Commit": None,
    },
    "operations": {
        "## Purpose": None,
        "## Authorization": None,
        "## Invocation": None,
        "## Responses and Metrics": None,
        "## Failure Handling": None,
        "## Rollback": None,
    },
    "frontend_handoff": {
        "## API Contract": None,
        "## Pages and Components": None,
        "## States and Errors": None,
        "## Implementation Order": None,
        "## Acceptance Cases": None,
    },
}
MIGRATION_MARKERS = {
    "migration_up": ("Prerequisites:", "Execution order:", "Validation:", "Risk:"),
    "migration_down": ("Recovery:", "Validation:"),
}


def _section_body(content: str, heading: str) -> str | None:
    lines = content.splitlines()
    try:
        start = next(index for index, line in enumerate(lines) if line == heading)
    except StopIteration:
        return None
    body = []
    for line in lines[start + 1:]:
        if line.lstrip().startswith("#"):
            break
        body.append(line)
    return "\n".join(body).strip()


def _visible_markdown(content: str) -> str:
    without_comments = re.sub(r"<!--.*?-->", "", content, flags=re.DOTALL)
    html_block = re.compile(
        r"<(?P<tag>[A-Za-z][\w:-]*)\b[^>]*>.*?</(?P=tag)\s*>",
        flags=re.DOTALL | re.IGNORECASE,
    )
    while True:
        without_html = html_block.sub("", without_comments)
        if without_html == without_comments:
            break
        without_comments = without_html
    without_fences = re.sub(
        r"(?ms)^\s*(?:```|~~~).*?^\s*(?:```|~~~)\s*$",
        "",
        without_comments,
    )
    return "\n".join(
        line for line in without_fences.splitlines()
        if not line.startswith(("    ", "\t"))
    )


def _without_block_comments(content: str) -> str:
    return re.sub(r"/\*.*?\*/", "", content, flags=re.DOTALL)


def _has_executable_sql(content: str) -> bool:
    without_comments = "\n".join(
        line.split("--", 1)[0] for line in _without_block_comments(content).splitlines()
    )
    without_dollar_literals = re.sub(
        r"\$(?P<tag>[A-Za-z_][A-Za-z0-9_]*)?\$.*?\$(?P=tag)\$",
        "''",
        without_comments,
        flags=re.DOTALL,
    )
    without_literals = re.sub(r"'(?:''|[^'])*'", "''", without_dollar_literals)
    identifier = r'(?:"(?:[^"]|"")+"|[A-Za-z_][A-Za-z0-9_$]*(?:\.[A-Za-z_][A-Za-z0-9_$]*)*)'
    statements = (
        re.compile(rf"^\s*(?:CREATE|DROP)\s+(?:TABLE|INDEX|VIEW|TYPE|SCHEMA|FUNCTION|TRIGGER)\s+{identifier}", re.I),
        re.compile(rf"^\s*ALTER\s+(?:TABLE|INDEX|VIEW|TYPE|SCHEMA|FUNCTION)\s+{identifier}", re.I),
        re.compile(rf"^\s*INSERT\s+INTO\s+{identifier}", re.I),
        re.compile(rf"^\s*UPDATE\s+{identifier}\s+SET\b", re.I),
        re.compile(rf"^\s*DELETE\s+FROM\s+{identifier}", re.I),
        re.compile(rf"^\s*TRUNCATE\s+(?:TABLE\s+)?{identifier}", re.I),
        re.compile(r"^\s*(?:GRANT|REVOKE)\s+\S+", re.I),
        re.compile(r"^\s*(?:DO|CALL)\s+\S+", re.I),
    )
    return any(
        pattern.search(part)
        for part in without_literals.split(";")
        for pattern in statements
    )


def _is_placeholder(body: str) -> bool:
    without_comments = re.sub(r"<!--.*?-->", "", body, flags=re.DOTALL).strip()
    if not without_comments:
        return True
    normalized = without_comments.strip().lower().strip("`[]().: -_")
    return normalized in {"todo", "tbd", "pending", "placeholder", "fill me"}


def check_manifest(repo_root: Path, manifest_path: Path, labels: set[str]) -> list[str]:
    root = repo_root.resolve()
    try:
        manifest = json.loads(manifest_path.read_text())
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        return [f"cannot read artifact manifest: {exc}"]
    if not isinstance(manifest, dict):
        return ["artifact manifest must be a JSON object"]
    required = set(ALWAYS)
    for label in labels:
        if label not in BY_LABEL:
            return [f"unknown artifact label: {label}"]
        required.update(BY_LABEL[label])
    errors = []
    for key in sorted(required):
        relative = manifest.get(key)
        if not isinstance(relative, str) or not relative:
            errors.append(f"missing artifact mapping: {key}")
            continue
        resolved = (root / relative).resolve()
        if resolved != root and root not in resolved.parents:
            errors.append(f"artifact outside repository: {key}={relative}")
        elif not resolved.is_file():
            errors.append(f"artifact file missing: {key}={relative}")
        else:
            try:
                content = resolved.read_text()
            except (OSError, UnicodeError) as exc:
                errors.append(f"cannot read artifact file: {key}={relative}: {exc}")
                continue
            if not content.strip():
                errors.append(f"artifact file empty: {key}={relative}")
                continue
            visible = _visible_markdown(content)
            title = TITLE_MARKERS.get(key)
            visible_lines = visible.splitlines()
            title_found = (
                any(title in line for line in visible_lines)
                if key == "development_summary"
                else title in visible_lines
            )
            if title and not title_found:
                errors.append(f"artifact missing required content: {key}={relative}: {title}")
            for heading, verdict in REQUIRED_SECTIONS.get(key, {}).items():
                body = _section_body(visible, heading)
                if body is None:
                    errors.append(
                        f"artifact missing required content: {key}={relative}: {heading}"
                    )
                elif not body:
                    errors.append(f"artifact section is empty: {key}={relative}: {heading}")
                elif _is_placeholder(body):
                    errors.append(f"artifact section is placeholder: {key}={relative}: {heading}")
                elif verdict and body.splitlines()[0].strip() != verdict:
                    errors.append(
                        f"artifact verdict must be {verdict}: {key}={relative}: {heading}"
                    )
            if key in MIGRATION_MARKERS:
                if not _has_executable_sql(content):
                    errors.append(f"artifact lacks executable SQL: {key}={relative}")
                evidence = _without_block_comments(content)
                missing = [marker for marker in MIGRATION_MARKERS[key] if marker not in evidence]
                if missing:
                    errors.append(
                        f"migration evidence missing: {key}={relative}: " + ", ".join(missing)
                    )
    if "database" in labels and manifest.get("migration_up") == manifest.get("migration_down"):
        errors.append("migration_up and migration_down must be distinct")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Delivery Agent artifacts")
    parser.add_argument("repo_root", type=Path)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--labels", default="")
    args = parser.parse_args()
    labels = {item for item in args.labels.split(",") if item}
    errors = check_manifest(args.repo_root, args.manifest, labels)
    if errors:
        for error in errors:
            print(error)
        return 1
    print("artifact validation passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
