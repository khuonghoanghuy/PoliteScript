# PoliteScript frontend, AST interpreter, and addons

The `polite` package exposes the PoliteScript lexer, parser, AST tree-walking interpreter, and explicit Python addon loader.

## Execute a script

```python
from polite.interpreter import run_ast

output = run_ast("""
PleaseCreateFunction Multiply(ShouldInt(a), ShouldInt(b)):
    PleaseReturn a * b
PleaseEnd

PleasePrint Multiply(6, 7)
""")
print("\\n".join(output))
```

## Load a Python addon

```bash
python -m polite path/to/program.polite --addon path/to/addon.py
```

The CLI accepts multiple `--addon PATH` options. Addons must declare `ADDON_NAME`, `ADDON_VERSION`, and `POLITESCRIPT_ADDON_API_VERSION = 1`, and expose a callable `register(api)` function. Use `api.registration.register_builtins` to validate and register addon functions.

Python addons execute in the host process and are not sandboxed. Load only trusted code. See [the addon contract](../docs/addons.md) for the complete rules.

## Supported AST features

- Variable declaration and assignment.
- Public and `PleasePrivate` top-level variable declarations.
- `PleaseCreateFunction`, named calls, typed parameters, local scopes,
  return values, and bounded recursion.
- Public and private function declarations. Private functions remain callable
  from their defining script, but are hidden from the public-export accessor.
- `PleasePrint`, `PleaseIf`, `PleaseIfElse`, `PleaseElse`,
  `PleaseWhile`, `PleaseFor`, `PleaseSwitch`, `Case`, and
  `PleaseEnd`.
- `PleaseBreak` and `PleaseContinue` inside loops.
- Numeric variable bounds using `boundTo [minimum, maximum]`; the unused target-scope form is rejected.
- `PleaseExecuteInt`, `PleaseExecuteFloat`, `PleaseExecuteString`, and corresponding `PleaseSafeExecute*` statements.
- `PleaseGetModule` and `PleaseRunModule`, with sandboxed paths, caching, circular-import detection, and cross-module private-function enforcement.
- `PleaseComment`, `PleaseTrace`, `PleaseThrow`, and `PleaseSleepMs`.
- Source spans on AST nodes, filename-aware lexer/parser diagnostics, and filename/line/column annotations on runtime errors.
- Arithmetic, comparisons, logical `And` / `Or` / `Not`, and named builtin calls.
- Boolean operators require `Yes` / `No` values. `Not` binds more tightly than `And`, and `And` more tightly than `Or`; parentheses can group expressions. `And` and `Or` short-circuit.
- Built-in APIs registered by `api.load_all_apis()`.

## Control-flow details

- `PleaseIf` starts a conditional chain. Zero or more `PleaseIfElse`
  branches may follow, then an optional `PleaseElse then:` branch.
- `PleaseFor name = start to stop then:` iterates over inclusive integer
  bounds, automatically ascending or descending.
- `PleaseSwitch value then:` accepts one or more `Case expression:`
  branches and an optional `PleaseElse:` default. Only the first matching
  case executes; cases do not fall through.
- Both loop forms enforce the interpreter's configured iteration limit.

## Compatibility boundary

The AST interpreter is now the default CLI runtime. The repository acceptance suite executes every checked-in example and differentially checks the supported legacy constructs. The legacy runtime remains available with `python polite_runner.py --legacy ...`. Numeric range bounds use `boundTo [minimum, maximum]`; the unused target-scope form and split conditional aliases (`Please If`, `Please Else`, `Please End`) are deprecated with parser diagnostics. Use the standardized `PleaseIf` / `PleaseIfElse` / `PleaseElse` / `PleaseEnd` keywords.

Use `python -m polite path/to/program.polite` for the AST interpreter.
Use `python polite_runner.py path/to/program.polite` when a script relies on
legacy-only syntax. File access is disabled by default; pass `--allow-fs`
only when the script needs sandboxed file access.

The AST engine is not claimed to be faster than the legacy runtime. Compare
representative workloads and profile representative workloads before making performance decisions.
