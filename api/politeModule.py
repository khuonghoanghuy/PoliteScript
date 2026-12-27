from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Set

from .politeErrors import PolitenessAccessError
from .politeFunc import TypedFunctionDef, call_typed_function


@dataclass
class PoliteModule:
    name: str
    path: Path
    globals_scope: Dict[str, Any] = field(default_factory=dict)
    private_vars: Set[str] = field(default_factory=set)
    functions: Dict[str, TypedFunctionDef] = field(default_factory=dict)


@dataclass
class ModuleRegistry:
    cache: Dict[Path, PoliteModule] = field(default_factory=dict)
    loading: Set[Path] = field(default_factory=set)

    def load_module(self, raw_path: str, base_dir: Path, loader_fn: Callable[[Path, str], PoliteModule]) -> PoliteModule:
        resolved = (base_dir.resolve() / raw_path).resolve()
        if resolved in self.loading:
            raise ImportError(f"Circular module import detected: {resolved}")
        if resolved in self.cache:
            return self.cache[resolved]
        if not resolved.exists():
            raise FileNotFoundError(f"Module not found: {resolved}")

        self.loading.add(resolved)
        try:
            mod = loader_fn(resolved, resolved.stem)
            self.cache[resolved] = mod
            return mod
        finally:
            self.loading.remove(resolved)


def run_module_function(
    mod: PoliteModule,
    fn_name: str,
    args: List[Any],
    exec_body_fn: Callable[[List[str], Dict[str, Any]], None],
) -> Any:
    if fn_name not in mod.functions:
        raise NameError(f"Function '{fn_name}' not found in module '{mod.name}'")
    fn = mod.functions[fn_name]
    if fn.is_private:
        raise PolitenessAccessError(f"Cannot call private function '{fn_name}' of module '{mod.name}'")
    return call_typed_function(fn, args, mod.globals_scope, exec_body_fn)
