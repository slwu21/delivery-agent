from __future__ import annotations

import argparse
import contextlib
import json
import os
import re
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path

import fcntl


class StateError(ValueError):
    pass


ALLOWED = {
    "INTAKE": {"DISCOVERY"},
    "DISCOVERY": {"PLAN_DRAFT", "PAUSED_FOR_AUTHORITY"},
    "PLAN_DRAFT": {"PLAN_REVIEW"},
    "PLAN_REVIEW": {"PLAN_DRAFT", "WAITING_FOR_PLAN_APPROVAL"},
    "WAITING_FOR_PLAN_APPROVAL": {"EXECUTING", "PLAN_DRAFT"},
    "EXECUTING": {"SPEC_REVIEW", "PAUSED_FOR_AUTHORITY", "BLOCKED"},
    "SPEC_REVIEW": {"QUALITY_REVIEW", "GAP_REPAIR"},
    "QUALITY_REVIEW": {"VERIFYING", "GAP_REPAIR"},
    "VERIFYING": {"READY_FOR_HUMAN_COMMIT", "GAP_REPAIR"},
    "GAP_REPAIR": {"EXECUTING", "PAUSED_FOR_AUTHORITY", "BLOCKED"},
    "PAUSED_FOR_AUTHORITY": {"DISCOVERY", "EXECUTING", "GAP_REPAIR"},
    "BLOCKED": {"DISCOVERY", "EXECUTING", "GAP_REPAIR"},
    "READY_FOR_HUMAN_COMMIT": {"CLOSED", "GAP_REPAIR"},
    "CLOSED": set(),
}

