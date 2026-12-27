"""Small, immutable-by-convention AST node definitions for PoliteLang."""
from dataclasses import dataclass
from typing import Any, Tuple


@dataclass
class Program:
    statements: Tuple[Any, ...]


@dataclass
class Literal:
    value: Any


@dataclass
class Name:
    identifier: str


@dataclass
class Unary:
    operator: str
    operand: Any


@dataclass
class Binary:
    left: Any
    operator: str
    right: Any


@dataclass
class Call:
    callee: Any
    arguments: Tuple[Any, ...]


@dataclass
class Let:
    name: str
    value: Any


@dataclass
class SetVar:
    name: str
    value: Any


@dataclass
class Print:
    value: Any


@dataclass
class Return:
    value: Any = None


@dataclass
class Break:
    pass


@dataclass
class Continue:
    pass


@dataclass
class If:
    condition: Any
    body: Tuple[Any, ...]
    otherwise: Tuple[Any, ...] = ()


@dataclass
class While:
    condition: Any
    body: Tuple[Any, ...]
