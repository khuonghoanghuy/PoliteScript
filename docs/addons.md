# PoliteScript Addon Contract

PoliteScript addons are trusted Python modules that register additional callable built-ins on a runtime context. They do not change the PoliteScript grammar or require edits to the Core API modules.

## Run an addon

Use the AST CLI and pass the addon path explicitly:

```bash
python -m polite path/to/program.polite --addon path/to/addon.py
```

Repeat `--addon` to load more than one addon. Addons are loaded before the PoliteScript source is executed. Paths are resolved from the process working directory.

A reference addon is available at `examples/addons/hello_addon.py`.

## Required module contract

Every addon module must define:

- `ADDON_NAME`: a non-empty string unique among addons loaded into the same loader.
- `ADDON_VERSION`: a non-empty version string.
- `POLITESCRIPT_ADDON_API_VERSION`: the integer `1` for this contract.
- `register(api)`: a callable that registers the addon's built-ins on the supplied runtime context.

Example:

```python
from api.registration import register_builtins

ADDON_NAME = "HelloAddon"
ADDON_VERSION = "0.1.0"
POLITESCRIPT_ADDON_API_VERSION = 1

def greet(name="World"):
    return f"Hello, {name}!"

def register(api):
    register_builtins(api, {"AddonGreet": greet}, __name__)
```

Then a PoliteScript program can call the registered function:

```text
PleasePrint AddonGreet("PoliteScript")
```

## Registration rules

- Addon functions are registered in the runtime's existing built-in namespace.
- Built-in names must follow the shared registration contract: identifier-like names and callable values.
- Duplicate built-in names are rejected. An addon cannot silently replace a Core built-in or a previously registered addon function.
- An addon name cannot be loaded twice from different paths into the same loader.
- Loading the same resolved file path twice through one loader returns the existing loaded-addon record without executing it again.
- If `register(api)` raises an exception, changes to `api.builtins` are rolled back.

## Python trust boundary

**Addons are not sandboxed.** Importing an addon executes Python code in the PoliteScript host process with the permissions of that process. The `--allow-fs` option controls PoliteScript's own sandboxed file APIs; it does not restrict Python addon code.

Only load addons whose source you trust. Do not treat addon API-version checks or registration rollback as a security sandbox.

## Python API

The loader is also available to Python applications:

```python
from polite.addons import AddonLoader
from polite.interpreter import RuntimeContext

context = RuntimeContext()
loader = AddonLoader(context)
loaded = loader.load("path/to/addon.py")
print(loaded.name, loaded.version)
```

The current addon API version is exposed as `polite.addons.ADDON_API_VERSION`.
