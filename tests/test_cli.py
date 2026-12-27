import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]


class CLIMigrationTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(ROOT / "polite_runner.py"), *map(str, args)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_polite_runner_defaults_to_ast(self):
        with TemporaryDirectory() as folder:
            script = Path(folder) / "default.polite"
            script.write_text('PleasePrint "AST default"', encoding="utf-8")
            result = self.run_cli(script)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, "AST default\n")

    def test_legacy_runtime_requires_explicit_flag(self):
        with TemporaryDirectory() as folder:
            script = Path(folder) / "legacy.polite"
            script.write_text(
                'Please If Yes then:\\n'
                'PleasePrint "Legacy fallback"\\n'
                'Please End',
                encoding="utf-8",
            )
            result = self.run_cli("--legacy", script)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, "Legacy fallback\n")


if __name__ == "__main__":
    unittest.main()
