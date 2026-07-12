from __future__ import annotations

import argparse
import json
from pathlib import Path


class SummaryError(ValueError):
    pass


REQUIRED = (
    "task_id", "title", "goals", "changes", "agents", "tests",
    "artifacts", "risks", "not_executed", "suggested_commit",
)


def bullets(items: list[str]) -> str:
    return "\n".join(f"- {item}" for item in items)


def build_summary(payload: dict) -> str:
    if not isinstance(payload, dict):
        raise SummaryError("summary input must be a JSON object")
    missing = [key for key in REQUIRED if key not in payload]
    if missing:
        raise SummaryError(f"missing summary fields: {', '.join(missing)}")
    for key in REQUIRED[2:-1]:
        if not isinstance(payload[key], list) or not payload[key]:
            raise SummaryError(f"summary field must be a non-empty list: {key}")
    return f"""# {payload['task_id']} — {payload['title']}

Status: `READY_FOR_HUMAN_COMMIT`

## Goals

{bullets(payload['goals'])}

## Changes

{bullets(payload['changes'])}

## Agent Work and Reviews

{bullets(payload['agents'])}

## Verification and Tests

{bullets(payload['tests'])}

## Artifact Index

{bullets(payload['artifacts'])}

## Risks and Remaining Notes

{bullets(payload['risks'])}

## Intentionally Not Executed

{bullets(payload['not_executed'])}

## Suggested Commit

`{payload['suggested_commit']}`

Waiting for human review and commit.
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Build a Delivery Agent summary")
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        rendered = build_summary(json.loads(args.input.read_text()))
    except (OSError, json.JSONDecodeError, SummaryError) as exc:
        parser.error(str(exc))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(rendered)
    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
