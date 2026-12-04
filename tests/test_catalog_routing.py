import json
import tempfile
from pathlib import Path
import unittest

from project_bootstrap.catalog import CatalogError, default_path, load
from project_bootstrap.routing import ResolutionError, recommend, resolve


def write_catalog(root: Path, skills: list[dict]) -> Path:
    path = root / "catalog.json"
    path.write_text(json.dumps({"version": 1, "skills": skills}), encoding="utf-8")
    return path


def skill(name: str, *, dependencies=None, conflicts=None, install="generated", tags=None):
    return {"name": name, "description": name, "tags": tags or [], "dependencies": dependencies or [], "conflicts": conflicts or [], "install": install, "source": None}


class CatalogRoutingTests(unittest.TestCase):
    def test_recommendation_is_scored_by_detected_tags(self):
        with tempfile.TemporaryDirectory() as directory:
            catalog = load(write_catalog(Path(directory), [skill("react-work", tags=["react", "typescript"]), skill("python-work", tags=["python"])]))
            result = recommend(catalog, {"react", "typescript"})
            self.assertEqual(result[0].name, "react-work")
            self.assertEqual(result[0].score, 2)

    def test_dependency_order_and_conflict(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            catalog = load(write_catalog(root, [skill("base"), skill("feature", dependencies=["base"])]))
            self.assertEqual([item.name for item in resolve(catalog, ["feature"])], ["base", "feature"])
            conflict = load(write_catalog(root, [skill("left", conflicts=["right"]), skill("right")]))
            with self.assertRaises(ResolutionError):
                resolve(conflict, ["left", "right"])

    def test_manual_skill_cannot_be_installed(self):
        with tempfile.TemporaryDirectory() as directory:
            catalog = load(write_catalog(Path(directory), [skill("external", install="manual")]))
            with self.assertRaises(ResolutionError):
                resolve(catalog, ["external"])

    def test_unknown_dependency_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(CatalogError):
                load(write_catalog(Path(directory), [skill("feature", dependencies=["missing"])]))

    def test_embedded_catalog_matches_source_catalog(self):
        source = Path(__file__).resolve().parents[1] / "config" / "catalog.json"
        embedded = Path(__file__).resolve().parents[1] / "src" / "project_bootstrap" / "data" / "catalog.json"
        self.assertEqual(json.loads(source.read_text(encoding="utf-8")), json.loads(embedded.read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
