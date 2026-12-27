from dataclasses import dataclass
import math
from typing import Any, Callable, Optional, Tuple

from .politeErrors import PolitenessExecError, PolitenessTypeError


@dataclass(frozen=True)
class TypeSpec:
    kind: str  # "Int" | "String" | "Float" | "Dynamic"

    def check(self, value: Any, param_name: str) -> Any:
        if self.kind == "Dynamic":
            return value
        if self.kind == "Int":
            if isinstance(value, bool) or not isinstance(value, int):
                raise PolitenessTypeError(f"{param_name} expects ShouldInt, got {type(value).__name__}")
            return value
        if self.kind == "Float":
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise PolitenessTypeError(f"{param_name} expects ShouldFloat, got {type(value).__name__}")
            return float(value)
        if self.kind == "String":
            if not isinstance(value, str):
                raise PolitenessTypeError(f"{param_name} expects ShouldString, got {type(value).__name__}")
            return value
        raise PolitenessTypeError(f"Unknown type guard: {self.kind}")


@dataclass(frozen=True)
class SafeValue:
    ok: bool
    kind: str
    value: Any = None
    error: Optional[str] = None

    def unwrap_or(self, fallback: Any) -> Any:
        return self.value if self.ok else fallback


@dataclass
class BoundRule:
    min_val: Optional[float] = None
    max_val: Optional[float] = None
    target_scope: Optional[str] = None
    strict: bool = False

    def apply(self, value: Any, name: str) -> Any:
        if self.min_val is not None or self.max_val is not None:
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise PolitenessTypeError(f"boundTo range on '{name}' expects number, got {type(value).__name__}")
            if self.min_val is not None and value < self.min_val:
                if self.strict:
                    raise PolitenessTypeError(f"'{name}' below lower bound {self.min_val}")
                value = self.min_val
            if self.max_val is not None and value > self.max_val:
                if self.strict:
                    raise PolitenessTypeError(f"'{name}' above upper bound {self.max_val}")
                value = self.max_val
        return value


def parse_bound_clause(raw: str) -> Tuple[str, Optional[BoundRule]]:
    if " boundTo " not in raw:
        return raw.strip(), None
    left, right = raw.split(" boundTo ", 1)
    right = right.strip()
    if right.startswith("[") and right.endswith("]"):
        parts = [p.strip() for p in right[1:-1].split(",")]
        if len(parts) != 2:
            raise PolitenessTypeError(f"Invalid boundTo range: {right}")
        lo = None if parts[0].lower() in ("", "none", "-inf") else float(parts[0])
        hi = None if parts[1].lower() in ("", "none", "inf") else float(parts[1])
        return left.strip(), BoundRule(min_val=lo, max_val=hi)
    return left.strip(), BoundRule(target_scope=right)


def to_safe_int(raw: Any) -> SafeValue:
    if isinstance(raw, bool):
        return SafeValue(False, "Int", error="Boolean Yes/No is not a SafeInt")
    if isinstance(raw, int):
        return SafeValue(True, "Int", value=raw)
    if isinstance(raw, str):
        s = raw.strip()
        if s.lstrip("-").isdigit():
            return SafeValue(True, "Int", value=int(s))
    return SafeValue(False, "Int", error=f"Cannot coerce to Int: {raw!r}")


def to_safe_float(raw: Any) -> SafeValue:
    if isinstance(raw, bool):
        return SafeValue(False, "Float", error="Boolean Yes/No is not a SafeFloat")
    try:
        val = float(raw)
    except (TypeError, ValueError):
        return SafeValue(False, "Float", error=f"Cannot coerce to Float: {raw!r}")
    if not math.isfinite(val):
        return SafeValue(False, "Float", error="Non-finite float (NaN/Inf)")
    return SafeValue(True, "Float", value=val)


def to_safe_string(raw: Any) -> SafeValue:
    if raw is None:
        return SafeValue(False, "String", error="Value is None")
    return SafeValue(True, "String", value=str(raw))


def execute_typed(expr: str, expected: str, eval_fn: Callable[[str], Any], strict: bool = False) -> Any:
    val = eval_fn(expr)
    if expected == "Dynamic":
        return val
    if expected == "Int":
        if isinstance(val, bool):
            raise PolitenessExecError("PleaseExecuteInt does not accept Yes/No")
        if isinstance(val, int):
            return val
        if not strict and isinstance(val, str) and val.strip().lstrip("-").isdigit():
            return int(val.strip())
        raise PolitenessExecError(f"Expected Int from '{expr}', got {type(val).__name__}")
    if expected == "Float":
        if isinstance(val, bool):
            raise PolitenessExecError("PleaseExecuteFloat does not accept Yes/No")
        if isinstance(val, (int, float)):
            return float(val)
        if not strict:
            try:
                res = float(val)
                if math.isfinite(res):
                    return res
            except (TypeError, ValueError):
                pass
        raise PolitenessExecError(f"Expected Float from '{expr}', got {type(val).__name__}")
    if expected == "String":
        if isinstance(val, str):
            return val
        if not strict and val is not None:
            return str(val)
        raise PolitenessExecError(f"Expected String from '{expr}', got {type(val).__name__}")
    raise PolitenessExecError(f"Unknown execute type: {expected}")


def safe_execute(kind: str, expr: str, eval_fn: Callable[[str], Any]) -> SafeValue:
    try:
        raw = eval_fn(expr)
    except Exception as exc:
        return SafeValue(False, kind, error=str(exc))
    if kind == "Dynamic":
        return SafeValue(False, "Dynamic", error="Result is None") if raw is None else SafeValue(True, "Dynamic", value=raw)
    if kind == "Int":
        return to_safe_int(raw)
    if kind == "Float":
        return to_safe_float(raw)
    if kind == "String":
        return to_safe_string(raw)
    return SafeValue(False, kind, error=f"Unknown Safe kind: {kind}")


def register(api) -> None:
    api.builtins.update({
        "IsSafe": lambda v: isinstance(v, SafeValue) and v.ok,
        "UnwrapSafe": lambda v, fb=None: v.unwrap_or(fb) if isinstance(v, SafeValue) else v,
        "SafeError": lambda v: (v.error or "") if isinstance(v, SafeValue) else "",
        "ToSafeInt": lambda v, fb=0: to_safe_int(v).unwrap_or(fb),
        "ToSafeFloat": lambda v, fb=0.0: to_safe_float(v).unwrap_or(fb),
        "ToSafeString": lambda v, fb="": to_safe_string(v).unwrap_or(fb),
    })
