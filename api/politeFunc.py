from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Tuple

from .politeErrors import PolitenessTypeError, ReturnSignal
from .politeTypes import TypeSpec

GUARD_MAP = {
    "ShouldInt": "Int",
    "ShouldString": "String",
    "ShouldFloat": "Float",
    "ShouldDynamic": "Dynamic",
    "ShoulDDynamic": "Dynamic",  # alias phòng hờ typo
}


@dataclass
class TypedFunctionDef:
    name: str
    params: List[Tuple[str, TypeSpec]]
    body: List[str]
    is_private: bool = False


def parse_typed_params(raw_params: str) -> List[Tuple[str, TypeSpec]]:
    specs: List[Tuple[str, TypeSpec]] = []
    for token in [p.strip() for p in raw_params.split(",") if p.strip()]:
        if "(" in token and token.endswith(")"):
            guard, name = token[:-1].split("(", 1)
            guard, name = guard.strip(), name.strip()
            if guard not in GUARD_MAP:
                raise PolitenessTypeError(f"Unknown guard '{guard}' on param '{name}'")
            specs.append((name, TypeSpec(GUARD_MAP[guard])))
        else:
            specs.append((token, TypeSpec("Dynamic")))
    return specs


def call_typed_function(
    fn: TypedFunctionDef,
    args: List[Any],
    base_scope: Dict[str, Any],
    exec_body_fn: Callable[[List[str], Dict[str, Any]], None],
) -> Any:
    if len(args) != len(fn.params):
        raise PolitenessTypeError(f"Function '{fn.name}' expects {len(fn.params)} args, got {len(args)}")
    scope = dict(base_scope)
    for (param_name, guard), val in zip(fn.params, args):
        scope[param_name] = guard.check(val, param_name)
    try:
        exec_body_fn(fn.body, scope)
    except ReturnSignal as ret:
        return ret.value
    return None
