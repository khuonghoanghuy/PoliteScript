# PoliteScript examples

Run any checked-in example from the repository root with the AST interpreter:

```bash
python polite_runner.py examples/01_getting_started/hello_world.polite
```

Run AST-compatible examples with the newer interpreter:

```bash
python -m polite examples/03_control_flow/control_flow.polite
```

Examples that use filesystem access require the explicit `--allow-fs` flag. File paths are resolved relative to the script file and confined to its sandbox directory. All checked-in examples are included in the AST acceptance suite; `polite_runner.py --legacy` remains available for explicitly retained legacy-only programs.

## Example map

| Folder | What it demonstrates |
| --- | --- |
| `01_getting_started/` | Printing, variables, and basic expressions |
| `02_math/` | Arithmetic and math built-ins |
| `03_control_flow/` | Current conditional syntax, for/while loops, switch/case, break, and continue |
| `04_functions/` | User-defined functions and return values |
| `05_types/` | Typed function parameters |
| `06_safe_execution/` | Safe conversions and fallback values |
| `07_strings_and_builtins/` | String helpers and nested calls |
| `08_file_io/` | Sandboxed file operations |
| `09_json/` | JSON parsing and serialization |
| `10_collections/` | List/object literals, indexing, mutation, and optional function arguments |

The `control_flow.polite` example demonstrates the complete current control-flow grammar. Every example in this folder is exercised by the AST acceptance suite.
