import unittest

from polite import LexerError, ParserError, parse, tokenize
from polite.ast_nodes import Binary, For, If, Switch, While


class LexerTests(unittest.TestCase):
    def test_tokenizes_keywords_numbers_and_operators(self):
        tokens = tokenize("PleaseLet count = 12 + 3.5")
        self.assertEqual([t.kind for t in tokens[:-1]], [
            "IDENT", "IDENT", "OP", "INT", "OP", "FLOAT"
        ])

    def test_string_escapes_and_comments(self):
        tokens = tokenize('PleasePrint "line\\nnext" # ignored')
        self.assertEqual(tokens[1].value, "line\nnext")

    def test_string_escape_compatibility(self):
        source = r'''PleasePrint "slash: \\ quote: \" hex: \x41 unicode: \u03A9 unknown: \q"'''
        value = tokenize(source)[1].value
        self.assertEqual(value, 'slash: \\ quote: " hex: A unicode: Ω unknown: \\q')

    def test_triple_quoted_multiline_strings(self):
        source = "PleasePrint '''first\nsecond'''\n" + 'PleasePrint """third\nfourth"""'
        tokens = tokenize(source)
        self.assertEqual(tokens[1].value, "first\nsecond")
        self.assertEqual(tokens[4].value, "third\nfourth")

    def test_single_quoted_strings_reject_raw_newlines(self):
        with self.assertRaisesRegex(LexerError, "Unterminated string literal"):
            tokenize('"first\nsecond"')

    def test_unterminated_triple_string_includes_filename(self):
        with self.assertRaises(LexerError) as caught:
            tokenize('"""unfinished', filename="strings.polite")
        self.assertIn("strings.polite:1:1", str(caught.exception))

    def test_tracks_line_and_column(self):
        token = tokenize("PleasePrint 1")[0]
        self.assertEqual((token.line, token.column), (1, 1))
        with self.assertRaises(LexerError) as caught:
            tokenize("PleasePrint 1\n  @")
        self.assertEqual((caught.exception.line, caught.exception.column), (2, 3))


class ParserTests(unittest.TestCase):
    def test_precedence_and_left_associativity(self):
        program = parse("PleaseLet answer = 10 - 3 - 2 * 4")
        expr = program.statements[0].value
        self.assertIsInstance(expr, Binary)
        self.assertEqual(expr.operator, "-")
        self.assertEqual(expr.left.operator, "-")
        self.assertEqual(expr.right.operator, "*")

    def test_calls_and_nested_arguments(self):
        program = parse('PleasePrint Join(Upper("a,b"), Len("xyz"))')
        call = program.statements[0].value
        self.assertEqual(len(call.arguments), 2)

    def test_if_else_and_while_blocks(self):
        program = parse(
            "PleaseIf Yes then:\n"
            "PleasePrint 1\n"
            "PleaseElse then:\n"
            "PleasePrint 2\n"
            "PleaseEnd\n"
            "PleaseWhile No then:\n"
            "PleasePrint 3\n"
            "PleaseEnd"
        )
        self.assertIsInstance(program.statements[0], If)
        self.assertIsInstance(program.statements[1], While)

    def test_if_ifelse_else_chain(self):
        program = parse(
            "PleaseIf No then:\n"
            "PleasePrint 0\n"
            "PleaseIfElse Yes then:\n"
            "PleasePrint 1\n"
            "PleaseElse then:\n"
            "PleasePrint 2\n"
            "PleaseEnd"
        )
        self.assertIsInstance(program.statements[0], If)
        self.assertIsInstance(program.statements[0].otherwise[0], If)

    def test_for_and_switch_syntax(self):
        program = parse(
            "PleaseFor i = 1 to 3 then:\n"
            "PleasePrint i\n"
            "PleaseEnd\n"
            "PleaseSwitch i then:\n"
            "Case 3:\n"
            "PleasePrint 30\n"
            "PleaseElse:\n"
            "PleasePrint 0\n"
            "PleaseEnd"
        )
        self.assertIsInstance(program.statements[0], For)
        self.assertIsInstance(program.statements[1], Switch)
        self.assertEqual(len(program.statements[1].cases), 1)

    def test_reports_invalid_syntax(self):
        with self.assertRaises(ParserError):
            parse("PleaseLet = 3")

    def test_legacy_split_conditionals_are_rejected_with_migration_hint(self):
        with self.assertRaisesRegex(ParserError, "Legacy split conditional syntax is deprecated"):
            parse("Please If Yes then:\nPlease End")

    def test_target_scope_bound_clause_is_rejected(self):
        with self.assertRaisesRegex(ParserError, "target-scope bounds are deprecated"):
            parse("PleaseLet value = 1 boundTo other")

    def test_parser_diagnostic_includes_filename(self):
        with self.assertRaises(ParserError) as caught:
            parse("PleaseLet = 3", filename="broken.polite")
        self.assertIn("broken.polite:1:11", str(caught.exception))
        self.assertEqual(caught.exception.filename, "broken.polite")

    def test_ast_nodes_include_source_spans(self):
        program = parse("PleaseLet total = 1 + 2\nPleasePrint total", filename="sample.polite")
        declaration = program.statements[0]
        self.assertEqual(declaration.span.filename, "sample.polite")
        self.assertEqual((declaration.span.start_line, declaration.span.start_column), (1, 1))
        self.assertEqual(declaration.value.span.start_line, 1)
        self.assertEqual(program.statements[1].span.start_line, 2)


if __name__ == "__main__":
    unittest.main()
