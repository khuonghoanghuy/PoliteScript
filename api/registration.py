"""Shared validation and registration contract for built-in APIs."""

from collections.abc import Mapping
import re


_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def register_builtins(api, builtins: Mapping, module_name: str) -> None:
    """Validate and atomically register a module's callable built-ins.

    Contexts must expose a mutable dict named builtins. Names must be
    identifier-like, values must be callable, and duplicate names are errors.
    No registry mutation occurs unless every validation succeeds.
    """
    registry = getattr(api, "builtins", None)
    if not isinstance(registry, dict):
        raise TypeError(f"{module_name}.register expects api.builtins to be a dict")
    if not isinstance(builtins, Mapping):
        raise TypeError(f"{module_name}.register expects a mapping of built-ins")
    invalid = [name for name in builtins if not isinstance(name, str) or not _NAME.fullmatch(name)]
    if invalid:
        raise ValueError(f"{module_name} contains invalid built-in name(s): {invalid!r}")
    non_callable = [name for name, value in builtins.items() if not callable(value)]
    if non_callable:
        raise TypeError(f"{module_name} contains non-callable built-in(s): {', '.join(non_callable)}")
    collisions = sorted(set(registry).intersection(builtins))
    if collisions:
        raise ValueError(f"{module_name} cannot register duplicate built-in name(s): {', '.join(collisions)}")
    registry.update(builtins)
