import unittest

from polite import LexerError, ParserError, parse, tokenize
from polite.ast_nodes import Binary, If, Let, Print, Program, While


class LexerTests(unittest.TestCase):
    def test_tokenizes_keywords_numbers_and_operators(self):
        tokens = tokenize("PleaseLet count = 12 + 3.5")
        self.assertEqual([t.kind for t in tokens[:-1]], [
            "IDENT", "IDENT", "OP", "INT", "OP", "FLOAT"
        ])

    def test_string_escapes_and_comments(self):
        tokens = tokenize('PleasePrint "line\\nnext" # ignored')
        self.assertEqual(tokens[1].value, "line\nnext")

    def test_tracks_line_and_column(self):
        token = tokenize("PleasePrint 1\n  @")[0]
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

    def test_reports_invalid_syntax(self):
        with self.assertRaises(ParserError):
            parse("PleaseLet = 3")


if __name__ == "__main__":
    unittest.main()
