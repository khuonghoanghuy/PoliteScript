"""Load trusted Python and native PoliteScript addons into a runtime context.

Python addons execute with host-process permissions. Native .polite addons run
inside the supplied PoliteScript runtime context.
"""
from dataclasses import dataclass
import hashlib
import importlib.util
from pathlib import Path
import sys
from types import ModuleType
from typing import Any


ADDON_API_VERSION = 1


class AddonLoadError(RuntimeError):
    """Raised when an addon cannot be validated or loaded."""


@dataclass(frozen=True)
class LoadedAddon:
    name: str
    version: str
    path: Path


class AddonLoader:
    """Load explicitly selected Python (.py) or native (.polite) addons."""

    def __init__(self, api: Any):
        registry = getattr(api, "builtins", None)
        if not isinstance(registry, dict):
            raise TypeError("AddonLoader requires an API context with a builtins dict")
        self.api = api
        self._loaded_by_path: dict[Path, LoadedAddon] = {}
        self._loaded_by_name: dict[str, LoadedAddon] = {}

    @property
    def loaded(self) -> tuple[LoadedAddon, ...]:
        return tuple(self._loaded_by_path.values())

    def load(self, path: str | Path) -> LoadedAddon:
        """Load one .py or .polite addon and make its additions available."""
        target = Path(path).expanduser().resolve()
        if target in self._loaded_by_path:
            return self._loaded_by_path[target]
        if not target.is_file():
            raise AddonLoadError(f"Addon file does not exist: {target}")

        suffix = target.suffix.lower()
        if suffix == ".polite":
            return self._load_native(target)
        if suffix != ".py":
            raise AddonLoadError(
                f"Addon must be a Python .py or native PoliteScript .polite file: {target}"
            )
        return self._load_python(target)

    def _load_native(self, target: Path) -> LoadedAddon:
        """Execute a native addon in the host runtime before the main script."""
        name = target.stem
        if not name.strip():
            raise AddonLoadError(f"Native addon must have a non-empty filename: {target}")
        self._ensure_unique_name(name, target)

        from .interpreter import run_ast

        source = target.read_text(encoding="utf-8")
        snapshot = {
            "scopes": [dict(scope) for scope in self.api.scopes],
            "builtins": dict(self.api.builtins),
            "functions": dict(self.api.functions),
            "private_variables": set(self.api.private_variables),
            "scope_bounds": [dict(bounds) for bounds in self.api.scope_bounds],
            "modules": dict(self.api.modules),
            "module_cache": dict(self.api.module_cache),
            "loading_modules": set(self.api.loading_modules),
            "out_length": len(self.api.out),
        }
        try:
            run_ast(source, self.api, filename=str(target))
        except Exception as exc:
            self.api.scopes[:] = snapshot["scopes"]
            self.api.builtins.clear()
            self.api.builtins.update(snapshot["builtins"])
            self.api.functions.clear()
            self.api.functions.update(snapshot["functions"])
            self.api.private_variables.clear()
            self.api.private_variables.update(snapshot["private_variables"])
            self.api.scope_bounds[:] = snapshot["scope_bounds"]
            self.api.modules.clear()
            self.api.modules.update(snapshot["modules"])
            self.api.module_cache.clear()
            self.api.module_cache.update(snapshot["module_cache"])
            self.api.loading_modules.clear()
            self.api.loading_modules.update(snapshot["loading_modules"])
            del self.api.out[snapshot["out_length"]:]
            raise AddonLoadError(f"Native addon '{name}' failed: {exc}") from exc

        loaded = LoadedAddon(name, "native", target)
        self._loaded_by_path[target] = loaded
        self._loaded_by_name[name] = loaded
        return loaded

    def _load_python(self, target: Path) -> LoadedAddon:
        """Import and register one trusted Python addon."""
        module_key = "_politescript_addon_" + hashlib.sha256(
            str(target).encode("utf-8")
        ).hexdigest()
        spec = importlib.util.spec_from_file_location(module_key, target)
        if spec is None or spec.loader is None:
            raise AddonLoadError(f"Cannot create an import spec for addon: {target}")

        module = importlib.util.module_from_spec(spec)
        sys.modules[module_key] = module
        try:
            spec.loader.exec_module(module)
            metadata = self._validate_metadata(module, target)
            self._ensure_unique_name(metadata.name, target)

            register = getattr(module, "register", None)
            if not callable(register):
                raise AddonLoadError(
                    f"Addon '{metadata.name}' must expose a callable register(api)"
                )

            before = dict(self.api.builtins)
            try:
                register(self.api)
            except Exception as exc:
                self.api.builtins.clear()
                self.api.builtins.update(before)
                raise AddonLoadError(
                    f"Addon '{metadata.name}' registration failed: {exc}"
                ) from exc

            self._loaded_by_path[target] = metadata
            self._loaded_by_name[metadata.name] = metadata
            return metadata
        except Exception:
            sys.modules.pop(module_key, None)
            raise

    def _ensure_unique_name(self, name: str, target: Path) -> None:
        if name in self._loaded_by_name:
            previous = self._loaded_by_name[name]
            raise AddonLoadError(
                f"Addon name '{name}' is already loaded from {previous.path}; "
                f"cannot also load {target}"
            )

    @staticmethod
    def _validate_metadata(module: ModuleType, path: Path) -> LoadedAddon:
        name = getattr(module, "ADDON_NAME", None)
        version = getattr(module, "ADDON_VERSION", None)
        api_version = getattr(module, "POLITESCRIPT_ADDON_API_VERSION", None)
        if not isinstance(name, str) or not name.strip():
            raise AddonLoadError(f"Addon {path} must define a non-empty ADDON_NAME")
        if not isinstance(version, str) or not version.strip():
            raise AddonLoadError(f"Addon '{name}' must define a non-empty ADDON_VERSION")
        if type(api_version) is not int or api_version != ADDON_API_VERSION:
            raise AddonLoadError(
                f"Addon '{name}' requires addon API version {api_version!r}; "
                f"this runtime supports {ADDON_API_VERSION}"
            )
        return LoadedAddon(name.strip(), version.strip(), path)
