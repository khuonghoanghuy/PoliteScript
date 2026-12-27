# PoliteLang / PoliteScript

A beginner-friendly, general-purpose scripting language with its own language design and readable, distinctive `Please...` syntax. Python powers the implementation and runtime; PoliteScript syntax and semantics are independent of Python.

**[Open the PoliteScript documentation website](https://khuonghoanghuy.github.io/PoliteScript/)** (published with GitHub Pages).

## Development version

**Current development version: v0.0.4-dev.** The AST execution engine now supports:

- `polite/lexer.py`: tokenization with line/column locations and escaped strings.
- `polite/parser.py`: recursive-descent statement parser and Pratt expression parser.
- `polite/ast_nodes.py`: explicit expression, statement, function, loop, and switch nodes.
- `polite/interpreter.py`: direct AST tree-walking interpreter with bounded loops and function calls.
- `python -m polite`: opt-in CLI for the AST interpreter.

## Control-flow syntax

Conditional chains use PoliteScript's complete statement names:

```polite
PleaseIf score >= 90 then:
    PleasePrint "Excellent"
PleaseIfElse score >= 70 then:
    PleasePrint "Good"
PleaseElse then:
    PleasePrint "Keep practicing"
PleaseEnd
```

Counted loops use inclusive integer bounds and automatically count up or down:

```polite
PleaseFor number = 1 to 5 then:
    PleasePrint number
PleaseEnd

PleaseWhile number > 0 then:
    PleaseSet number = number - 1
PleaseEnd
```

Switch statements compare the target against each `Case` in order and execute only the first matching case. `PleaseElse:` is the optional default branch. Cases do not fall through.

```polite
PleaseSwitch status then:
    Case 200:
        PleasePrint "OK"
    Case 404:
        PleasePrint "Not found"
    PleaseElse:
        PleasePrint "Unknown status"
PleaseEnd
```

## Run the AST interpreter

```bash
python -m polite
python -m polite path/to/program.polite
python -m polite path/to/program.polite --allow-fs
```

The AST engine supports variables, assignments, print, arithmetic and comparison expressions, named builtin calls, user-defined functions, typed parameters, return values, recursion limits, conditional chains, counted and conditional loops, break, continue, switch/case, and registered Math/IO/Types builtins. `PleasePrivate` marks top-level variables and functions as private; the runtime exposes guarded public-export accessors for module integration. Cross-module imports and private access enforcement remain pending until AST module loading is implemented.

`PleaseFor variable = start to stop then:` requires integer bounds, includes both endpoints, and automatically selects an ascending or descending step. Loop iteration limits apply to both `PleaseFor` and `PleaseWhile`.

File access is disabled by default and can be enabled with `--allow-fs`; paths are restricted to the script directory.

**Compatibility status:** the AST interpreter is not yet a drop-in replacement for every legacy statement. Typed execution statements, module loading, comments/tracing, throw semantics, and several other legacy features still need AST support. Until parity tests pass, `polite_runner.py` remains available. The AST engine is not claimed to be faster yet; profile representative workloads before drawing performance conclusions.

## Run the legacy compatibility runtime

```bash
python polite_runner.py
python polite_runner.py path/to/program.polite
python polite_runner.py path/to/program.polite --allow-fs
python polite_runner.py path/to/program.polite --quiet
```

## Use the frontend from Python

```python
from polite import parse

tree = parse("PleaseLet total = (2 + 3) * 4\\nPleasePrint total")
print(tree)
```

Or execute source with the AST interpreter:

```python
from polite.interpreter import run_ast

output = run_ast("PleaseLet total = 6 * 7\\nPleasePrint total")
print("\\n".join(output))
```

## Tests and benchmarks

```bash
python -m unittest discover -s tests -v
python benchmarks/bench_frontend.py
python benchmarks/bench_interpreter.py
```

See [examples/README.md](examples/README.md) for the example catalog. The dedicated `examples/03_control_flow/control_flow.polite` program demonstrates the v0.0.4-dev AST control-flow syntax; other examples retain compatibility-runtime features where needed. See [TODO.md](TODO.md) for the migration plan.
