import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from polite.addons import ADDON_API_VERSION, AddonLoadError, AddonLoader
from polite.interpreter import RuntimeContext, run_ast
from polite.__main__ import main


class AddonLoaderTests(unittest.TestCase):
    def write_addon(self, folder, source, name="sample_addon.py"):
        path = Path(folder) / name
        path.write_text(source, encoding="utf-8")
        return path

    def addon_source(self, register_body, name="SampleAddon", version="1.0.0", api_version=None):
        if api_version is None:
            api_version = ADDON_API_VERSION
        return (
            f'ADDON_NAME = "{name}"\n'
            f'ADDON_VERSION = "{version}"\n'
            f'POLITESCRIPT_ADDON_API_VERSION = {api_version}\n'
            f'{register_body}\n'
        )

    def test_load_addon_and_call_builtin_from_script(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self.write_addon(
                folder,
                self.addon_source(
                    "def register(api):\n"
                    "    api.builtins['AddonDouble'] = lambda value: value * 2"
                ),
            )
            context = RuntimeContext()
            loader = AddonLoader(context)
            loaded = loader.load(path)
            self.assertEqual(loaded.name, "SampleAddon")
            self.assertEqual(loaded.version, "1.0.0")
            self.assertEqual(run_ast("PleasePrint AddonDouble(21)", context), ["42"])
            self.assertEqual(loader.load(path), loaded)
            self.assertEqual(len(loader.loaded), 1)

    def test_native_polite_addon_exposes_function_to_main_script(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self.write_addon(
                folder,
                'PleaseCreateFunction AddonGreet(ShouldString(name)):\n'
                '    PleaseReturn "Hello, " + name + "!"\n',
                name="greetings.polite",
            )
            context = RuntimeContext()
            loader = AddonLoader(context)
            loaded = loader.load(path)
            self.assertEqual(loaded.name, "greetings")
            self.assertEqual(loaded.version, "native")
            self.assertEqual(
                run_ast('PleasePrint AddonGreet("PoliteScript")', context),
                ["Hello, PoliteScript!"],
            )
            self.assertEqual(loader.load(path), loaded)
            self.assertEqual(len(loader.loaded), 1)

    def test_native_addon_failure_rolls_back_context(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self.write_addon(
                folder,
                'PleaseCreateFunction TemporaryAddonFunction():\n'
                '    PleaseReturn 1\n'
                'PleaseThrow "addon failed"\n',
                name="broken.polite",
            )
            context = RuntimeContext()
            before_functions = dict(context.functions)
            with self.assertRaisesRegex(AddonLoadError, "Native addon 'broken' failed"):
                AddonLoader(context).load(path)
            self.assertEqual(context.functions, before_functions)
            self.assertNotIn("TemporaryAddonFunction", context.functions)

    def test_duplicate_addon_name_is_rejected_across_formats(self):
        with tempfile.TemporaryDirectory() as folder:
            loader = AddonLoader(RuntimeContext())
            native = self.write_addon(
                folder,
                'PleaseCreateFunction NativeOnly():\n    PleaseReturn 1\n',
                name="shared.polite",
            )
            python = self.write_addon(
                folder,
                self.addon_source("def register(api):\n    pass", name="shared"),
                name="shared.py",
            )
            loader.load(native)
            with self.assertRaisesRegex(AddonLoadError, "already loaded"):
                loader.load(python)

    def test_cli_loads_native_addon_before_running_script(self):
        with tempfile.TemporaryDirectory() as folder:
            addon = self.write_addon(
                folder,
                'PleaseCreateFunction AddonGreeting():\n'
                '    PleaseReturn "addon ready"\n',
                name="greeting.polite",
            )
            script = Path(folder) / "main.polite"
            script.write_text("PleasePrint AddonGreeting()", encoding="utf-8")
            stdout = io.StringIO()
            stderr = io.StringIO()
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                status = main([str(script), "--addon", str(addon)])
            self.assertEqual(status, 0)
            self.assertEqual(stdout.getvalue().strip(), "addon ready")
            self.assertIn("[ADDON] Loaded greeting vnative", stderr.getvalue())

    def test_load_addon_and_call_builtin_from_script(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self.write_addon(
                folder,
                self.addon_source(
                    "def register(api):\n"
                    "    api.builtins['AddonDouble'] = lambda value: value * 2"
                ),
            )
            context = RuntimeContext()
            loader = AddonLoader(context)
            loaded = loader.load(path)
            self.assertEqual(loaded.name, "SampleAddon")
            self.assertEqual(loaded.version, "1.0.0")
            self.assertEqual(run_ast("PleasePrint AddonDouble(21)", context), ["42"])
            self.assertEqual(loader.load(path), loaded)
            self.assertEqual(len(loader.loaded), 1)

    def test_reference_addon_uses_shared_registration_contract(self):
        repository_root = Path(__file__).resolve().parents[1]
        addon_path = repository_root / "examples" / "addons" / "hello_addon.py"
        context = RuntimeContext()
        loaded = AddonLoader(context).load(addon_path)
        self.assertEqual(loaded.name, "HelloAddon")
        self.assertEqual(
            run_ast('PleasePrint AddonGreet("PoliteScript")', context),
            ["Hello, PoliteScript! This greeting came from an addon."],
        )

    def test_cli_loads_addon_before_running_script(self):
        with tempfile.TemporaryDirectory() as folder:
            addon = self.write_addon(
                folder,
                self.addon_source(
                    "def register(api):\n"
                    "    api.builtins['AddonGreeting'] = lambda: 'addon ready'"
                ),
            )
            script = Path(folder) / "main.polite"
            script.write_text("PleasePrint AddonGreeting()", encoding="utf-8")
            stdout = io.StringIO()
            stderr = io.StringIO()
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                status = main([str(script), "--addon", str(addon)])
            self.assertEqual(status, 0)
            self.assertEqual(stdout.getvalue().strip(), "addon ready")
            self.assertIn("[ADDON] Loaded SampleAddon v1.0.0", stderr.getvalue())

    def test_registration_failure_rolls_back_partial_changes(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self.write_addon(
                folder,
                self.addon_source(
                    "def register(api):\n"
                    "    api.builtins['TemporaryAddonValue'] = lambda: 1\n"
                    "    raise RuntimeError('registration exploded')"
                ),
            )
            context = RuntimeContext()
            before = dict(context.builtins)
            with self.assertRaisesRegex(AddonLoadError, "registration failed"):
                AddonLoader(context).load(path)
            self.assertEqual(context.builtins, before)

    def test_missing_register_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self.write_addon(
                folder,
                self.addon_source("value = 42"),
            )
            with self.assertRaisesRegex(AddonLoadError, "register"):
                AddonLoader(RuntimeContext()).load(path)

    def test_incompatible_api_version_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self.write_addon(
                folder,
                self.addon_source("def register(api):\n    pass", api_version=999),
            )
            with self.assertRaisesRegex(AddonLoadError, "supports 1"):
                AddonLoader(RuntimeContext()).load(path)

    def test_duplicate_addon_name_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            source = self.addon_source("def register(api):\n    pass")
            first = self.write_addon(folder, source, "first.py")
            second = self.write_addon(folder, source, "second.py")
            loader = AddonLoader(RuntimeContext())
            loader.load(first)
            with self.assertRaisesRegex(AddonLoadError, "already loaded"):
                loader.load(second)

    def test_missing_file_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            missing = Path(folder) / "missing.py"
            with self.assertRaisesRegex(AddonLoadError, "does not exist"):
                AddonLoader(RuntimeContext()).load(missing)


if __name__ == "__main__":
    unittest.main()
