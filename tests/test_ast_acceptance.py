"""End-to-end acceptance tests for the AST migration path."""
from pathlib import Path
import unittest

from polite.interpreter import run_ast


ROOT = Path(__file__).resolve().parents[1]


class ASTAcceptanceTests(unittest.TestCase):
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
