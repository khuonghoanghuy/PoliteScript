# PoliteLang / PoliteScript

A beginner-friendly scripting language based on Python, designed around readable, polite `Please...` statements.

## Development version

**Current development version: v0.0.3-dev.** The project now has an experimental AST execution engine:

- `polite/lexer.py`: tokenization with line/column locations and escaped strings.
- `polite/parser.py`: recursive-descent statement parser and Pratt expression parser.
- `polite/ast_nodes.py`: explicit expression and statement nodes.
- `polite/interpreter.py`: direct AST tree-walking interpreter. Expressions are evaluated from nodes, not reparsed from strings.
- `python -m polite`: opt-in CLI for the AST interpreter.

## Run the AST interpreter

```bash
python -m polite
python -m polite path/to/program.polite
python -m polite path/to/program.polite --allow-fs
```

The current AST engine supports variables, assignments, print, arithmetic and comparison expressions, named builtin calls, if/else, while, break, continue, and registered Math/IO/Types builtins. File access is disabled by default and can be enabled with `--allow-fs`; paths are restricted to the script directory.

**Compatibility status:** the AST interpreter is executable, but it is not yet a drop-in replacement for the legacy runner. User-defined functions, typed execution statements, module loading, private declarations, and several other legacy statements still need AST grammar and runtime support. Until parity tests pass, `polite_runner.py` remains available for those scripts. The AST engine is not claimed to be faster yet; profile representative game workloads before drawing performance conclusions.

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

See [examples/README.md](examples/README.md) for runnable legacy-runtime examples and [TODO.md](TODO.md) for the migration plan.
