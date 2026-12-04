import tempfile
from pathlib import Path
import unittest

from project_bootstrap.config import ConfigError, for_scope, from_mapping, load


class ConfigTests(unittest.TestCase):
    def test_profile_and_scope_override(self):
        config = from_mapping({"profile": "fast", "frontend": {"require_tests": True}})
        self.assertFalse(config.require_tests)
        self.assertTrue(for_scope(config, "frontend").require_tests)
        self.assertEqual(config.headroom_percent, 20)

    def test_unknown_key_is_rejected(self):
        with self.assertRaises(ConfigError):
            from_mapping({"profile": "balanced", "invented": True})

    def test_toml_load_and_range_validation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".project-bootstrap.toml").write_text('profile = "strict"\nheadroom_percent = 50\n', encoding="utf-8")
            self.assertEqual(load(root).headroom_percent, 50)
            (root / ".project-bootstrap.toml").write_text('headroom_percent = 99\n', encoding="utf-8")
            with self.assertRaises(ConfigError):
                load(root)


if __name__ == "__main__":
    unittest.main()
