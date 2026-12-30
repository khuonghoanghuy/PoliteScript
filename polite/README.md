# PoliteScript frontend, AST interpreter, and addons

The `polite` package exposes the PoliteScript lexer, parser, AST tree-walking interpreter, and explicit addon loader.

## Execute a script

```python
from polite import run_ast

output = run_ast('PleasePrint "Hello!"')
print("\\n".join(output))
```

## Load addons

The CLI accepts repeatable `--addon PATH` options for both native PoliteScript and Python addons:

```bash
python -m polite path/to/program.polite \
  --addon path/to/native_addon.polite \
  --addon path/to/python_addon.py
```

Native addons execute in the same runtime context and can expose public functions and top-level values to the main program. Python addons use the `ADDON_NAME`, `ADDON_VERSION`, `POLITESCRIPT_ADDON_API_VERSION = 1`, and `register(api)` contract. Python addons execute in the host process and are not sandboxed. See [the addon contract](../docs/addons.md) for details.

## Supported AST features

- Variable declaration and assignment.
- User-defined functions and optional positional arguments.
- Lists, objects, indexing, and indexed assignment.
- `PleaseGetModule` and `PleaseRunModule`, with sandboxed paths, caching, circular-import detection, and cross-module private-function enforcement.
- `PleaseComment`, `PleaseTrace`, `PleaseThrow`, and `PleaseSleepMs`.
- Source spans on AST nodes, filename-aware lexer/parser diagnostics, and filename/line/column annotations on runtime errors.
- Arithmetic, comparisons, logical `And` / `Or` / `Not`, and named builtin calls.
- Boolean operators require `Yes` / `No` values. `Not` binds more tightly than `And`, and `And` more tightly than `Or`; parentheses can group expressions. `And` and `Or` short-circuit.
- Built-in APIs registered by `api.load_all_apis()`.
