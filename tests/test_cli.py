import io
import json
import tempfile
from contextlib import redirect_stdout
from pathlib import Path
import unittest

from project_bootstrap.cli import main


class CliTests(unittest.TestCase):
    def test_init_does_not_install_unselected_skills(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            output = io.StringIO()
            with redirect_stdout(output):
                code = main(["init", str(root)])
            self.assertEqual(code, 0)
            payload = json.loads(output.getvalue())
            self.assertEqual(payload["installed_skills"], [])
            self.assertFalse((root / ".agents" / "skills").exists())
            self.assertTrue((root / "AGENTS.md").exists())

    def test_invalid_config_returns_error(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".project-bootstrap.toml").write_text("invented = true\n", encoding="utf-8")
            self.assertEqual(main(["scan", str(root)]), 2)

    def test_recommend_uses_packaged_catalog_without_repository_argument(self):
        with tempfile.TemporaryDirectory() as directory:
            output = io.StringIO()
            with redirect_stdout(output):
                code = main(["recommend", directory])
            self.assertEqual(code, 0)
            self.assertIn("recommendations", json.loads(output.getvalue()))


if __name__ == "__main__":
    unittest.main()
