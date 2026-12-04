import json
import tempfile
from pathlib import Path
import unittest

from project_bootstrap.config import Config
from project_bootstrap.scanner import scan


class ScannerTests(unittest.TestCase):
    def test_detects_next_react_typescript_without_running_scripts(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            marker = root / "executed"
            package = {
                "scripts": {"postinstall": f"touch {marker}"},
                "dependencies": {"next": "1", "react": "1", "typescript": "1", "zustand": "1"},
            }
            (root / "package.json").write_text(json.dumps(package), encoding="utf-8")
            result = scan(root, Config())
            self.assertEqual(set(result.stacks), {"frontend", "nextjs", "react", "typescript"})
            self.assertIn("zustand", result.tools)
            self.assertFalse(marker.exists())

    def test_ignores_dependency_directories_and_symlinks(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "node_modules" / "x").mkdir(parents=True)
            (root / "node_modules" / "x" / "package.json").write_text("{}", encoding="utf-8")
            outside = root.parent / "outside-project-bootstrap-test"
            outside.write_text("secret", encoding="utf-8")
            try:
                (root / "link").symlink_to(outside)
                result = scan(root, Config())
                self.assertEqual(result.files_seen, 0)
            finally:
                outside.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
