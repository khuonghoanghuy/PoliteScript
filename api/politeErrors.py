from typing import Any


class PolitenessError(SyntaxError):
    """Raised when a statement forgets its manners or violates rules."""


class PolitenessTypeError(TypeError):
    """Raised when a value or argument fails a type guard."""


class PolitenessJSONError(ValueError):
    """Raised when JSON input or output cannot be handled safely."""


class PolitenessAccessError(PermissionError):
    """Raised when accessing a PleasePrivate member across modules."""


class PolitenessExecError(TypeError):
    """Raised when PleaseExecute* gets an invalid return type or unsafe expr."""


class PolitenessThrowError(RuntimeError):
    def __init__(self, message: str, kind: str = "RuntimeError", payload: Any = None) -> None:
        self.kind = kind
        self.payload = payload
        super().__init__(f"[{kind}] {message}")


class BreakSignal(Exception):
    pass


class ContinueSignal(Exception):
    pass


class ReturnSignal(Exception):
    def __init__(self, value: Any) -> None:
        self.value = value


class ThrowSignal(Exception):
    def __init__(self, error: PolitenessThrowError) -> None:
        self.error = error
