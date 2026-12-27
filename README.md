# PoliteLang / PoliteScript

A fun, experimental scripting language with its own syntax and semantics. Python powers the implementation; PoliteScript is its own language.

**[Documentation website](https://khuonghoanghuy.github.io/PoliteScript/)** · **[Examples](examples/README.md)** · **[Changelog](CHANGELOG.md)**

## Quick start

Requires Python 3.10+.

```bash
python -m polite examples/03_control_flow/control_flow.polite
```

For programs that still use legacy-only features:

```bash
python polite_runner.py --legacy path/to/program.polite
```

## Development

```bash
python -m unittest discover -s tests -v
python benchmarks/bench_frontend.py
python benchmarks/bench_interpreter.py
```

The AST interpreter is the target runtime. The legacy runner remains temporarily available while compatibility acceptance tests and feature parity are completed. See [TODO.md](TODO.md) for the migration checklist.

**Current version:** `0.0.6-dev` · **License:** MIT
