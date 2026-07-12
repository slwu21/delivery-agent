import unittest

from scripts.build_summary import SummaryError, build_summary


VALID = {
    "task_id": "TASK-001",
    "title": "Add health endpoint",
    "goals": ["Expose health status"],
    "changes": ["Added GET /health"],
    "agents": ["implementer: endpoint", "reviewer: PASS", "verifier: PASS"],
    "tests": ["python3 -m unittest: PASS"],
    "artifacts": ["docs/agent-delivery/TASK-001/verification.md"],
    "risks": ["None known"],
    "not_executed": ["Git commit", "deployment"],
    "suggested_commit": "feat: add health endpoint",
}


class SummaryTests(unittest.TestCase):
    def test_renders_ready_for_human_commit_summary(self):
        rendered = build_summary(VALID)
        self.assertIn("# TASK-001 — Add health endpoint", rendered)
        self.assertIn("## Verification and Tests", rendered)
        self.assertIn("`feat: add health endpoint`", rendered)
        self.assertIn("READY_FOR_HUMAN_COMMIT", rendered)

    def test_rejects_missing_evidence_field(self):
        payload = dict(VALID)
        del payload["tests"]
        with self.assertRaisesRegex(SummaryError, "tests"):
            build_summary(payload)

    def test_rejects_non_object_payload(self):
        with self.assertRaisesRegex(SummaryError, "JSON object"):
            build_summary(None)


if __name__ == "__main__":
    unittest.main()
