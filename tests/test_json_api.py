import json
import math
import unittest

from api.politeErrors import PolitenessJSONError
from polite.interpreter import RuntimeContext, run_ast


class JSONAPITests(unittest.TestCase):
    def test_parse_nested_json_values(self):
        source = '{"name":"PoliteScript","items":[1,2.5,true,false,null,{"ok":true}]}'
        parsed = RuntimeContext().builtins["PleaseJSONParse"](source)
        self.assertEqual(parsed, {
            "name": "PoliteScript",
            "items": [1, 2.5, True, False, None, {"ok": True}],
        })

    def test_parse_json_scalars(self):
        parse_json = RuntimeContext().builtins["PleaseJSONParse"]
        self.assertEqual(parse_json('"hello"'), "hello")
        self.assertEqual(parse_json("42"), 42)
        self.assertEqual(parse_json("2.5"), 2.5)
        self.assertIs(parse_json("true"), True)
        self.assertIs(parse_json("false"), False)
        self.assertIsNone(parse_json("null"))

    def test_parse_preserves_unicode(self):
        parsed = RuntimeContext().builtins["PleaseJSONParse"]('{"greeting":"Xin chào 🌸"}')
        self.assertEqual(parsed["greeting"], "Xin chào 🌸")

    def test_parse_reports_line_and_column(self):
        with self.assertRaises(PolitenessJSONError) as raised:
            RuntimeContext().builtins["PleaseJSONParse"]('{"name": "PoliteScript",\n "items": [1, 2,]}')
        message = str(raised.exception)
        self.assertIn("line 2", message)
        self.assertIn("column", message)

    def test_parse_rejects_nonstandard_numeric_constants(self):
        parse_json = RuntimeContext().builtins["PleaseJSONParse"]
        for source in ("NaN", "Infinity", "-Infinity"):
            with self.subTest(source=source):
                with self.assertRaisesRegex(PolitenessJSONError, "not valid JSON"):
                    parse_json(source)

    def test_parse_requires_string(self):
        with self.assertRaisesRegex(PolitenessJSONError, "expects a string"):
            RuntimeContext().builtins["PleaseJSONParse"](123)

    def test_stringify_nested_values_and_unicode(self):
        value = {"greeting": "Xin chào 🌸", "items": [1, 2.5, True, False, None]}
        serialized = RuntimeContext().builtins["PleaseJSONStringify"](value)
        self.assertEqual(json.loads(serialized), value)
        self.assertIn("🌸", serialized)

    def test_stringify_scalars(self):
        stringify = RuntimeContext().builtins["PleaseJSONStringify"]
        self.assertEqual(stringify(None), "null")
        self.assertEqual(stringify(True), "true")
        self.assertEqual(stringify(12), "12")
        self.assertEqual(stringify("hello"), '"hello"')

    def test_stringify_rejects_non_finite_numbers(self):
        with self.assertRaisesRegex(PolitenessJSONError, "non-finite"):
            RuntimeContext().builtins["PleaseJSONStringify"](math.nan)

    def test_stringify_rejects_unsupported_values(self):
        with self.assertRaisesRegex(PolitenessJSONError, "not JSON-serializable"):
            RuntimeContext().builtins["PleaseJSONStringify"](object())

    def test_stringify_rejects_circular_references(self):
        value = []
        value.append(value)
        with self.assertRaisesRegex(PolitenessJSONError, "circular"):
            RuntimeContext().builtins["PleaseJSONStringify"](value)

    def test_stringify_rejects_nested_non_finite_numbers(self):
        value = {"items": [1, {"value": math.inf}]}
        with self.assertRaisesRegex(PolitenessJSONError, "non-finite"):
            RuntimeContext().builtins["PleaseJSONStringify"](value)

    def test_stringify_rejects_nested_unsupported_values(self):
        value = {"items": [1, object()]}
        with self.assertRaisesRegex(PolitenessJSONError, "not JSON-serializable"):
            RuntimeContext().builtins["PleaseJSONStringify"](value)

    def test_ast_script_can_parse_and_serialize_json(self):
        source = (
            'PleaseLet payload = PleaseJSONParse("{\\\"name\\\":\\\"PoliteScript\\\",\\\"enabled\\\":true}")\n'
            'PleasePrint PleaseJSONStringify(payload)'
        )
        self.assertEqual(
            run_ast(source),
            ['{"name":"PoliteScript","enabled":true}'],
        )


if __name__ == "__main__":
    unittest.main()