TASK_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*\Z")


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(
        dir=path.parent, prefix=path.name + ".", suffix=".tmp"
    )
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            handle.write(json.dumps(value, indent=2, sort_keys=True) + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if temporary.exists():
            temporary.unlink()


@contextlib.contextmanager
def _state_lock(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    lock_path = path.with_suffix(path.suffix + ".lock")
    with lock_path.open("a+", encoding="utf-8") as handle:
        fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def _load_state_data(path: Path) -> dict:
    try:
        value = json.loads(path.read_text())
    except (OSError, json.JSONDecodeError) as exc:
        raise StateError(f"cannot load state from {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise StateError("state must be a JSON object")
    if value.get("state") not in ALLOWED:
        raise StateError(f"unknown state: {value.get('state')}")
    return value


def _last_event(path: Path) -> dict | None:
    event_path = path.with_name("events.jsonl")
    if not event_path.exists():
        return None
    data = event_path.read_bytes()
    lines = data.splitlines(keepends=True)
    if not lines:
        return None
    last = None
    valid_length = 0
    for index, raw_line in enumerate(lines):
        try:
            last = json.loads(raw_line)
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            is_trailing_partial = index == len(lines) - 1 and not data.endswith(b"\n")
            if not is_trailing_partial:
                raise StateError(f"cannot load events from {event_path}: {exc}") from exc
            with event_path.open("r+b") as handle:
                handle.truncate(valid_length)
                handle.flush()
                os.fsync(handle.fileno())
            break
        valid_length += len(raw_line)
    return last


def _recover_prepared_event(path: Path, state: dict) -> None:
    event = _last_event(path)
    if not event or event.get("result") != "prepared":
        return
    recovered = dict(event)
    recovered["at"] = now()
    recovered["recovered"] = True
    if state["state"] == event.get("to"):
        recovered["result"] = "accepted"
    elif state["state"] == event.get("from"):
        recovered["result"] = "aborted"
    else:
        raise StateError(
            f"cannot recover transition {event.get('from')} -> {event.get('to')} "
            f"from state {state['state']}"
        )
    _append_event(path, recovered)


def load_state(path: Path) -> dict:
    with _state_lock(path):
        value = _load_state_data(path)
        _recover_prepared_event(path, value)
        return value


def _append_event(path: Path, event: dict) -> None:
    with path.with_name("events.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(event, sort_keys=True) + "\n")
        handle.flush()
        os.fsync(handle.fileno())


def init_task(workspace: Path, task_id: str) -> Path:
    if task_id in {".", ".."} or TASK_ID.fullmatch(task_id) is None:
        raise StateError("task_id must be a non-empty path-safe identifier")
    path = workspace / ".agent-work" / task_id / "state.json"
    work_root = (workspace / ".agent-work").resolve()
    if work_root not in path.resolve().parents:
        raise StateError("task_id must be a non-empty path-safe identifier")
    with _state_lock(path):
        if path.exists():
            state = _load_state_data(path)
            _recover_prepared_event(path, state)
            return path
        state = {
            "version": 1,
            "task_id": task_id,
            "state": "INTAKE",
            "iteration": 0,
            "tasks": [],
            "created_at": now(),
            "updated_at": now(),
        }
        _write_json(path, state)
    return path


def transition(path: Path, target: str, reason: str) -> dict:
    with _state_lock(path):
        state = _load_state_data(path)
        _recover_prepared_event(path, state)
        source = state["state"]
        if target not in ALLOWED[source]:
            event = {
                "at": now(),
                "from": source,
                "to": target,
                "reason": reason,
                "result": "rejected",
            }
            if not reason.strip():
                event["validation_error"] = "transition reason is required"
            _append_event(path, event)
            raise StateError(f"illegal transition {source} -> {target}")
        if not reason.strip():
            raise StateError("transition reason is required")
        transition_id = uuid.uuid4().hex
        prepared = {
            "at": now(),
            "from": source,
            "to": target,
            "reason": reason,
            "result": "prepared",
            "transition_id": transition_id,
        }
        _append_event(path, prepared)
        if target == "GAP_REPAIR":
            state["iteration"] += 1
        state["state"] = target
        state["updated_at"] = now()
        _write_json(path, state)
        accepted = dict(prepared)
        accepted["at"] = now()
        accepted["result"] = "accepted"
        _append_event(path, accepted)
        return state


def upsert_task(path: Path, task: dict) -> dict:
    required = {"id", "status", "dependencies", "owner", "attempts"}
    if set(task) != required:
        raise StateError(f"task fields must be: {', '.join(sorted(required))}")
    if not isinstance(task["dependencies"], list) or not all(
        isinstance(value, str) for value in task["dependencies"]
    ):
        raise StateError("task dependencies must be a list of task ids")
    if not isinstance(task["attempts"], int) or task["attempts"] < 0:
        raise StateError("task attempts must be a non-negative integer")
    with _state_lock(path):
        state = _load_state_data(path)
        _recover_prepared_event(path, state)
        state["tasks"] = [item for item in state["tasks"] if item["id"] != task["id"]]
        state["tasks"].append(task)
        state["updated_at"] = now()
        _write_json(path, state)
        return state


def finalize_delivery(
    path: Path,
    repo_root: Path,
    manifest_path: Path,
    labels: set[str],
) -> dict:
    state = load_state(path)
    if state["state"] != "VERIFYING":
        raise StateError(f"cannot finalize from {state['state']}")
    from scripts.check_artifacts import check_manifest

    errors = check_manifest(repo_root, manifest_path, labels)
    if errors:
        raise StateError("artifact validation failed: " + "; ".join(errors))
    return transition(path, "READY_FOR_HUMAN_COMMIT", "all gates and artifacts passed")


def resume_route(path: Path) -> str:
    state = load_state(path)["state"]
    if state in {
        "INTAKE", "DISCOVERY", "PLAN_DRAFT", "PLAN_REVIEW",
        "WAITING_FOR_PLAN_APPROVAL",
    }:
        return "planning-delivery"
    if state in {"EXECUTING", "GAP_REPAIR"}:
        return "executing-delivery"
    if state in {"SPEC_REVIEW", "QUALITY_REVIEW", "VERIFYING"}:
        return "auditing-delivery"
    return "orchestrating-delivery"


def main() -> int:
    parser = argparse.ArgumentParser(description="Manage Delivery Agent task state")
    subparsers = parser.add_subparsers(dest="command", required=True)
    init_parser = subparsers.add_parser("init")
    init_parser.add_argument("workspace", type=Path)
    init_parser.add_argument("task_id")
    status_parser = subparsers.add_parser("status")
    status_parser.add_argument("state_file", type=Path)
    transition_parser = subparsers.add_parser("transition")
    transition_parser.add_argument("state_file", type=Path)
    transition_parser.add_argument("target", choices=sorted(ALLOWED))
    transition_parser.add_argument("--reason", required=True)
    task_parser = subparsers.add_parser("task")
    task_parser.add_argument("state_file", type=Path)
    task_parser.add_argument("task_id")
    task_parser.add_argument("--status", required=True)
    task_parser.add_argument("--owner", required=True)
    task_parser.add_argument("--dependency", action="append", default=[])
    task_parser.add_argument("--attempts", type=int, default=0)
    args = parser.parse_args()
    try:
        if args.command == "init":
            print(init_task(args.workspace, args.task_id))
        elif args.command == "status":
            print(json.dumps(load_state(args.state_file), indent=2, sort_keys=True))
        elif args.command == "transition":
            print(json.dumps(transition(args.state_file, args.target, args.reason), indent=2, sort_keys=True))
        else:
            task = {
                "id": args.task_id,
                "status": args.status,
                "dependencies": args.dependency,
                "owner": args.owner,
                "attempts": args.attempts,
            }
            print(json.dumps(upsert_task(args.state_file, task), indent=2, sort_keys=True))
    except (StateError, OSError, UnicodeError) as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
