"""File and environment helpers exposed by the runtime."""
import os
from pathlib import Path


_FILE_IO_DISABLED = "File I/O disabled (use --allow-fs)"


def _resolve_sandbox(api, relative_path: str) -> Path:
    root = api.permissions.sandbox_root.resolve()
    target = (root / relative_path).resolve()
    if target != root and root not in target.parents:
        raise PermissionError(f"Path escapes sandbox: {relative_path}")
    return target


def _require_file_access(api) -> None:
    if not api.permissions.allow_fs:
        raise PermissionError(_FILE_IO_DISABLED)


def _file_exists(api, relative_path: str) -> bool:
    if not api.permissions.allow_fs:
        return False
    return _resolve_sandbox(api, str(relative_path)).exists()


def _read_file(api, relative_path: str) -> str:
    _require_file_access(api)
    path = _resolve_sandbox(api, str(relative_path))
    return path.read_text(encoding="utf-8")


def _write_file(api, relative_path: str, content: object) -> bool:
    _require_file_access(api)
    path = _resolve_sandbox(api, str(relative_path))
    path.write_text(str(content), encoding="utf-8")
    return True


def _hello_world(api, mode="print") -> bool:
    if str(mode).lower() != "print":
        return False
    api.out.append("Hello, World!")
    return True


def register(api) -> None:
    register_builtins(api, {
        "HelloWorld": lambda mode="print": _hello_world(api, mode),
        "Len": len,
        "Upper": lambda value: str(value).upper(),
        "Lower": lambda value: str(value).lower(),
        "Env": lambda key, default="": os.environ.get(str(key), default),
        "FileExists": lambda relative_path: _file_exists(api, relative_path),
        "ReadFile": lambda relative_path: _read_file(api, relative_path),
        "WriteFile": lambda relative_path, content: _write_file(api, relative_path, content),
    }, __name__)


from .registration import register_builtins