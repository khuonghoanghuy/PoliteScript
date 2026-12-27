import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from api.politeErrors import PolitenessAccessError, PolitenessTypeError
from polite.interpreter import Interpreter, Permissions, RuntimeContext, run_ast
from polite import parse
from polite.parser import ParserError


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

    def test_if_ifelse_else_execution(self):
        source = (
            "PleaseLet value = 2\n"
            "PleaseIf value == 1 then:\n"
            "PleasePrint 10\n"
            "PleaseIfElse value == 2 then:\n"
            "PleasePrint 20\n"
            "PleaseElse then:\n"
            "PleasePrint 30\n"
            "PleaseEnd"
        )
        self.assertEqual(run_ast(source), ["20"])

    def test_for_inclusive_ascending_and_descending(self):
        ascending = (
            "PleaseFor i = 1 to 3 then:\n"
            "PleasePrint i\n"
            "PleaseEnd"
        )
        descending = (
            "PleaseFor i = 3 to 1 then:\n"
            "PleasePrint i\n"
            "PleaseEnd"
        )
        self.assertEqual(run_ast(ascending), ["1", "2", "3"])
        self.assertEqual(run_ast(descending), ["3", "2", "1"])

    def test_for_loop_limit_and_integer_bounds(self):
        with self.assertRaisesRegex(RuntimeError, "iteration limit"):
            Interpreter(max_loop_iterations=2).run(parse(
                "PleaseFor i = 1 to 3 then:\nPleasePrint i\nPleaseEnd"
            ))
        with self.assertRaisesRegex(TypeError, "integers"):
            run_ast("PleaseFor i = 1.5 to 3 then:\nPleaseEnd")

    def test_switch_case_and_default(self):
        source = (
            "PleaseLet value = 2\n"
            "PleaseSwitch value then:\n"
            "Case 1:\n"
            "PleasePrint 10\n"
            "Case 2:\n"
            "PleasePrint 20\n"
            "PleaseElse:\n"
            "PleasePrint 30\n"
            "PleaseEnd"
        )
        self.assertEqual(run_ast(source), ["20"])
        self.assertEqual(run_ast(source.replace("= 2", "= 9")), ["30"])

    def test_loop_control_cannot_escape_a_function(self):
        source = (
            "PleaseCreateFunction Bad():\n"
            "PleaseBreak\n"
            "PleaseEnd\n"
            "PleaseWhile Yes then:\n"
            "PleasePrint Bad()\n"
            "PleaseEnd"
        )
        with self.assertRaisesRegex(RuntimeError, "function boundary"):
            run_ast(source)

    def test_for_loop_preserves_private_variable_export_status(self):
        context = RuntimeContext()
        run_ast(
            "PleasePrivate PleaseLet counter = 99\n"
            "PleaseFor counter = 1 to 2 then:\n"
            "PleaseEnd",
            context=context,
        )
        with self.assertRaises(PolitenessAccessError):
            context.get_public("counter")

    def test_legacy_dynamic_guard_alias_is_accepted(self):
        self.assertEqual(run_ast(
            "PleaseCreateFunction Echo(ShoulDDynamic(value)):\n"
            "PleaseReturn value\n"
            "PleaseEnd\n"
            "PleasePrint Echo(7)"
        ), ["7"])

    def test_loop_limit(self):
        context = RuntimeContext()
        interpreter = Interpreter(context, max_loop_iterations=3)
        with self.assertRaisesRegex(RuntimeError, "iteration limit"):
            interpreter.run(parse("PleaseWhile Yes then:\nPleasePrint 1\nPleaseEnd"))

    def test_file_io_requires_permission(self):
        with self.assertRaises(PermissionError):
            run_ast('PleasePrint ReadFile("missing.txt")')

    def test_user_function_typed_parameters_and_return(self):
        source = (
            "PleaseCreateFunction Add(ShouldInt(a), ShouldInt(b)):\n"
            "PleaseReturn a + b\n"
            "PleaseEnd\n"
            "PleasePrint Add(20, 22)"
        )
        self.assertEqual(run_ast(source), ["42"])

    def test_function_local_scope_and_no_return(self):
        source = (
            "PleaseLet outside = 10\n"
            "PleaseCreateFunction Local(ShouldInt(value)):\n"
            "PleaseLet inside = value + 1\n"
            "PleaseReturn inside\n"
            "PleaseEnd\n"
            "PleasePrint Local(4)\n"
            "PleasePrint outside"
        )
        self.assertEqual(run_ast(source), ["5", "10"])

    def test_recursive_function(self):
        source = (
            "PleaseCreateFunction Factorial(ShouldInt(n)):\n"
            "PleaseIf n <= 1 then:\n"
            "PleaseReturn 1\n"
            "PleaseEnd\n"
            "PleaseReturn n * Factorial(n - 1)\n"
            "PleaseEnd\n"
            "PleasePrint Factorial(6)"
        )
        self.assertEqual(run_ast(source), ["720"])

    def test_function_type_guard_rejects_boolean_as_int(self):
        source = (
            "PleaseCreateFunction NeedsInt(ShouldInt(value)):\n"
            "PleaseReturn value\n"
            "PleaseEnd\n"
            "PleasePrint NeedsInt(Yes)"
        )
        with self.assertRaises(PolitenessTypeError):
            run_ast(source)

    def test_function_call_depth_is_bounded(self):
        source = (
            "PleaseCreateFunction Recurse(ShouldInt(n)):\n"
            "PleaseReturn Recurse(n + 1)\n"
            "PleaseEnd\n"
            "PleasePrint Recurse(0)"
        )
        with self.assertRaisesRegex(RuntimeError, "call depth"):
            run_ast(source, max_call_depth=8)

    def test_private_variable_is_marked_and_not_exportable(self):
        context = RuntimeContext()
        run_ast(
            "PleasePrivate PleaseLet secret = 123\n"
            "PleaseLet visible = 456",
            context=context,
        )
        self.assertEqual(context.get_public("visible"), 456)
        with self.assertRaises(PolitenessAccessError):
            context.get_public("secret")

    def test_private_function_is_callable_locally_but_not_exportable(self):
        context = RuntimeContext()
        run_ast(
            "PleasePrivate PleaseCreateFunction Internal():\n"
            "PleaseReturn 7\n"
            "PleaseEnd\n"
            "PleasePrint Internal()",
            context=context,
        )
        self.assertEqual(context.out, ["7"])
        with self.assertRaises(PolitenessAccessError):
            context.get_public_function("Internal")

    def test_typed_and_safe_execution(self):
        source = (
            'PleaseExecuteInt "42" into parsed\n'
            'PleaseSafeExecuteInt "not-a-number" into safe_value\n'
            'PleasePrint parsed\n'
            'PleasePrint IsSafe(safe_value)\n'
            'PleasePrint SafeError(safe_value)'
        )
        self.assertEqual(run_ast(source), ["42", "False", "Cannot coerce to Int: 'not-a-number'"])

    def test_comment_trace_and_quiet_mode(self):
        source = 'PleaseComment hello from AST\nPleaseTrace checkpoint'
        self.assertEqual(run_ast(source), ["[INFO] hello from AST", "[TRACE] checkpoint"])
        self.assertEqual(run_ast(source, RuntimeContext(quiet=True)), ["[TRACE] checkpoint"])

    def test_ast_module_public_function_and_private_enforcement(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "helper.polite").write_text(
                "PleaseCreateFunction Add(ShouldInt(a), ShouldInt(b)):\n"
                "PleaseReturn a + b\n"
                "PleaseEnd\n"
                "PleasePrivate PleaseCreateFunction Hidden():\n"
                "PleaseReturn 99\n"
                "PleaseEnd",
                encoding="utf-8",
            )
            context = RuntimeContext(permissions=Permissions(sandbox_root=root))
            self.assertEqual(run_ast(
                'PleaseGetModule "helper.polite" as Helper\n'
                'PleasePrint PleaseRunModule(Helper, "Add", 20, 22)',
                context=context,
            ), ["42"])
            with self.assertRaises(PolitenessAccessError):
                run_ast('PleasePrint PleaseRunModule(Helper, "Hidden")', context=context)
            run_ast('PleaseGetModule "helper.polite" as Alias', context=context)
            self.assertIs(context.modules["Helper"], context.modules["Alias"])

    def test_ast_module_sandbox_and_circular_import_guards(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "a.polite").write_text('PleaseGetModule "b.polite" as B', encoding="utf-8")
            (root / "b.polite").write_text('PleaseGetModule "a.polite" as A', encoding="utf-8")
            context = RuntimeContext(permissions=Permissions(sandbox_root=root))
            with self.assertRaisesRegex(ImportError, "Circular module"):
                run_ast('PleaseGetModule "a.polite" as A', context=context)
            with self.assertRaisesRegex(PermissionError, "escapes sandbox"):
                run_ast('PleaseGetModule "../outside.polite" as Outside', context=context)

    def test_runtime_errors_include_filename_and_statement_span(self):
        with self.assertRaises(NameError) as caught:
            run_ast("PleasePrint missing_value", filename="runtime_error.polite")
        self.assertIn("runtime_error.polite:1:1", str(caught.exception))
        self.assertEqual(caught.exception.filename, "runtime_error.polite")
        self.assertEqual(caught.exception.line, 1)

    def test_bound_to_range_clamps_declarations_and_assignments(self):
        source = (
            "PleaseLet score = 150 boundTo [0, 100]\n"
            "PleasePrint score\n"
            "PleaseSet score = -10\n"
            "PleasePrint score"
        )
        self.assertEqual(run_ast(source), ["100.0", "0.0"])

    def test_bound_rules_are_isolated_between_function_scopes(self):
        source = (
            "PleaseLet value = 5 boundTo [0, 10]\n"
            "PleaseCreateFunction LocalValue():\n"
            "PleaseLet value = 50 boundTo [0, 100]\n"
            "PleaseReturn value\n"
            "PleaseEnd\n"
            "PleasePrint LocalValue()\n"
            "PleaseSet value = 20\n"
            "PleasePrint value"
        )
        self.assertEqual(run_ast(source), ["50", "10.0"])

    def test_sleep_statement_accepts_zero_milliseconds(self):
        self.assertEqual(run_ast("PleaseSleepMs 0\nPleasePrint \"awake\""), ["awake"])

    def test_throw_semantics(self):
        with self.assertRaisesRegex(RuntimeError, r"\[RuntimeError\] stop now"):
            run_ast('PleaseThrow "stop now"')

    def test_return_outside_function_is_rejected(self):
        with self.assertRaisesRegex(RuntimeError, "inside a function"):
            run_ast("PleaseReturn 1")

    def test_break_outside_loop_is_rejected(self):
        with self.assertRaisesRegex(RuntimeError, "inside a loop"):
            run_ast("PleaseBreak")


