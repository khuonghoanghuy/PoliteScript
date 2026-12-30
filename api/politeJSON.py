"""JSON parsing and serialization helpers for the AST runtime."""
from .registration import register_builtins

import json
from typing import Any

from .politeErrors import PolitenessJSONError


def _reject_nonstandard_constant(value: str) -> None:
    raise ValueError(f"non-standard numeric constant {value!r} is not valid JSON")


def parse_json(text: str) -> Any:
    """Parse JSON text and include source-position details on failure."""

    if not isinstance(text, str):
        raise PolitenessJSONError(
            f"PleaseJSONParse expects a string, got {type(text).__name__}"
        )

    try:
        return json.loads(text, parse_constant=_reject_nonstandard_constant)
    except json.JSONDecodeError as exc:
        raise PolitenessJSONError(
            f"PleaseJSONParse: invalid JSON at line {exc.lineno}, "
            f"column {exc.colno}: {exc.msg}"
        ) from exc
    except (TypeError, ValueError, RecursionError) as exc:
        raise PolitenessJSONError(f"PleaseJSONParse: {exc}") from exc


def stringify_json(value: Any) -> str:
    """Serialize JSON-compatible values without emitting NaN or Infinity."""
    try:
        return json.dumps(
            value,
            ensure_ascii=False,
            allow_nan=False,
            separators=(",", ":"),
        )
    except (TypeError, ValueError, OverflowError, RecursionError) as exc:
        detail = str(exc)
        if "Circular reference" in detail:
            detail = "circular references are not supported"
        elif "Out of range float" in detail or "not JSON compliant" in detail:
            detail = "non-finite numbers (NaN and Infinity) are not valid JSON"
        elif isinstance(exc, TypeError):
            detail = (
                f"value of type {type(value).__name__} is not JSON-serializable: "
                f"{detail}"
            )
        raise PolitenessJSONError(f"PleaseJSONStringify: {detail}") from exc


def register(api) -> None:
    """Register JSON helpers on an API-compatible runtime context."""
    register_builtins(api, {
        "PleaseJSONParse": parse_json,
        "PleaseJSONStringify": stringify_json,
    }, __name__)
