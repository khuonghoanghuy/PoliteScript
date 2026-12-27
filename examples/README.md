# PoliteScript Examples

A collection of small, runnable `.polite` programs grouped by topic.

## Run an example

From the repository root:

```bash
python polite_runner.py examples/01_getting_started/hello_world.polite
```

For examples that read or write files, explicitly enable sandboxed file access:

```bash
python polite_runner.py examples/08_file_io/write_note.polite --allow-fs
```

File paths are resolved relative to the example file's directory. File access is disabled by default.

## Example map

| Folder | What it demonstrates |
| --- | --- |
| `01_getting_started/` | Printing, variables, and basic expressions |
| `02_math/` | Arithmetic and math built-ins |
| `03_control_flow/` | Conditions, while loops, break, and continue |
| `04_functions/` | User-defined functions and return values |
| `05_types/` | Typed function parameters |
| `06_safe_execution/` | Safe conversions and fallback values |
| `07_strings_and_builtins/` | String helpers and nested calls |
| `08_file_io/` | Sandboxed file operations |

These examples currently target the compatibility runtime in `polite_runner.py`.
The AST interpreter now supports user-defined functions and private declarations,
but its grammar and builtin coverage are still a subset of the legacy runtime.
Do not assume every example runs unchanged through `python -m polite` yet.
