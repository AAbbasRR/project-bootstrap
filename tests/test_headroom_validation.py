import tempfile
from pathlib import Path
import unittest

from project_bootstrap.headroom import calculate
from project_bootstrap.validation import validate


class HeadroomValidationTests(unittest.TestCase):
    def test_headroom_budget(self):
        result = calculate(100_000, 30, 2_000, 8_000)
        self.assertEqual(result.reserved, 30_000)
        self.assertEqual(result.available_for_references, 60_000)

    def test_validation_finds_broken_reference(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            skill = root / ".agents" / "skills" / "demo"
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text("---\nname: demo\ndescription: Demo workflow.\n---\n\n[missing](references/no.md)\n", encoding="utf-8")
            result = validate(root)
            self.assertTrue(any("broken link" in item for item in result.errors))


if __name__ == "__main__":
    unittest.main()
