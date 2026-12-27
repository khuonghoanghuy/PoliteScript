"""Differential compatibility checks between the AST and legacy runtimes."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from api.politeErrors import PolitenessAccessError, PolitenessThrowError
from polite.interpreter import Permissions, RuntimeContext, run_ast
from polite_runner import RuntimeAPI, run_politelang


class ASTLegacyCompatibilityTests(unittest.TestCase):
    def run_legacy(self, source, sandbox=None):
        api = RuntimeAPI()
        if sandbox is not None:
            api.permissions.sandbox_root = Path(sandbox)
            api.permissions.allow_fs = True
        return run_politelang(source, api)

    def run_ast_in(self, source, sandbox=None):
        context = None
        if sandbox is not None:
            context = RuntimeContext(
                permissions=Permissions(allow_fs=True, sandbox_root=Path(sandbox))
            )
        return run_ast(source, context=context)

    def test_arithmetic_functions_and_typed_parameters_match(self):
        source = (
            "PleaseCreateFunction Add(ShouldInt(a), ShouldInt(b)):\n"
            "PleaseReturn a + b\n"
            "PleaseEnd\n"
            "PleasePrint Add(20, 22)\n"
            "PleasePrint (2 + 3) * 4"
        )
        self.assertEqual(self.run_ast_in(source), self.run_legacy(source))

    def test_if_while_and_loop_control_match(self):
        source = (
            "PleaseLet count = 0\n"
            "PleaseWhile count < 4 then:\n"
            "PleaseSet count = count + 1\n"
            "PleaseIf count == 2 then:\n"
            "PleaseContinue\n"
            "PleaseEnd\n"
            "PleasePrint count\n"
            "PleaseEnd"
        )
        self.assertEqual(self.run_ast_in(source), self.run_legacy(source))

    def test_numeric_range_bounds_match(self):
        source = (
            "PleaseLet score = 150 boundTo [0, 100]\n"
            "PleasePrint score\n"
            "PleaseSet score = -10\n"
            "PleasePrint score"
        )
        self.assertEqual(self.run_ast_in(source), self.run_legacy(source))

    def test_typed_and_safe_execution_match(self):
        source = (
            'PleaseExecuteInt "42" into parsed\n'
            'PleaseSafeExecuteInt "bad" into safe_value\n'
            "PleasePrint parsed\n"
            "PleasePrint IsSafe(safe_value)\n"
            "PleasePrint SafeError(safe_value)"
        )
        self.assertEqual(self.run_ast_in(source), self.run_legacy(source))

    def test_comments_tracing_and_sleep_match(self):
        source = (
            "PleaseComment informational message\n"
            "PleaseTrace checkpoint\n"
            "PleaseSleepMs 0\n"
            'PleasePrint "awake"'
        )
        self.assertEqual(self.run_ast_in(source), self.run_legacy(source))

    def test_module_loading_and_private_function_access_match(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            module_source = (
                "PleaseCreateFunction Add(ShouldInt(a), ShouldInt(b)):\n"
                "PleaseReturn a + b\n"
                "PleaseEnd\n"
                "PleasePrivate PleaseCreateFunction Hidden():\n"
                "PleaseReturn 9\n"
                "PleaseEnd"
            )
            (root / "math.polite").write_text(module_source, encoding="utf-8")
            source = (
                'PleaseGetModule "math.polite" as Math\n'
                'PleasePrint PleaseRunModule(Math, "Add", 20, 22)'
            )
            self.assertEqual(self.run_ast_in(source, root), self.run_legacy(source, root))
            private_call = 'PleaseGetModule "math.polite" as Math\nPleasePrint PleaseRunModule(Math, "Hidden")'
            with self.assertRaises(PolitenessAccessError):
                self.run_ast_in(private_call, root)
            with self.assertRaises(PolitenessAccessError):
                self.run_legacy(private_call, root)

    def test_sandboxed_file_io_matches(self):
        with TemporaryDirectory() as ast_folder, TemporaryDirectory() as legacy_folder:
            source = (
                'PleaseLet saved = WriteFile("note.txt", "hello")\n'
                'PleasePrint saved\n'
                'PleasePrint ReadFile("note.txt")'
            )
            self.assertEqual(self.run_ast_in(source, ast_folder), self.run_legacy(source, legacy_folder))

    def test_throw_messages_match(self):
        source = 'PleaseThrow "stop now"'
        with self.assertRaises(PolitenessThrowError) as ast_error:
            self.run_ast_in(source)
        with self.assertRaises(PolitenessThrowError) as legacy_error:
            self.run_legacy(source)
        self.assertEqual(str(ast_error.exception), str(legacy_error.exception))


if __name__ == "__main__":
    unittest.main()
