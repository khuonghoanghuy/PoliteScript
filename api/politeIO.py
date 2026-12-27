import os
from pathlib import Path


def _resolve_sandbox(api, rel: str) -> Path:
    root = api.permissions.sandbox_root.resolve()
    target = (root / rel).resolve()
    if root not in target.parents and target != root:
        raise PermissionError(f"Path escapes sandbox: {rel}")
    return target


def register(api) -> None:
    api.builtins.update({
        "HelloWorld": lambda mode="print": (api.out.append("Hello, World!") or True) if str(mode).lower() == "print" else False,
        "Len": lambda x: len(x),
        "Upper": lambda s: str(s).upper(),
        "Lower": lambda s: str(s).lower(),
        "Env": lambda k, default="": os.environ.get(str(k), default),
        "FileExists": lambda rel: _resolve_sandbox(api, str(rel)).exists() if api.permissions.allow_fs else False,
        "ReadFile": lambda rel: (_resolve_sandbox(api, str(rel)).read_text(encoding="utf-8") if api.permissions.allow_fs else (_ for _ in ()).throw(PermissionError("File I/O disabled (use --allow-fs)"))),
        "WriteFile": lambda rel, text: (_resolve_sandbox(api, str(rel)).write_text(str(text), encoding="utf-8") or True) if api.permissions.allow_fs else (_ for _ in ()).throw(PermissionError("File I/O disabled (use --allow-fs)")),
    })
