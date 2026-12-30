A fun, experimental scripting language with its own syntax and semantics. Python powers the implementation; PoliteScript is its own language.

**[Documentation website](https://khuonghoanghuy.github.io/PoliteScript/)** · **[Examples](examples/README.md)** · **[Addon guide](docs/addons.md)** · **[Changelog](CHANGELOG.md)**

## Requirements

- Python 3.10+

## Run

```bash
python polite_runner.py examples/01_hello_world/hello_world.polite
```

You can also use the CLI entry point:

```bash
python -m polite examples/01_hello_world/hello_world.polite
```

### Load addons

PoliteScript accepts native `.polite` addons and Python `.py` addons. Both are loaded before the main program:

```bash
python -m polite path/to/program.polite \
  --addon addons/native_tools.polite \
  --addon addons/python_tools.py
```

Native addons are ordinary PoliteScript files whose public functions and top-level values become available to the main program. Python addons must implement the contract documented in [docs/addons.md](docs/addons.md). Python addons execute with the host process's permissions and are **not sandboxed**. Only load Python addons you trust.

For programs that still require legacy-only behavior, explicitly select the compatibility runtime:

```bash
python polite_runner.py path/to/program.polite --legacy
```
