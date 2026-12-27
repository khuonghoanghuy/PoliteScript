"""Tree-walking interpreter for the PoliteLang AST.

The interpreter deliberately executes parsed nodes directly: expressions are
not reparsed from strings and statement dispatch uses node types.
"""
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from api import load_all_apis
from api.politeErrors import BreakSignal, ContinueSignal, ReturnSignal
from . import ast_nodes as ast
from .parser import parse


@dataclass
class Permissions:
    allow_fs: bool = False
    sandbox_root: Path = field(default_factory=Path.cwd)


@dataclass
class RuntimeContext:
    out: List[str] = field(default_factory=list)
    quiet: bool = False
    permissions: Permissions = field(default_factory=Permissions)
    scopes: List[Dict[str, Any]] = field(default_factory=lambda: [{}])
    builtins: Dict[str, Callable[..., Any]] = field(default_factory=dict)

    def __post_init__(self) -> None:
        load_all_apis(self)

    def get(self, name: str) -> Any:
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        raise NameError("Undefined variable: " + name)

    def define(self, name: str, value: Any) -> None:
        self.scopes[-1][name] = value

    def assign(self, name: str, value: Any) -> None:
        for scope in reversed(self.scopes):
            if name in scope:
                scope[name] = value
                return
        raise NameError("Cannot PleaseSet undefined variable: " + name)


class Interpreter:
    """Execute a Program AST with bounded loop execution."""

    def __init__(self, context: Optional[RuntimeContext] = None,
                 max_loop_iterations: int = 100_000,
                 max_call_depth: int = 256):
        self.context = context or RuntimeContext()
        self.max_loop_iterations = max_loop_iterations
        self.max_call_depth = max_call_depth
        self._call_depth = 0

    def run(self, program: ast.Program) -> List[str]:
        self._execute_block(program.statements)
        return self.context.out

    def _execute_block(self, statements) -> None:
        for statement in statements:
            self._execute(statement)

    def _execute(self, node) -> None:
        ctx = self.context
        if isinstance(node, ast.Let):
            ctx.define(node.name, self._evaluate(node.value))
        elif isinstance(node, ast.SetVar):
            ctx.assign(node.name, self._evaluate(node.value))
        elif isinstance(node, ast.Print):
            ctx.out.append(str(self._evaluate(node.value)))
        elif isinstance(node, ast.Return):
            raise ReturnSignal(self._evaluate(node.value) if node.value is not None else None)
        elif isinstance(node, ast.Break):
            raise BreakSignal()
        elif isinstance(node, ast.Continue):
            raise ContinueSignal()
        elif isinstance(node, ast.If):
            branch = node.body if self._truthy(self._evaluate(node.condition)) else node.otherwise
            self._execute_block(branch)
        elif isinstance(node, ast.While):
            iterations = 0
            while self._truthy(self._evaluate(node.condition)):
                iterations += 1
                if iterations > self.max_loop_iterations:
                    raise RuntimeError("PoliteLang loop iteration limit exceeded")
                try:
                    self._execute_block(node.body)
                except ContinueSignal:
                    continue
                except BreakSignal:
                    break
        else:
            raise TypeError("Unsupported AST statement: " + type(node).__name__)

    def _evaluate(self, node) -> Any:
        if isinstance(node, ast.Literal):
            return node.value
        if isinstance(node, ast.Name):
            return self.context.get(node.identifier)
        if isinstance(node, ast.Unary):
            value = self._evaluate(node.operand)
            if isinstance(value, bool):
                raise TypeError("Unary arithmetic does not accept Yes/No")
            return -value if node.operator == "-" else +value
        if isinstance(node, ast.Binary):
            left = self._evaluate(node.left)
            # Boolean operators can be added without changing eager arithmetic.
            right = self._evaluate(node.right)
            op = node.operator
            if op == "+":
                return str(left) + str(right) if isinstance(left, str) or isinstance(right, str) else left + right
            if op == "-":
                if isinstance(left, str):
                    return left.replace(str(right), "", 1)
                return left - right
            if op == "*":
                return left * right
            if op == "/":
                if right == 0:
                    raise ZeroDivisionError("PoliteLang: division by zero")
                return left / right
            if op == "%":
                return left % right
            if op == "==": return left == right
            if op == "!=": return left != right
            if op == ">": return left > right
            if op == "<": return left < right
            if op == ">=": return left >= right
            if op == "<=": return left <= right
            raise ValueError("Unknown operator: " + op)
        if isinstance(node, ast.Call):
            if not isinstance(node.callee, ast.Name):
                raise TypeError("Only named functions can be called")
            name = node.callee.identifier
            function = self.context.builtins.get(name)
            if function is None:
                raise NameError("Unknown function: " + name)
            args = [self._evaluate(arg) for arg in node.arguments]
            return function(*args)
        raise TypeError("Unsupported AST expression: " + type(node).__name__)

    @staticmethod
    def _truthy(value: Any) -> bool:
        return bool(value)


def run_ast(source: str, context: Optional[RuntimeContext] = None,
            max_loop_iterations: int = 100_000) -> List[str]:
    """Parse and execute source using the AST interpreter."""
    return Interpreter(context, max_loop_iterations=max_loop_iterations).run(parse(source))
