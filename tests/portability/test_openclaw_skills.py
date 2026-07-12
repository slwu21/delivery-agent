import tempfile
import unittest
from pathlib import Path

from scripts.build_openclaw_skills import NAMES, build, render_skill


ROOT = Path(__file__).resolve().parents[2]


class OpenClawSkillTests(unittest.TestCase):
    def test_rendered_skills_wrap_canonical_bodies(self):
        for name in NAMES:
            with self.subTest(name=name):
                rendered = render_skill(ROOT, name)
                source = (ROOT / f"skills/{name}/SKILL.md").read_text()
                body = source.split("---", 2)[2].lstrip()
                self.assertTrue(rendered.endswith(body))
                description = rendered.splitlines()[2].removeprefix("description: ")
                self.assertLessEqual(len(description.strip('"')), 160)

    def test_build_then_check_is_clean(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in NAMES:
                target = root / f"skills/{name}"
                target.mkdir(parents=True)
                target.joinpath("SKILL.md").write_text(
                    (ROOT / f"skills/{name}/SKILL.md").read_text()
                )
            self.assertEqual(build(root, check=False), [])
            self.assertEqual(build(root, check=True), [])

    def test_committed_openclaw_skills_are_current(self):
        self.assertEqual(build(ROOT, check=True), [])


if __name__ == "__main__":
    unittest.main()
