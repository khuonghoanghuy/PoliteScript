import unittest

from polite.interpreter import Interpreter, RuntimeContext, run_ast


class ASTInterpreterTests(unittest.TestCase):
    def test_variables_arithmetic_and_builtin_calls(self):
        self.assertEqual(run_ast(
            'PleaseLet total = (2 + 3) * 4\n'
            'PleasePrint total\n'
            'PleasePrint Upper("hello")'
        ), ["20", "HELLO"])

    def test_if_else_and_while(self):
        source = (
            "PleaseLet count = 0\n"
            "PleaseWhile count < 5 then:\n"
            "PleaseSet count = count + 1\n"
            "PleaseEnd\n"
            "PleaseIf count == 5 then:\n"
            "PleasePrint count\n"
            "PleaseElse then:\n"
            "PleasePrint 0\n"
            "PleaseEnd"
        )
        self.assertEqual(run_ast(source), ["5"])

    def test_break_and_continue(self):
        source = (
            "PleaseLet n = 0\n"
            "PleaseWhile n < 10 then:\n"
            "PleaseSet n = n + 1\n"
            "PleaseIf n == 3 then:\n"
            "PleaseContinue\n"
            "PleaseEnd\n"
            "PleaseIf n == 5 then:\n"
            "PleaseBreak\n"
            "PleaseEnd\n"
            "PleasePrint n\n"
            "PleaseEnd"
        )
        self.assertEqual(run_ast(source), ["1", "2", "4"])

    def test_loop_limit(self):
        context = RuntimeContext()
        interpreter = Interpreter(context, max_loop_iterations=3)
        from polite import parse
        with self.assertRaisesRegex(RuntimeError, "iteration limit"):
            interpreter.run(parse("PleaseWhile Yes then:\nPleasePrint 1\nPleaseEnd"))

    def test_file_io_requires_permission(self):
        with self.assertRaises(PermissionError):
            run_ast('PleasePrint ReadFile("missing.txt")')


if __name__ == "__main__":
    unittest.main()
