# PoliteLang / PoliteScript

A beginner-friendly scripting language based on Python, designed around readable, polite `Please...` statements.

## Development version

**Current development version: v0.0.2-dev.** This branch introduces a dedicated frontend package:

- `polite/lexer.py`: tokenization with line/column locations and escaped strings.
- `polite/parser.py`: recursive-descent statement parser and Pratt expression parser.
- `polite/ast_nodes.py`: explicit expression and statement nodes.
- `polite.parse(source)`: compile source into a `Program` AST.

The frontend is currently opt-in. The v0.0.1 runtime remains the default execution path while compatibility work and AST interpretation are developed. This release does **not** yet claim a runtime speedup; use the benchmark script to establish frontend measurements.

## Source layout

```text
.
├── polite_runner.py
├── polite/
│   ├── lexer.py
│   ├── parser.py
│   └── ast_nodes.py
├── api/
├── benchmarks/
├── examples/
└── tests/
```

The runtime loads built-in API modules through `api.load_all_apis()`. File access is disabled by default and can be enabled explicitly with `--allow-fs`.

## Run the existing runtime

```bash
python polite_runner.py
python polite_runner.py path/to/program.polite
python polite_runner.py path/to/program.polite --allow-fs
python polite_runner.py path/to/program.polite --quiet
```

## Try the new frontend

```python
from polite import parse

tree = parse("PleaseLet total = (2 + 3) * 4\nPleasePrint total")
print(tree)
```

## Tests and benchmark

```bash
python -m unittest discover -s tests -v
python benchmarks/bench_frontend.py
```

The frontend currently supports literals, names, function calls, unary and arithmetic/comparison expressions, variable declarations/assignments, print/return, if/else, while, break, and continue. Runtime integration and remaining language features are tracked in [TODO.md](TODO.md). See [CHANGELOG.md](CHANGELOG.md) for release notes.
