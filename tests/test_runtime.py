import unittest

from polite_runner import RuntimeAPI, _eval_value, _split_args, run_politelang


class ExpressionParserTests(unittest.TestCase):
    def setUp(self):
        self.api = RuntimeAPI()

    def test_nested_call_arguments(self):
        self.assertEqual(_split_args('1, Upper("a,b"), Len("x,y")'), ['1', 'Upper("a,b")', 'Len("x,y")'])
        self.assertEqual(_eval_value('Len(Upper("a,b"))', self.api), 3)

    def test_quoted_commas_are_not_split(self):
        self.assertEqual(_eval_value('Upper("hello, world")', self.api), "HELLO, WORLD")

    def test_arithmetic_precedence(self):
        self.assertEqual(_eval_value("2 + 3 * 4", self.api), 14)
        self.assertEqual(_eval_value("(2 + 3) * 4", self.api), 20)

    def test_equal_precedence_is_left_associative(self):
        self.assertEqual(_eval_value("10 - 3 - 2", self.api), 5)
        self.assertEqual(_eval_value("20 / 2 / 2", self.api), 5)

    def test_division_by_zero_is_reported(self):
        with self.assertRaises(ZeroDivisionError):
            _eval_value("10 / 0", self.api)

    def test_execute_string_variable_does_not_evaluate_twice(self):
        output = run_politelang(
            'PleaseLet greeting = "hello, world"\n'
            'PleaseExecuteString greeting into result\n'
            'PleasePrint result'
        )
        self.assertEqual(output, ["hello, world"])

    def test_empty_argument_list(self):
        self.assertEqual(_split_args(""), [])


if __name__ == "__main__":
    unittest.main()
