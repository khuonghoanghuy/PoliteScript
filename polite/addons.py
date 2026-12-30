"""Load trusted Python addons into a PoliteScript runtime context.

Addon modules must declare:
    ADDON_NAME: str
    ADDON_VERSION: str
    POLITESCRIPT_ADDON_API_VERSION: int
and expose register(api), where api is a RuntimeContext-compatible object.

Loading Python addons executes Python code with the host process permissions.
Only load addons from trusted sources.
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
    """Load and register explicitly selected Python addons."""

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
        """Load one addon file and atomically register its built-ins."""
        target = Path(path).expanduser().resolve()
        if target in self._loaded_by_path:
            return self._loaded_by_path[target]
        if not target.is_file():
            raise AddonLoadError(f"Addon file does not exist: {target}")
        if target.suffix.lower() != ".py":
            raise AddonLoadError(f"Addon must be a Python .py file: {target}")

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
            if metadata.name in self._loaded_by_name:
                previous = self._loaded_by_name[metadata.name]
                raise AddonLoadError(
                    f"Addon name '{metadata.name}' is already loaded from {previous.path}"
                )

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

            loaded = LoadedAddon(metadata.name, metadata.version, target)
            self._loaded_by_path[target] = loaded
            self._loaded_by_name[metadata.name] = loaded
            return loaded
        except Exception:
            sys.modules.pop(module_key, None)
            raise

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
