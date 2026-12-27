# PoliteScript frontend and AST interpreter

The `polite` package exposes a lexer, parser, AST node model, and an
experimental AST tree-walking interpreter.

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
- `PleaseIf`, `PleaseIfElse`, `PleaseElse`, and `PleaseEnd` use the standardized conditional syntax.
- Arithmetic, comparisons, logical `And` / `Or` / `Not`, and named builtin calls.
- Boolean operators require `Yes` / `No` values. `Not` binds more tightly than `And`, and `And` more tightly than `Or`; parentheses can group expressions. `And` and `Or` short-circuit.
- Existing APIs registered by `api.load_all_apis()`.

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

The AST interpreter is opt-in and is not yet a drop-in replacement for the
legacy runner. In particular, AST module loading is not implemented, so
cross-module enforcement of `PleasePrivate` is not available yet. Typed
execution statements, module loading, comments/tracing, throw semantics,
several other legacy features still need AST support.

Use `python -m polite path/to/program.polite` for the AST interpreter.
Use `python polite_runner.py path/to/program.polite` when a script relies on
legacy-only syntax. File access is disabled by default; pass `--allow-fs`
only when the script needs sandboxed file access.

The AST engine is not claimed to be faster than the legacy runtime. Compare
representative workloads and profile game-like scripts before making
performance decisions.
