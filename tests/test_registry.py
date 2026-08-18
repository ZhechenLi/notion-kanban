import importlib.util
import json
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (
    REPO_ROOT
    / "plugins"
    / "notion-kanban"
    / "skills"
    / "notion-kanban"
    / "scripts"
    / "notion_kanban_registry.py"
)
SPEC = importlib.util.spec_from_file_location("notion_kanban_registry", SCRIPT)
registry = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(registry)


class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tempdir.cleanup)
        self.root = Path(self.tempdir.name)
        self.registry_path = self.root / "state" / "boards.json"
        self.project = self.root / "projects" / "demo"
        self.project.mkdir(parents=True)

    def bind(self, project_id="demo", root=None, board="https://notion.example/board"):
        return registry.command_bind(
            Namespace(
                registry=str(self.registry_path),
                project=project_id,
                root=[str(root or self.project)],
                board_url=board,
                database_url=None,
            )
        )

    def test_missing_registry_is_empty(self):
        self.assertEqual(registry.load_registry(self.registry_path), registry.empty_registry())

    def test_bind_writes_private_registry_and_resolves_child(self):
        result = self.bind()
        child = self.project / "src"
        child.mkdir()
        resolved = registry.command_resolve(
            Namespace(registry=str(self.registry_path), path=str(child))
        )
        self.assertEqual(result["status"], "bound")
        self.assertEqual(resolved["project"]["id"], "demo")
        self.assertEqual(self.registry_path.stat().st_mode & 0o777, 0o600)

    def test_longest_matching_root_wins(self):
        parent = self.root / "projects"
        self.bind("parent", parent, "https://notion.example/parent")
        self.bind("demo", self.project, "https://notion.example/demo")
        resolved = registry.command_resolve(
            Namespace(registry=str(self.registry_path), path=str(self.project / "src"))
        )
        self.assertEqual(resolved["project"]["id"], "demo")

    def test_rebinding_same_project_replaces_mapping(self):
        self.bind()
        replacement = self.root / "replacement"
        replacement.mkdir()
        self.bind("demo", replacement, "https://notion.example/replacement")
        data = registry.load_registry(self.registry_path)
        self.assertEqual(len(data["projects"]), 1)
        self.assertEqual(data["projects"][0]["roots"], [str(replacement.resolve())])

    def test_unbind_removes_project(self):
        self.bind()
        result = registry.command_unbind(
            Namespace(registry=str(self.registry_path), project="demo")
        )
        self.assertEqual(result["status"], "unbound")
        self.assertEqual(registry.load_registry(self.registry_path)["projects"], [])

    def test_doctor_reports_unbound_without_creating_registry(self):
        result = registry.command_doctor(
            Namespace(registry=str(self.registry_path), path=str(self.project))
        )
        self.assertEqual(result["status"], "needs_attention")
        self.assertEqual(result["issues"][0]["code"], "PROJECT_UNBOUND")
        self.assertFalse(self.registry_path.exists())

    def test_rejects_non_https_board(self):
        with self.assertRaises(registry.RegistryError):
            self.bind(board="http://notion.example/board")

    def test_rejects_duplicate_root_across_projects(self):
        self.bind("one")
        with self.assertRaises(registry.RegistryError):
            self.bind("two")

    def test_rejects_corrupt_registry(self):
        self.registry_path.parent.mkdir(parents=True)
        self.registry_path.write_text("{not json", encoding="utf-8")
        with self.assertRaises(registry.RegistryError):
            registry.load_registry(self.registry_path)

    def test_activation_case_fixture_has_five_positive_and_three_negative(self):
        cases = json.loads((REPO_ROOT / "tests" / "activation-cases.json").read_text())
        positive = [case for case in cases if case["expected"] == "activate"]
        negative = [case for case in cases if case["expected"] == "do_not_activate"]
        self.assertGreaterEqual(len(positive), 5)
        self.assertGreaterEqual(len(negative), 3)


if __name__ == "__main__":
    unittest.main()
