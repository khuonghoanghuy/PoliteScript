# PoliteScript Addon Contract

PoliteScript supports two addon formats:

- **Native `.polite` addons** are written in PoliteScript and execute inside the same runtime context as the main program.
- **Python `.py` addons** are Python modules that register additional callable built-ins.

Both formats are loaded explicitly and before the main script runs.

## Run addons

Use `--addon PATH` and repeat it to load more than one addon:

```bash
python -m polite path/to/program.polite \
  --addon addons/native_tools.polite \
  --addon addons/python_tools.py
```

Paths are resolved from the process working directory. A native addon can define functions and top-level values that the main program can use. A Python addon registers callable built-ins through `register(api)`.

## Native PoliteScript addons

A native addon is an ordinary `.polite` source file. Its filename (without the extension) is used as its addon name, and its reported version is `native`.

Example: `addons/text_tools.polite`

```text
PleaseCreateFunction AddonGreet(ShouldString(name)):
    PleaseReturn "Hello, " + name + "!"
PleaseEnd
```

Main program:

```text
PleasePrint AddonGreet("PoliteScript")
```

The native addon is executed before the main program in the same runtime context, so its public functions and top-level values are available directly. If loading fails, the loader rolls back the runtime context changes made by that addon.

Native addons use the PoliteScript runtime's existing permissions and execution limits. They do not receive a separate Python host API.

## Python addons

Every Python addon module must define:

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

## Shared loading rules

- Addon names must be unique across both formats in one loader.
- Loading the same resolved file path twice through one loader returns its existing loaded-addon record without executing it again.
- Unsupported file extensions are rejected.
- Python built-in names must follow the shared registration contract: identifier-like names and callable values.
- Duplicate built-in names are rejected. A Python addon cannot silently replace a Core built-in or a previously registered addon function.
- If Python `register(api)` raises an exception, changes to `api.builtins` are rolled back.
- If a native addon fails, its runtime-context changes and output are rolled back.

## Python trust boundary

**Python addons are not sandboxed.** Importing a `.py` addon executes Python code in the PoliteScript host process with the permissions of that process. The `--allow-fs` option controls PoliteScript's own sandboxed file APIs; it does not restrict Python addon code.

Native `.polite` addons execute through the PoliteScript interpreter and use its runtime permissions. Only load Python addons whose source you trust.

## Python API

The loader is also available to Python applications:

```python
from polite.addons import AddonLoader
from polite.interpreter import RuntimeContext

context = RuntimeContext()
loader = AddonLoader(context)
native = loader.load("path/to/native_addon.polite")
python = loader.load("path/to/python_addon.py")
print(native.name, native.version)
print(python.name, python.version)
```

The current Python addon API version is exposed as `polite.addons.ADDON_API_VERSION`.
