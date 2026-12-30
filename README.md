# PoliteScript

A general-purpose scripting language with its own syntax and semantics. Python powers the implementation; PoliteScript is its own language.

**[Documentation website](https://khuonghoanghuy.github.io/PoliteScript/)** · **[Examples](examples/README.md)** · **[Addon guide](docs/addons.md)** · **[Changelog](CHANGELOG.md)**

## Requirements

- Python 3.10 or newer.
- No third-party Python packages are required for the core interpreter.
- CI tests Python 3.10, 3.11, and 3.12.

## Installation

PoliteScript is currently run directly from its source repository; a PyPI package is not published yet.

```bash
git clone https://github.com/khuonghoanghuy/PoliteScript.git
cd PoliteScript
python --version
```

## Run a script

The AST interpreter is the default runtime:

```bash
python -m polite examples/03_control_flow/control_flow.polite
```

The compatibility runner is also available:

```bash
python polite_runner.py examples/03_control_flow/control_flow.polite
```

## Load addons

PoliteScript supports native `.polite` addons and Python `.py` addons. Addons load before the main program, and the option can be repeated:

```bash
python -m polite path/to/program.polite \
  --addon examples/addons/hello_native.polite \
  --addon examples/addons/hello_addon.py
```

Native addons are written in PoliteScript and expose their public functions and top-level values to the main program. Python addons register callable built-ins through the documented `register(api)` contract. Python addons execute with host-process permissions and are **not sandboxed**. Only load Python addons you trust. See [the addon guide](docs/addons.md).

## Filesystem permissions

Filesystem access is disabled by default. Pass `--allow-fs` when a script needs sandboxed file access:

```bash
python -m polite path/to/program.polite --allow-fs
```

## Development checks

```bash
python -m unittest discover -s tests -v
python -m compileall -q .
```

Optional benchmarks:

```bash
python benchmarks/bench_frontend.py
python benchmarks/bench_interpreter.py
```

The AST interpreter is the target runtime. The legacy runner remains available as an explicit compatibility fallback with `--legacy`.

**Current version:** `0.1.0-dev` · **License:** MIT
