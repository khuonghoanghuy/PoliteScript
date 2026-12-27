"""End-to-end acceptance tests for the AST migration path."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from polite.interpreter import Permissions, RuntimeContext, run_ast


ROOT = Path(__file__).resolve().parents[1]


class ASTAcceptanceTests(unittest.TestCase):
    def test_every_repository_example_executes_on_ast(self):
        with TemporaryDirectory() as folder:
            sandbox = Path(folder)
            for example in sorted((ROOT / "examples").rglob("*.polite")):
                with self.subTest(example=example.relative_to(ROOT)):
                    context = RuntimeContext(
                        permissions=Permissions(allow_fs=True, sandbox_root=sandbox)
                    )
                    source = example.read_text(encoding="utf-8")
                    run_ast(source, context=context, filename=str(example))

    def test_file_io_examples_round_trip_on_ast(self):
        with TemporaryDirectory() as folder:
            sandbox = Path(folder)
            context = RuntimeContext(
                permissions=Permissions(allow_fs=True, sandbox_root=sandbox)
            )
            writer = (ROOT / "examples/08_file_io/write_note.polite").read_text(encoding="utf-8")
            reader = (ROOT / "examples/08_file_io/read_note.polite").read_text(encoding="utf-8")
            run_ast(writer, context=context, filename="write_note.polite")
            output = run_ast(reader, context=context, filename="read_note.polite")
            self.assertIn("This file was created by PoliteScript.", output)

    def test_control_flow_showcase_runs_on_ast(self):
        source = (ROOT / "examples/03_control_flow/control_flow.polite").read_text(
            encoding="utf-8"
        )
        self.assertEqual(
            run_ast(source),
            [
                "Grade: B",
                "Ascending loop:",
                "1", "2", "3",
                "Descending loop:",
                "3", "2", "1",
                "3", "2", "1",
                "Page not found",
            ],
        )


if __name__ == "__main__":
    unittest.main()
