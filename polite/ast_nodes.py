"""Small AST node definitions for PoliteScript."""
from dataclasses import dataclass, field
from typing import Any, Optional, Tuple


@dataclass(frozen=True)
class SourceSpan:
    filename: Optional[str]
    start_line: int
    start_column: int
    end_line: int
    end_column: int


@dataclass
class Node:
    span: Optional[SourceSpan] = field(default=None, kw_only=True)


@dataclass
class Program(Node):
    statements: Tuple[Any, ...]


@dataclass
class Literal(Node):
    value: Any


@dataclass
class Name(Node):
    identifier: str


@dataclass
class Unary(Node):
    operator: str
    operand: Any


@dataclass
class Binary(Node):
    left: Any
    operator: str
    right: Any


@dataclass
class Call(Node):
    callee: Any
    arguments: Tuple[Any, ...]


@dataclass
class Parameter(Node):
    name: str
    type_name: str = "Dynamic"
    default_value: Any = None
    has_default: bool = False


@dataclass
class FunctionDef(Node):
    name: str
    parameters: Tuple[Parameter, ...]
    body: Tuple[Any, ...]
    is_private: bool = False


@dataclass
class ListLiteral(Node):
    elements: Tuple[Any, ...]


@dataclass
class ObjectLiteral(Node):
    entries: Tuple[Tuple[str, Any], ...]


@dataclass
class Index(Node):
    collection: Any
    key: Any


@dataclass
class SetIndex(Node):
    collection: Any
    key: Any
    value: Any


@dataclass
class Let(Node):
    name: str
    value: Any
    is_private: bool = False
    bound: Any = None


@dataclass
class SetVar(Node):
    name: str
    value: Any
    bound: Any = None


@dataclass
class Print(Node):
    value: Any


@dataclass
class Return(Node):
    value: Any = None


@dataclass
class Break(Node):
    pass


@dataclass
class Continue(Node):
    pass


@dataclass
class If(Node):
    condition: Any
    body: Tuple[Any, ...]
    otherwise: Tuple[Any, ...] = ()


@dataclass
class While(Node):
    condition: Any
    body: Tuple[Any, ...]


@dataclass
class For(Node):
    variable: str
    start: Any
    stop: Any
    body: Tuple[Any, ...]


@dataclass
class Case(Node):
    value: Any
    body: Tuple[Any, ...]


@dataclass
class Switch(Node):
    value: Any
    cases: Tuple[Case, ...]
    otherwise: Tuple[Any, ...] = ()


@dataclass
class TypedExecute(Node):
    kind: str
    value: Any
    target: str


@dataclass
class SafeExecute(Node):
    kind: str
    value: Any
    target: str


@dataclass
class Comment(Node):
    message: str


@dataclass
class Trace(Node):
    message: str


@dataclass
class Throw(Node):
    value: Any


@dataclass
class ModuleImport(Node):
    path: str
    alias: str


@dataclass
class Sleep(Node):
    milliseconds: Any


@dataclass
class BoundRange(Node):
    minimum: Optional[float]
    maximum: Optional[float]
