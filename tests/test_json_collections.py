import unittest

from polite.interpreter import run_ast


class JSONCollectionInteropTests(unittest.TestCase):
    def test_json_values_can_be_indexed_mutated_and_serialized(self):
        source = (
            'PleaseLet data = PleaseJSONParse("{\\"items\\":[1,2]}")\n'
            'PleaseLet appended = PleaseAppend(data["items"], 3)\n'
            'PleaseSet data["items"][0] = 9\n'
            'PleasePrint PleaseJSONStringify(data)'
        )
        self.assertEqual(run_ast(source), ['{"items":[9,2,3]}'])


if __name__ == "__main__":
    unittest.main()
