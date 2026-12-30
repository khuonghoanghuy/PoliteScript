"""Tree-walking interpreter for the PoliteLang AST."""
from dataclasses import dataclass, field, replace
from pathlib import Path
import time
from typing import Any, Callable, Dict, List, Optional

from api import load_all_apis
from api.politeErrors import (
    BreakSignal, ContinueSignal, PolitenessAccessError, PolitenessThrowError, ReturnSignal, ThrowSignal,
)
from api.politeTypes import BoundRule, TypeSpec, execute_typed, safe_execute
from . import ast_nodes as ast
from .parser import parse


@dataclass
class Permissions:
    allow_fs: bool = False
    sandbox_root: Path = field(default_factory=Path.cwd)


@dataclass
class ASTModule:
    path: Path
    context: Any


@dataclass
class RuntimeContext:
    out: List[str] = field(default_factory=list)
    quiet: bool = False
    permissions: Permissions = field(default_factory=Permissions)
    scopes: List[Dict[str, Any]] = field(default_factory=lambda: [{}])
    builtins: Dict[str, Callable[..., Any]] = field(default_factory=dict)
    functions: Dict[str, ast.FunctionDef] = field(default_factory=dict)
    private_variables: set = field(default_factory=set)
    scope_bounds: List[Dict[str, BoundRule]] = field(default_factory=lambda: [{}])
    modules: Dict[str, Any] = field(default_factory=dict)
    module_cache: Dict[Path, Any] = field(default_factory=dict)
    loading_modules: set = field(default_factory=set)

    def __post_init__(self) -> None:
        load_all_apis(self)

    def get(self, name: str) -> Any:
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        raise NameError("Undefined variable: " + name)

    def define(self, name: str, value: Any, is_private: bool = False, bound=None) -> None:
        if bound is not None:
            self.scope_bounds[-1][name] = BoundRule(min_val=bound.minimum, max_val=bound.maximum)
        rule = self.scope_bounds[-1].get(name)
        if rule is not None:
            value = rule.apply(value, name)
        self.scopes[-1][name] = value
        if len(self.scopes) == 1:
            if is_private:
                self.private_variables.add(name)
            else:
                self.private_variables.discard(name)

    def assign(self, name: str, value: Any, bound=None) -> None:
        for index in range(len(self.scopes) - 1, -1, -1):
            scope = self.scopes[index]
            if name in scope:
                if bound is not None:
                    self.scope_bounds[index][name] = BoundRule(
                        min_val=bound.minimum, max_val=bound.maximum
                    )
                rule = self.scope_bounds[index].get(name)
                if rule is not None:
                    value = rule.apply(value, name)
                scope[name] = value
                return
        raise NameError("Cannot PleaseSet undefined variable: " + name)

    def get_public(self, name: str) -> Any:
        """Read a top-level value as an external module consumer would."""
        if name in self.private_variables:
            raise PolitenessAccessError(f"Cannot access private variable '{name}'")
        if name not in self.scopes[0]:
            raise NameError("Undefined public variable: " + name)
        return self.scopes[0][name]

    def get_public_function(self, name: str) -> ast.FunctionDef:
        """Resolve a function through the public/export boundary."""
        function = self.functions.get(name)
        if function is None:
            raise NameError("Unknown function: " + name)
        if function.is_private:
            raise PolitenessAccessError(f"Cannot call private function '{name}'")
        return function


