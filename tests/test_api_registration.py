import unittest

from api.registration import register_builtins
from polite.interpreter import RuntimeContext


class APIRegistrationContractTests(unittest.TestCase):
    def test_all_api_modules_register_callable_builtins(self):
        context = RuntimeContext()
        self.assertEqual(len(context.builtins), 46)
        self.assertTrue(all(callable(value) for value in context.builtins.values()))

    def test_duplicate_names_are_rejected_without_mutation(self):
        context = RuntimeContext()
        before = dict(context.builtins)
        with self.assertRaisesRegex(ValueError, "duplicate built-in"):
            register_builtins(context, {"Add": lambda: None, "NewOne": lambda: None}, "test.module")
        self.assertEqual(context.builtins, before)

    def test_non_callable_values_are_rejected_without_mutation(self):
        context = RuntimeContext()
        with self.assertRaisesRegex(TypeError, "non-callable"):
            register_builtins(context, {"NotCallable": 42}, "test.module")
        self.assertNotIn("NotCallable", context.builtins)

    def test_invalid_names_are_rejected_without_mutation(self):
        context = RuntimeContext()
        before = dict(context.builtins)
        with self.assertRaisesRegex(ValueError, "invalid built-in"):
            register_builtins(context, {"valid": lambda: None, "not-valid": lambda: None}, "test.module")
        self.assertEqual(context.builtins, before)

    def test_context_must_expose_builtin_dictionary(self):
        with self.assertRaisesRegex(TypeError, "api.builtins to be a dict"):
            register_builtins(object(), {"Valid": lambda: None}, "test.module")


if __name__ == "__main__":
    unittest.main()
