# PoliteScript examples

Run compatibility-runtime examples from the repository root:

```bash
python polite_runner.py examples/01_getting_started/hello_world.polite
```

Run AST-compatible examples with the newer interpreter:

```bash
python -m polite examples/03_control_flow/control_flow.polite
```

Examples that use filesystem access require the explicit `--allow-fs` flag. File paths are resolved relative to the example file's directory and confined to its sandbox directory.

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

The dedicated `control_flow.polite` example targets the AST interpreter and demonstrates the v0.0.4-dev control-flow grammar. The remaining examples preserve compatibility-runtime demonstrations where they use legacy-only statements or APIs; their block delimiters and conditional keywords have been updated to the current `Please...` spelling.
