import json
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest import mock

import scripts.task_state as task_state
from scripts.task_state import StateError, init_task, load_state, transition, upsert_task


class TaskStateTests(unittest.TestCase):
    def test_init_is_idempotent_and_starts_at_intake(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            first = init_task(workspace, "TASK-001")
            second = init_task(workspace, "TASK-001")
            self.assertEqual(first, second)
            self.assertEqual(load_state(first)["state"], "INTAKE")
            self.assertEqual(load_state(first)["task_id"], "TASK-001")

    def test_valid_transition_persists_state_and_event(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = init_task(Path(tmp), "TASK-002")
            state = transition(path, "DISCOVERY", "start repository reading")
            self.assertEqual(state["state"], "DISCOVERY")
            events = path.with_name("events.jsonl").read_text().splitlines()
            event = json.loads(events[-1])
            self.assertEqual(event["from"], "INTAKE")
            self.assertEqual(event["to"], "DISCOVERY")

    def test_illegal_transition_is_rejected_without_mutation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = init_task(Path(tmp), "TASK-003")
            with self.assertRaisesRegex(StateError, "INTAKE -> EXECUTING"):
                transition(path, "EXECUTING", "skip approval")
            self.assertEqual(load_state(path)["state"], "INTAKE")

    def test_gap_repair_increments_iteration(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = init_task(Path(tmp), "TASK-004")
            for target in (
                "DISCOVERY", "PLAN_DRAFT", "PLAN_REVIEW",
                "WAITING_FOR_PLAN_APPROVAL", "EXECUTING",
                "SPEC_REVIEW", "GAP_REPAIR",
            ):
                transition(path, target, target.lower())
            self.assertEqual(load_state(path)["iteration"], 1)

    def test_upsert_task_persists_dag_owner_status_and_attempts(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = init_task(Path(tmp), "TASK-005")
            upsert_task(path, {
                "id": "T1",
                "status": "pending",
                "dependencies": [],
                "owner": "implementer-a",
                "attempts": 0,
            })
            upsert_task(path, {
                "id": "T1",
                "status": "in_progress",
                "dependencies": [],
                "owner": "implementer-b",
                "attempts": 1,
            })
            tasks = load_state(path)["tasks"]
            self.assertEqual(len(tasks), 1)
            self.assertEqual(tasks[0]["owner"], "implementer-b")
            self.assertEqual(tasks[0]["attempts"], 1)

    def test_init_rejects_unsafe_task_identifiers(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            for task_id in ("..", ".", "   ", "bad id", "bad/id", "bad\\id"):
                with self.subTest(task_id=task_id):
                    with self.assertRaisesRegex(StateError, "path-safe identifier"):
                        init_task(workspace, task_id)
            self.assertFalse((workspace / "state.json").exists())

    def test_rejected_transition_is_audited_without_state_mutation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = init_task(Path(tmp), "TASK-006")
            with self.assertRaisesRegex(StateError, "INTAKE -> EXECUTING"):
                transition(path, "EXECUTING", "attempted bypass")
            event = json.loads(path.with_name("events.jsonl").read_text().splitlines()[-1])
            self.assertEqual(event["from"], "INTAKE")
            self.assertEqual(event["to"], "EXECUTING")
            self.assertEqual(event["result"], "rejected")
            self.assertEqual(load_state(path)["state"], "INTAKE")

    def test_illegal_transition_with_blank_reason_is_still_audited(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = init_task(Path(tmp), "TASK-008")
            with self.assertRaisesRegex(StateError, "INTAKE -> EXECUTING"):
                transition(path, "EXECUTING", "   ")
            event = json.loads(path.with_name("events.jsonl").read_text().splitlines()[-1])
            self.assertEqual(event["result"], "rejected")
            self.assertEqual(event["validation_error"], "transition reason is required")
            self.assertEqual(load_state(path)["state"], "INTAKE")

    def test_corrupt_state_is_rejected_and_persisted_state_reopens(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            path = init_task(workspace, "TASK-007")
            transition(path, "DISCOVERY", "begin discovery")
            reopened = load_state(Path(str(path)))
            self.assertEqual(reopened["state"], "DISCOVERY")
            path.write_text("{broken")
            with self.assertRaisesRegex(StateError, "cannot load state"):
                load_state(path)

    def test_event_failure_before_prepare_leaves_old_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = init_task(Path(tmp), "TASK-009")
            with mock.patch.object(task_state, "_append_event", side_effect=OSError("disk full")):
                with self.assertRaisesRegex(OSError, "disk full"):
                    transition(path, "DISCOVERY", "fault injection")
            self.assertEqual(load_state(path)["state"], "INTAKE")

    def test_event_failure_after_state_write_recovers_accepted_event(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = init_task(Path(tmp), "TASK-010")
            original = task_state._append_event
            calls = 0

            def fail_second(event_path, event):
                nonlocal calls
                calls += 1
                if calls == 2:
                    raise OSError("disk full")
                original(event_path, event)

            with mock.patch.object(task_state, "_append_event", side_effect=fail_second):
                with self.assertRaisesRegex(OSError, "disk full"):
                    transition(path, "DISCOVERY", "fault injection")
            self.assertEqual(load_state(path)["state"], "DISCOVERY")
            event = json.loads(path.with_name("events.jsonl").read_text().splitlines()[-1])
            self.assertEqual(event["result"], "accepted")
            self.assertTrue(event["recovered"])

    def test_concurrent_unique_upserts_retain_every_task(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = init_task(Path(tmp), "TASK-011")

            def add(index):
                upsert_task(path, {
                    "id": f"T{index}",
                    "status": "pending",
                    "dependencies": [],
                    "owner": f"agent-{index}",
                    "attempts": 0,
                })

            with ThreadPoolExecutor(max_workers=12) as pool:
                list(pool.map(add, range(40)))
            self.assertEqual(len(load_state(path)["tasks"]), 40)

    def test_partial_trailing_event_is_repaired_during_recovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = init_task(Path(tmp), "TASK-012")
            original = task_state._append_event
            calls = 0

            def partially_write_second(event_path, event):
                nonlocal calls
                calls += 1
                if calls == 2:
                    with event_path.with_name("events.jsonl").open("ab") as handle:
                        handle.write(b'{"partial":')
                        handle.flush()
                    raise OSError("partial write")
                original(event_path, event)

            with mock.patch.object(task_state, "_append_event", side_effect=partially_write_second):
                with self.assertRaisesRegex(OSError, "partial write"):
                    transition(path, "DISCOVERY", "fault injection")
            self.assertEqual(load_state(path)["state"], "DISCOVERY")
            events = [json.loads(line) for line in path.with_name("events.jsonl").read_text().splitlines()]
            self.assertEqual(events[-1]["result"], "accepted")
            self.assertTrue(events[-1]["recovered"])

    def test_non_object_state_is_a_domain_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "state.json"
            for value in ("[]", "null"):
                with self.subTest(value=value):
                    path.write_text(value)
                    with self.assertRaisesRegex(StateError, "JSON object"):
                        load_state(path)


if __name__ == "__main__":
    unittest.main()
