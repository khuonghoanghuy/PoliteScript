import re
import unittest
from pathlib import Path

from polite.interpreter import RuntimeContext


class BuiltinAPIDocumentationTests(unittest.TestCase):
    def test_every_registered_api_builtin_is_documented(self):
        api_reference = (
            Path(__file__).resolve().parents[1] / "docs" / "api.html"
        ).read_text(encoding="utf-8")
        documented_names = set(
            re.findall(r"<code>([A-Za-z][A-Za-z0-9_]*)\\s*\\(", api_reference)
        )
        registered_names = set(RuntimeContext().builtins)

        self.assertEqual(len(registered_names), 35)
        self.assertFalse(
            registered_names - documented_names,
            "Undocumented API built-ins: "
            + ", ".join(sorted(registered_names - documented_names)),
        )


if __name__ == "__main__":
    unittest.main()
