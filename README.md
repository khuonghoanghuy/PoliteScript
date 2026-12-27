# PoliteLang / PoliteScript

A beginner-friendly toy scripting language based on Python, designed around readable, polite `Please...` statements.

## Source layout

```text
.
├── polite_runner.py
├── api/
│   ├── __init__.py
│   ├── politeErrors.py
│   ├── politeFunc.py
│   ├── politeIO.py
│   ├── politeMath.py
│   ├── politeModule.py
│   └── politeTypes.py
├── examples/
└── tests/
```

The runtime loads built-in API modules through `api.load_all_apis()`. File access is disabled by default and can be enabled explicitly with `--allow-fs`.

## Run

```bash
python polite_runner.py
python polite_runner.py path/to/program.polite
python polite_runner.py path/to/program.polite --allow-fs
python polite_runner.py path/to/program.polite --quiet
```

**Current version: v0.0.1 Pre-release.** This is an early development build and may contain limitations. See [CHANGELOG.md](CHANGELOG.md) for fixes in this pre-release and [TODO.md](TODO.md) for the roadmap. Planned features are not necessarily implemented yet.