class Interpreter:
    """Execute a Program AST with bounded loops and function-call depth."""

    def __init__(self, context: Optional[RuntimeContext] = None,
                 max_loop_iterations: int = 100_000,
                 max_call_depth: int = 256):
        self.context = context or RuntimeContext()
        self.max_loop_iterations = max_loop_iterations
        self.max_call_depth = max_call_depth
        self._call_depth = 0

    def run(self, program: ast.Program) -> List[str]:
        try:
            self._execute_block(program.statements)
        except ReturnSignal:
            raise RuntimeError("PleaseReturn can only be used inside a function") from None
        except ThrowSignal as signal:
            raise signal.error from None
        except (BreakSignal, ContinueSignal) as signal:
            raise RuntimeError(f"{type(signal).__name__} can only be used inside a loop") from None
        return self.context.out

    def _attach_source_location(self, error: Exception, statement) -> None:
        span = getattr(statement, "span", None)
        if span is None or span.filename is None or getattr(error, "source_location", None):
            return
        location = f"{span.filename}:{span.start_line}:{span.start_column}"
        error.filename = span.filename
        error.line = span.start_line
        error.column = span.start_column
        error.source_location = location
        error.args = (f"{location}: {error}",)

    def _execute_block(self, statements) -> None:
        for statement in statements:
            try:
                self._execute(statement)
            except (ReturnSignal, BreakSignal, ContinueSignal):
                raise
            except ThrowSignal as signal:
                self._attach_source_location(signal.error, statement)
                raise
            except Exception as error:
                self._attach_source_location(error, statement)
                raise

    def _execute(self, node) -> None:
        ctx = self.context
        if isinstance(node, ast.ModuleImport):
            self._load_module(node)
        elif isinstance(node, ast.FunctionDef):
            parameters = tuple(
                replace(parameter, default_value=self._evaluate(parameter.default_value))
                if parameter.has_default else parameter
                for parameter in node.parameters
            )
            ctx.functions[node.name] = replace(node, parameters=parameters)
        elif isinstance(node, ast.Let):
            ctx.define(node.name, self._evaluate(node.value), node.is_private, node.bound)
        elif isinstance(node, ast.SetVar):
            ctx.assign(node.name, self._evaluate(node.value), node.bound)
        elif isinstance(node, ast.SetIndex):
            collection = self._evaluate(node.collection)
            key = self._evaluate(node.key)
            value = self._evaluate(node.value)
            if not isinstance(collection, (list, dict)):
                raise TypeError("Indexed assignment requires a list or object")
            collection[key] = value
        elif isinstance(node, ast.Print):
            ctx.out.append(str(self._evaluate(node.value)))
        elif isinstance(node, ast.TypedExecute):
            raw = self._evaluate(node.value)
            value = execute_typed("", node.kind, lambda _expr: raw)
            try:
                ctx.assign(node.target, value)
            except NameError:
                ctx.define(node.target, value)
        elif isinstance(node, ast.SafeExecute):
            raw = self._evaluate(node.value)
            value = safe_execute(node.kind, "", lambda _expr: raw)
            try:
                ctx.assign(node.target, value)
            except NameError:
                ctx.define(node.target, value)
        elif isinstance(node, ast.Comment):
            if not ctx.quiet:
                ctx.out.append(f"[INFO] {node.message}")
        elif isinstance(node, ast.Trace):
            ctx.out.append(f"[TRACE] {node.message}")
        elif isinstance(node, ast.Throw):
            raise ThrowSignal(PolitenessThrowError(str(self._evaluate(node.value))))
        elif isinstance(node, ast.Sleep):
            milliseconds = self._evaluate(node.milliseconds)
            time.sleep(max(0, int(milliseconds)) / 1000.0)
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
                    raise RuntimeError("PoliteScript loop iteration limit exceeded")
                try:
                    self._execute_block(node.body)
                except ContinueSignal:
                    continue
                except BreakSignal:
                    break
        elif isinstance(node, ast.For):
            start = self._evaluate(node.start)
            stop = self._evaluate(node.stop)
            if isinstance(start, bool) or isinstance(stop, bool) or not isinstance(start, int) or not isinstance(stop, int):
                raise TypeError("PleaseFor bounds must be integers")
            step = 1 if start <= stop else -1
            iterations = 0
            for value in range(start, stop + step, step):
                iterations += 1
                if iterations > self.max_loop_iterations:
                    raise RuntimeError("PoliteScript loop iteration limit exceeded")
                preserve_private = (len(self.context.scopes) == 1 and node.variable in self.context.private_variables)
                self.context.define(node.variable, value, is_private=preserve_private)
                try:
                    self._execute_block(node.body)
                except ContinueSignal:
                    continue
                except BreakSignal:
                    break
        elif isinstance(node, ast.Switch):
            target = self._evaluate(node.value)
            selected = node.otherwise
            for case in node.cases:
                if target == self._evaluate(case.value):
                    selected = case.body
                    break
            self._execute_block(selected)
        else:
            raise TypeError("Unsupported AST statement: " + type(node).__name__)

    def _load_module(self, node: ast.ModuleImport) -> None:
        ctx = self.context
        root = ctx.permissions.sandbox_root.resolve()
        target = (root / node.path).resolve()
        if target != root and root not in target.parents:
            raise PermissionError(f"Module path escapes sandbox: {node.path}")
        if target in ctx.loading_modules:
            raise ImportError(f"Circular module import detected: {target}")
        module = ctx.module_cache.get(target)
        if module is None:
            if not target.is_file():
                raise FileNotFoundError(f"Module not found: {target}")
            ctx.loading_modules.add(target)
            try:
                module_context = RuntimeContext(
                    out=ctx.out,
                    quiet=ctx.quiet,
                    permissions=Permissions(
                        allow_fs=ctx.permissions.allow_fs,
                        sandbox_root=target.parent,
                    ),
                    module_cache=ctx.module_cache,
                    loading_modules=ctx.loading_modules,
                )
                source = target.read_text(encoding="utf-8")
                Interpreter(
                    module_context,
                    max_loop_iterations=self.max_loop_iterations,
                    max_call_depth=self.max_call_depth,
                ).run(parse(source, filename=str(target)))
                module = ASTModule(target, module_context)
                ctx.module_cache[target] = module
            finally:
                ctx.loading_modules.remove(target)
        ctx.modules[node.alias] = module

    def _call_user_function(self, function: ast.FunctionDef, args: List[Any]) -> Any:
        required = sum(1 for parameter in function.parameters if not parameter.has_default)
        if len(args) < required or len(args) > len(function.parameters):
            raise TypeError(
                f"Function '{function.name}' expects {required} to {len(function.parameters)} args, got {len(args)}"
            )
        if self._call_depth >= self.max_call_depth:
            raise RuntimeError("PoliteLang maximum function call depth exceeded")

        local_scope: Dict[str, Any] = {}
        for index, parameter in enumerate(function.parameters):
            value = args[index] if index < len(args) else parameter.default_value
            local_scope[parameter.name] = TypeSpec(parameter.type_name).check(value, parameter.name)

        self._call_depth += 1
        self.context.scopes.append(local_scope)
        self.context.scope_bounds.append({})
        try:
            try:
                self._execute_block(function.body)
            except ReturnSignal as result:
                return result.value
            except (BreakSignal, ContinueSignal) as signal:
                raise RuntimeError(
                    f"{type(signal).__name__} cannot cross a function boundary"
                ) from None
            return None
        finally:
            self.context.scopes.pop()
            self.context.scope_bounds.pop()
            self._call_depth -= 1

    def _evaluate(self, node) -> Any:
        if isinstance(node, ast.Literal):
            return node.value
        if isinstance(node, ast.ListLiteral):
            return [self._evaluate(item) for item in node.elements]
        if isinstance(node, ast.ObjectLiteral):
            return {key: self._evaluate(value) for key, value in node.entries}
        if isinstance(node, ast.Index):
            collection = self._evaluate(node.collection)
            key = self._evaluate(node.key)
            if not isinstance(collection, (list, dict, str)):
                raise TypeError("Indexing requires a list, object, or string")
            return collection[key]
        if isinstance(node, ast.Name):
            return self.context.get(node.identifier)
        if isinstance(node, ast.Unary):
            value = self._evaluate(node.operand)
            if node.operator == "Not":
                if not isinstance(value, bool):
                    raise TypeError("Operator Not requires a Yes/No value")
                return not value
            if isinstance(value, bool):
                raise TypeError("Unary arithmetic does not accept Yes/No")
            return -value if node.operator == "-" else +value
        if isinstance(node, ast.Binary):
            left = self._evaluate(node.left)
            op = node.operator
            if op in ("And", "Or"):
                if not isinstance(left, bool):
                    raise TypeError(f"Operator {op} requires Yes/No values")
                # Preserve short-circuit behavior: the right side is evaluated
                # only when its value can affect the logical result.
                if op == "And" and not left:
                    return False
                if op == "Or" and left:
                    return True
                right = self._evaluate(node.right)
                if not isinstance(right, bool):
                    raise TypeError(f"Operator {op} requires Yes/No values")
                return right
            right = self._evaluate(node.right)
            if op == "+":
                return str(left) + str(right) if isinstance(left, str) or isinstance(right, str) else left + right
            if op == "-":
                if isinstance(left, str):
                    return left.replace(str(right), "", 1)
                return left - right
            if op == "*":
                if isinstance(left, bool) or isinstance(right, bool):
                    raise TypeError("Operator '*' does not accept Yes/No")
                return left * right
            if op == "/":
                if isinstance(left, bool) or isinstance(right, bool):
                    raise TypeError("Operator '/' does not accept Yes/No")
                if right == 0:
                    raise ZeroDivisionError("PoliteLang: division by zero")
                return left / right
            if op == "%":
                if isinstance(left, bool) or isinstance(right, bool):
                    raise TypeError("Operator '%' does not accept Yes/No")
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
            if name == "PleaseRunModule":
                if len(node.arguments) < 2 or not isinstance(node.arguments[0], ast.Name):
                    raise TypeError("PleaseRunModule expects a module alias and function name")
                alias = node.arguments[0].identifier
                function_node = node.arguments[1]
                if not isinstance(function_node, ast.Literal) or not isinstance(function_node.value, str):
                    raise TypeError("PleaseRunModule function name must be a string")
                module = self.context.modules.get(alias)
                if module is None:
                    raise NameError(f"Unknown module alias: {alias}")
                function = module.context.functions.get(function_node.value)
                if function is None:
                    raise NameError(f"Function '{function_node.value}' not found in module '{alias}'")
                if function.is_private:
                    raise PolitenessAccessError(f"Cannot call private function '{function_node.value}' of module '{alias}'")
                args = [self._evaluate(arg) for arg in node.arguments[2:]]
                module_interpreter = Interpreter(
                    module.context,
                    max_loop_iterations=self.max_loop_iterations,
                    max_call_depth=self.max_call_depth,
                )
                return module_interpreter._call_user_function(function, args)
            args = [self._evaluate(arg) for arg in node.arguments]
            builtin = self.context.builtins.get(name)
            if builtin is not None:
                return builtin(*args)
            function = self.context.functions.get(name)
            if function is None:
                raise NameError("Unknown function: " + name)
            return self._call_user_function(function, args)
        raise TypeError("Unsupported AST expression: " + type(node).__name__)

    @staticmethod
    def _truthy(value: Any) -> bool:
        return bool(value)


def run_ast(source: str, context: Optional[RuntimeContext] = None,
            max_loop_iterations: int = 100_000,
            max_call_depth: int = 256, filename: Optional[str] = None) -> List[str]:
    """Parse and execute source using the AST interpreter."""
    return Interpreter(
        context,
        max_loop_iterations=max_loop_iterations,
        max_call_depth=max_call_depth,
    ).run(parse(source, filename=filename))
