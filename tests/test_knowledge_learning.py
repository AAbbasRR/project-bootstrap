import json
import tempfile
from pathlib import Path
import unittest

from project_bootstrap.knowledge import update
from project_bootstrap.learning import LearningError, add_preference, remove_preference


class KnowledgeLearningTests(unittest.TestCase):
    def test_incremental_index_ignores_secret_files_and_contents(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "app.py").write_text("TOP_SECRET_VALUE", encoding="utf-8")
            (root / ".env").write_text("SECRET=x", encoding="utf-8")
            first = update(root)
            self.assertEqual(first.indexed, 1)
            payload = (root / ".project-bootstrap" / "knowledge.json").read_text(encoding="utf-8")
            self.assertNotIn("TOP_SECRET_VALUE", payload)
            self.assertNotIn(".env", payload)
            second = update(root)
            self.assertEqual(second.indexed, 0)
            self.assertEqual(second.reused, 1)

    def test_learning_requires_approval_and_is_removable(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with self.assertRaises(LearningError):
                add_preference(root, "commits", "atomic", False, "user")
            path = add_preference(root, "commits", "atomic", True, "user message")
            data = json.loads(path.read_text(encoding="utf-8"))
            self.assertTrue(data["preferences"]["commits"]["approved"])
            self.assertTrue(remove_preference(root, "commits"))


if __name__ == "__main__":
    unittest.main()
