import unittest

from polite.interpreter import run_ast
from polite import parse
from polite.ast_nodes import Index, ListLiteral, ObjectLiteral


class CollectionLanguageTests(unittest.TestCase):
    def test_list_and_object_literals_and_indexing(self):
        source = (
            'PleaseLet items = [10, 20, 30]\n'
            'PleaseLet user = {"name": "Ada", age: 36}\n'
            'PleasePrint items[1]\n'
            'PleasePrint user["name"]\n'
            'PleasePrint user[ "age" ]'
        )
        self.assertEqual(run_ast(source), ["20", "Ada", "36"])

    def test_nested_collection_values(self):
        source = (
            'PleaseLet data = [{"score": 7}, {"score": 9}]\n'
            'PleasePrint data[1]["score"]'
        )
        self.assertEqual(run_ast(source), ["9"])

    def test_indexed_assignment_mutates_collection(self):
        source = (
            'PleaseLet values = [1, 2]\n'
            'PleaseSet values[0] = 9\n'
            'PleaseLet record = {"name": "Ada"}\n'
            'PleaseSet record["name"] = "Grace"\n'
            'PleasePrint values[0]\n'
            'PleasePrint record["name"]'
        )
        self.assertEqual(run_ast(source), ["9", "Grace"])

    def test_collection_helpers(self):
        source = (
            'PleaseLet values = [1, 2]\n'
            'PleaseLet appended = PleaseAppend(values, 3)\n'
            'PleaseLet inserted = PleaseInsert(values, 1, 8)\n'
            'PleasePrint PleaseLength(values)\n'
            'PleasePrint PleasePop(values)\n'
            'PleasePrint PleaseRemoveAt(values, 1)\n'
            'PleasePrint PleaseContains(values, 1)\n'
            'PleasePrint PleaseIndexOf(values, 1)\n'
            'PleaseLet data = {"x": 4, "y": 5}\n'
            'PleasePrint PleaseHas(data, "x")\n'
            'PleasePrint PleaseKeys(data)[0]'
        )
        self.assertEqual(run_ast(source), ["3", "3", "8", "True", "0", "True", "x"])

    def test_indexing_invalid_collection_is_rejected(self):
        with self.assertRaisesRegex(TypeError, "Indexing requires"):
            run_ast("PleasePrint 5[0]")


class OptionalFunctionArgumentTests(unittest.TestCase):
    def test_untyped_default_argument(self):
        source = (
            'PleaseCreateFunction Greet(name = "World"):\n'
            'PleaseReturn "Hello, " + name\n'
            'PleaseEnd\n'
            'PleasePrint Greet()\n'
            'PleasePrint Greet("Ada")'
        )
        self.assertEqual(run_ast(source), ["Hello, World", "Hello, Ada"])

    def test_typed_default_argument(self):
        source = (
            'PleaseCreateFunction SumPair(ShouldInt(a), ShouldInt(b = 10)):\n'
            'PleaseReturn a + b\n'
            'PleaseEnd\n'
            'PleasePrint SumPair(5)\n'
            'PleasePrint SumPair(5, 7)'
        )
        self.assertEqual(run_ast(source), ["15", "12"])

    def test_optional_arguments_can_be_omitted_only_at_the_end(self):
        with self.assertRaisesRegex(Exception, "Required parameters cannot follow"):
            parse("PleaseCreateFunction Bad(a = 1, b):\nPleaseEnd")

    def test_missing_required_and_extra_arguments_report_arity(self):
        source = (
            'PleaseCreateFunction SumPair(a, b = 2):\n'
            'PleaseReturn a + b\n'
            'PleaseEnd\n'
            'PleasePrint SumPair()'
        )
        with self.assertRaisesRegex(TypeError, "expects 1 to 2 args"):
            run_ast(source)

    def test_default_values_are_evaluated_when_function_is_defined(self):
        source = (
            'PleaseLet seed = 4\n'
            'PleaseCreateFunction ReadSeed(value = seed):\n'
            'PleaseReturn value\n'
            'PleaseEnd\n'
            'PleaseSet seed = 9\n'
            'PleasePrint ReadSeed()'
        )
        self.assertEqual(run_ast(source), ["4"])


if __name__ == "__main__":
    unittest.main()
