# PoliteLang / PoliteScript

A fun, experimental scripting language with its own syntax and semantics. Python powers the implementation; PoliteScript is its own language.

**[Documentation website](https://khuonghoanghuy.github.io/PoliteScript/)** · **[Examples](examples/README.md)** · **[Changelog](CHANGELOG.md)**

## Requirements

- Python **3.10 or newer**.
- No third-party Python packages are required for the core interpreter.
- CI currently tests Python 3.10, 3.11, and 3.12.

## Installation

PoliteScript is currently run directly from its source repository; a PyPI package is not provided yet.

1. Install Python 3.10 or newer.
2. Clone the repository:

   ```bash
   git clone https://github.com/khuonghoanghuy/PoliteScript.git
   cd PoliteScript
   ```

3. Verify your Python version:

   ```bash
   python --version
   ```

No dependency installation step is needed for the core interpreter.

## Run a script

Use the AST interpreter, which is the default runtime:

```bash
python -m polite examples/03_control_flow/control_flow.polite
```

You can also use the CLI entry point:

```bash
python polite_runner.py examples/03_control_flow/control_flow.polite
```

For programs that still require legacy-only behavior, explicitly select the compatibility runtime:

```bash
python polite_runner.py --legacy path/to/program.polite
```

Filesystem access is disabled by default. If a script needs sandboxed file access, pass `--allow-fs`:

```bash
python -m polite path/to/program.polite --allow-fs
```

## Development and checks

Run the test suite:

```bash
python -m unittest discover -s tests -v
```

Check Python source syntax:

```bash
python -m compileall -q .
```

Optional frontend and interpreter benchmarks:

```bash
python benchmarks/bench_frontend.py
python benchmarks/bench_interpreter.py
```

GitHub Actions runs syntax checks and the unit test suite on Python 3.10, 3.11, and 3.12 for pushes and pull requests targeting `main`.

The AST interpreter is the target runtime. The legacy runner remains temporarily available as an explicit compatibility fallback. See [TODO.md](TODO.md) for the migration checklist.

**Current version:** `0.0.6-dev` · **License:** MIT