class BooleanExpressionTests(unittest.TestCase):
    def test_and_has_higher_precedence_than_or(self):
        source = (
            "PleaseIf Yes Or No And No then:\n"
            "PleasePrint \"correct\"\n"
            "PleaseElse then:\n"
            "PleasePrint \"incorrect\"\n"
            "PleaseEnd"
        )
        self.assertEqual(run_ast(source), ["correct"])

    def test_not_binds_to_comparison_before_and(self):
        source = (
            "PleaseIf Not 1 < 2 And No then:\n"
            "PleasePrint \"incorrect\"\n"
            "PleaseElse then:\n"
            "PleasePrint \"correct\"\n"
            "PleaseEnd"
        )
        self.assertEqual(run_ast(source), ["correct"])

    def test_parenthesized_boolean_expressions(self):
        source = (
            "PleaseIf (Yes Or No) And (Not No) then:\n"
            "PleasePrint \"correct\"\n"
            "PleaseEnd"
        )
        self.assertEqual(run_ast(source), ["correct"])

    def test_and_or_short_circuit(self):
        self.assertEqual(run_ast(
            "PleaseIf No And Missing then:\n"
            "PleasePrint \"incorrect\"\n"
            "PleaseElse then:\n"
            "PleasePrint \"and short-circuited\"\n"
            "PleaseEnd\n"
            "PleaseIf Yes Or Missing then:\n"
            "PleasePrint \"or short-circuited\"\n"
            "PleaseEnd"
        ), ["and short-circuited", "or short-circuited"])

    def test_logical_operators_require_boolean_values(self):
        with self.assertRaisesRegex(TypeError, "requires Yes/No"):
            run_ast(
                "PleaseIf 1 And Yes then:\n"
                "PleasePrint \"never\"\n"
                "PleaseEnd"
            )
        with self.assertRaisesRegex(TypeError, "requires a Yes/No"):
            run_ast("PleasePrint Not 1")

    def test_incomplete_boolean_expression_fails_fast(self):
        with self.assertRaises(ParserError):
            parse("PleasePrint Yes And")


if __name__ == "__main__":
    unittest.main()
