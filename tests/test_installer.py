import tempfile
from pathlib import Path
import unittest

from project_bootstrap.catalog import Skill
from project_bootstrap.installer import install


class InstallerTests(unittest.TestCase):
    def test_generated_install_is_explicit_and_preserves_existing(self):
        with tempfile.TemporaryDirectory() as target_dir, tempfile.TemporaryDirectory() as repo_dir:
            target = Path(target_dir)
            repository = Path(repo_dir)
            skill = Skill("senior-react-typescript", "x", (), (), (), "generated", None)
            first = install(target, repository, [skill])
            self.assertEqual(first.installed, (skill.name,))
            manifest = target / ".agents" / "skills" / skill.name / "SKILL.md"
            original = manifest.read_text(encoding="utf-8")
            second = install(target, repository, [skill])
            self.assertEqual(second.skipped, (skill.name,))
            self.assertEqual(manifest.read_text(encoding="utf-8"), original)

    def test_bundled_install_requires_valid_in_repository_source(self):
        with tempfile.TemporaryDirectory() as target_dir, tempfile.TemporaryDirectory() as repo_dir:
            repository = Path(repo_dir)
            source = repository / "skill"
            source.mkdir()
            (source / "SKILL.md").write_text("---\nname: safe\ndescription: safe\n---\n", encoding="utf-8")
            skill = Skill("safe", "x", (), (), (), "bundled", "skill")
            result = install(Path(target_dir), repository, [skill])
            self.assertEqual(result.installed, ("safe",))

    def test_bundled_install_rejects_symlinks(self):
        with tempfile.TemporaryDirectory() as target_dir, tempfile.TemporaryDirectory() as repo_dir:
            repository = Path(repo_dir)
            source = repository / "skill"
            source.mkdir()
            (source / "SKILL.md").write_text("---\nname: safe\ndescription: safe\n---\n", encoding="utf-8")
            (source / "escape").symlink_to(repository.parent)
            skill = Skill("safe", "x", (), (), (), "bundled", "skill")
            with self.assertRaises(ValueError):
                install(Path(target_dir), repository, [skill])


if __name__ == "__main__":
    unittest.main()
