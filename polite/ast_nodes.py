"""Small AST node definitions for PoliteScript."""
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
class Parameter:
    name: str
    type_name: str = "Dynamic"


@dataclass
class FunctionDef:
    name: str
    parameters: Tuple[Parameter, ...]
    body: Tuple[Any, ...]
    is_private: bool = False


@dataclass
class Let:
    name: str
    value: Any
    is_private: bool = False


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


@dataclass
class For:
    variable: str
    start: Any
    stop: Any
    body: Tuple[Any, ...]


@dataclass
class Case:
    value: Any
    body: Tuple[Any, ...]


@dataclass
class Switch:
    value: Any
    cases: Tuple[Case, ...]
    otherwise: Tuple[Any, ...] = ()
