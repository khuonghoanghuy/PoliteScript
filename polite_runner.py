from dataclasses import dataclass, field
from pathlib import Path
import re
import sys
import time
from typing import Any, Callable, Dict, List, Optional, Tuple

from api import load_all_apis
from api.politeErrors import (
    BreakSignal,
    ContinueSignal,
    PolitenessError,
    PolitenessThrowError,
    ReturnSignal,
    ThrowSignal,
)
from api.politeFunc import TypedFunctionDef, call_typed_function, parse_typed_params
from api.politeModule import ModuleRegistry, PoliteModule, run_module_function
from api.politeTypes import (
    BoundRule,
    execute_typed,
    parse_bound_clause,
    safe_execute,
)


@dataclass
class Permissions:
    allow_fs: bool = False
    allow_shell: bool = False
    sandbox_root: Path = field(default_factory=lambda: Path.cwd())


@dataclass
class RuntimeAPI:
    out: List[str] = field(default_factory=list)
    quiet: bool = False
    permissions: Permissions = field(default_factory=Permissions)
    scopes: List[Dict[str, Any]] = field(default_factory=lambda: [{}])
    bounds: Dict[str, BoundRule] = field(default_factory=dict)
    private_vars: set[str] = field(default_factory=set)
    functions: Dict[str, TypedFunctionDef] = field(default_factory=dict)
    modules: Dict[str, PoliteModule] = field(default_factory=dict)
    current_module: Optional[PoliteModule] = None
    registry: ModuleRegistry = field(default_factory=ModuleRegistry)
    builtins: Dict[str, Callable[..., Any]] = field(default_factory=dict)

    def __post_init__(self) -> None:
        load_all_apis(self)

    def get_var(self, name: str) -> Any:
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        raise NameError(f"Undefined variable: {name}")

    def set_var(self, name: str, value: Any, create_local: bool = False, bound: Optional[BoundRule] = None) -> None:
        if bound is not None:
            self.bounds[name] = bound
        rule = self.bounds.get(name)
        if rule is not None:
            value = rule.apply(value, name)
        if create_local:
            self.scopes[-1][name] = value
            return
        for scope in reversed(self.scopes):
            if name in scope:
                scope[name] = value
                return
        self.scopes[-1][name] = value


def _split_args(raw: str) -> List[str]:
    """Split arguments while respecting nested calls, quotes and escapes."""
    if not raw.strip():
        return []
    args: List[str] = []
    buf: List[str] = []
    quote: Optional[str] = None
    depth = 0
    escaped = False
    for ch in raw:
        if escaped:
            buf.append(ch)
            escaped = False
            continue
        if ch == "\\":
            buf.append(ch)
            if quote is not None:
                escaped = True
            continue
        if quote is not None:
            buf.append(ch)
            if ch == quote:
                quote = None
        elif ch in ('"', "'"):
            quote = ch
            buf.append(ch)
        elif ch == "(":
            depth += 1
            buf.append(ch)
        elif ch == ")":
            depth -= 1
            if depth < 0:
                raise PolitenessError("Unexpected ')' in argument list")
            buf.append(ch)
        elif ch == "," and depth == 0:
            item = "".join(buf).strip()
            if not item:
                raise PolitenessError("Empty function argument")
            args.append(item)
            buf = []
        else:
            buf.append(ch)
    if quote is not None or depth != 0:
        raise PolitenessError("Unclosed quote or parenthesis in argument list")
    tail = "".join(buf).strip()
    if tail:
        args.append(tail)
    elif args:
        raise PolitenessError("Trailing comma in argument list")
    return args


def _eval_value(expr: str, api: RuntimeAPI) -> Any:
    expr = expr.strip()
    while expr.startswith("(") and expr.endswith(")"):
        depth, quote, escaped, wraps_all = 0, None, False, True
        for pos, ch in enumerate(expr):
            if escaped:
                escaped = False
                continue
            if quote is not None:
                if ch == "\\":
                    escaped = True
                elif ch == quote:
                    quote = None
                continue
            if ch in ('"', "'"):
                quote = ch
            elif ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0 and pos != len(expr) - 1:
                    wraps_all = False
                    break
        if not wraps_all or depth != 0:
            break
        expr = expr[1:-1].strip()
    if expr == "Yes":
        return True
    if expr == "No":
        return False
    if (expr.startswith('"') and expr.endswith('"')) or (expr.startswith("'") and expr.endswith("'")):
        return expr[1:-1]
    if re.fullmatch(r"-?\d+", expr):
        return int(expr)
    if re.fullmatch(r"-?\d+\.\d+", expr):
        return float(expr)

    # PleaseRunModule(ModAlias, "FnName", arg1, arg2)
    m_mod_call = re.fullmatch(r'PleaseRunModule\((\w+),\s*["\'](\w+)["\'](?:,\s*(.*))?\)', expr)
    if m_mod_call:
        alias, fn_name, raw_args = m_mod_call.groups()
        if alias not in api.modules:
            raise NameError(f"Unknown module alias: {alias}")
        args = [_eval_value(a, api) for a in _split_args(raw_args or "")]
        mod = api.modules[alias]
        return run_module_function(
            mod,
            fn_name,
            args,
            lambda body, scope: _exec_with_scope(body, api, scope, base_dir=mod.path.parent, module=mod),
        )

    # 1. Cộng / trừ (ngoài ngoặc & ngoặc kép) — ưu tiên tách nối chuỗi/tổng trước
    idx, op = _find_top_level_op(expr, ("+", "-"))
    if idx != -1:
        left, right = expr[:idx], expr[idx + 1 :]
        lv, rv = _eval_value(left, api), _eval_value(right, api)
        if op == "+":
            if isinstance(lv, str) or isinstance(rv, str):
                return f"{lv}{rv}"
            return lv + rv
        if isinstance(lv, str) or isinstance(rv, str):
            return str(lv).replace(str(rv), "", 1)
        return lv - rv

    # 2. Nhân / chia / chia dư (ngoài ngoặc & ngoặc kép)
    idx, op = _find_top_level_op(expr, ("*", "/", "%"))
    if idx != -1:
        left, right = expr[:idx], expr[idx + 1 :]
        lv, rv = _eval_value(left, api), _eval_value(right, api)
        if isinstance(lv, bool) or isinstance(rv, bool):
            raise TypeError(f"Operator '{op}' does not accept Yes/No")
        if op == "*":
            return lv * rv
        if op == "/":
            if rv == 0:
                raise ZeroDivisionError("PoliteLang: division by zero")
            return lv / rv
        return lv % rv

    # 3. Gọi hàm builtin / function
    m_call = re.fullmatch(r"(\w+)\((.*)\)", expr)
    if m_call:
        fn_name, raw_args = m_call.groups()
        args = [_eval_value(a, api) for a in _split_args(raw_args)]
        if api.current_module and fn_name in api.current_module.functions:
            fn = api.current_module.functions[fn_name]
            base_scope = dict(api.current_module.globals_scope)
            return call_typed_function(
                fn,
                args,
                base_scope,
                lambda body, scope: _exec_with_scope(
                    body, api, scope, base_dir=api.current_module.path.parent, module=api.current_module
                ),
            )
        if fn_name in api.builtins:
            return api.builtins[fn_name](*args)
        if fn_name in api.functions:
            fn = api.functions[fn_name]
            base_scope = dict(api.scopes[0])
            return call_typed_function(
                fn,
                args,
                base_scope,
                lambda body, scope: _exec_with_scope(body, api, scope),
            )
        raise NameError(f"Unknown function: {fn_name}")

    return api.get_var(expr)

def _eval_cond(cond: str, api: RuntimeAPI) -> bool:
    cond = cond.strip()
    m_is = re.fullmatch(r"(.+?)\s+is\s+(Yes|No)", cond)
    if m_is:
        val = bool(_eval_value(m_is.group(1), api))
        return val if m_is.group(2) == "Yes" else not val
    m_cmp = re.fullmatch(r"(.+?)\s*(==|!=|>=|<=|>|<)\s*(.+)", cond)
    if m_cmp:
        l, op, r = _eval_value(m_cmp.group(1), api), m_cmp.group(2), _eval_value(m_cmp.group(3), api)
        return {"==": l == r, "!=": l != r, ">=": l >= r, "<=": l <= r, ">": l > r, "<": l < r}[op]
    return bool(_eval_value(cond, api))

def _find_top_level_op(expr: str, ops: Tuple[str, ...]) -> Tuple[int, str]:
    """Find the rightmost binary operator outside quoted/nested sections."""
    quote: Optional[str] = None
    depth = 0
    escaped = False
    candidates: List[Tuple[int, str]] = []
    for idx, ch in enumerate(expr):
        if escaped:
            escaped = False
            continue
        if quote is not None:
            if ch == "\\":
                escaped = True
            elif ch == quote:
                quote = None
            continue
        if ch in ('"', "'"):
            quote = ch
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth < 0:
                raise PolitenessError("Unexpected ')' in expression")
        elif depth == 0 and ch in ops:
            previous = expr[:idx].rstrip()
            if not previous:
                continue
            if ch in "+-" and previous[-1] in "+-*/%(":
                continue
            candidates.append((idx, ch))
    if quote is not None or depth != 0:
        raise PolitenessError("Unclosed quote or parenthesis in expression")
    return candidates[-1] if candidates else (-1, "")

def _find_block_end(lines: List[str], start: int) -> Tuple[Optional[int], int]:
    depth = 1
    else_idx = None
    i = start
    while i < len(lines):
        ln = lines[i]
        if ln.startswith(("Please If ", "PleaseIf ", "PleaseWhile ", "PleaseCreateFunction ", "PleasePrivate PleaseCreateFunction ")):
            depth += 1
        elif ln in {"Please Else then:", "PleaseElse then:"} and depth == 1 and else_idx is None:
            else_idx = i
        elif ln in {"Please End", "PleaseEnd"}:
            depth -= 1
            if depth == 0:
                return else_idx, i
        i += 1
    raise PolitenessError("Missing 'Please End' or 'PleaseEnd'")


def _load_module_file(path: Path, alias: str, parent_api: RuntimeAPI) -> PoliteModule:
    mod_api = RuntimeAPI(
        out=parent_api.out,
        quiet=parent_api.quiet,
        permissions=Permissions(
            allow_fs=parent_api.permissions.allow_fs,
            allow_shell=parent_api.permissions.allow_shell,
            sandbox_root=path.parent,
        ),
        registry=parent_api.registry,
    )
    lines = [ln.strip() for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.strip().startswith("#")]
    _exec_lines(lines, mod_api)
    return PoliteModule(
        name=alias,
        path=path,
        globals_scope=mod_api.scopes[-1],
        private_vars=mod_api.private_vars,
        functions=mod_api.functions,
    )


def _exec_with_scope(
    lines: List[str],
    api: RuntimeAPI,
    scope: Dict[str, Any],
    base_dir: Optional[Path] = None,
    module: Optional[PoliteModule] = None,
) -> None:
    prev_root = api.permissions.sandbox_root
    prev_mod = api.current_module
    if base_dir is not None:
        api.permissions.sandbox_root = base_dir
    if module is not None:
        api.current_module = module
    api.scopes.append(scope)
    try:
        _exec_lines(lines, api)
    finally:
        api.scopes.pop()
        api.permissions.sandbox_root = prev_root
        api.current_module = prev_mod

def _exec_lines(lines: List[str], api: RuntimeAPI) -> None:
    i = 0
    while i < len(lines):
        line = lines[i]
        is_private = False
        if line.startswith("PleasePrivate "):
            is_private = True
            line = line[len("PleasePrivate "):].strip()

        if line == "PleaseBreak":
            raise BreakSignal()
        if line == "PleaseContinue":
            raise ContinueSignal()
        if line.startswith("PleaseReturn "):
            raise ReturnSignal(_eval_value(line[len("PleaseReturn "):], api))
        if line.startswith("PleaseThrow "):
            msg = _eval_value(line[len("PleaseThrow "):], api)
            raise ThrowSignal(PolitenessThrowError(str(msg)))

        # PleaseGetModule "helper.polite" as Helper
        m_mod = re.fullmatch(r'PleaseGetModule\s+["\'](.+?)["\']\s+as\s+(\w+)', line)
        if m_mod:
            rel_path, alias = m_mod.groups()
            mod = api.registry.load_module(
                rel_path,
                api.permissions.sandbox_root,
                lambda p, name: _load_module_file(p, name, api),
            )
            api.modules[alias] = mod
            i += 1
            continue

        # PleaseCreateFunction Name(ShouldInt(a), ...):
        if line.startswith("PleaseCreateFunction ") and line.endswith(":"):
            sig = line[len("PleaseCreateFunction "):-1].strip()
            m_fn = re.fullmatch(r"(\w+)\((.*)\)", sig)
            if not m_fn:
                raise PolitenessError(f"Invalid function signature: {line}")
            fn_name, raw_params = m_fn.groups()
            _, end_idx = _find_block_end(lines, i + 1)
            api.functions[fn_name] = TypedFunctionDef(
                name=fn_name,
                params=parse_typed_params(raw_params),
                body=lines[i + 1:end_idx],
                is_private=is_private,
            )
            i = end_idx + 1
            continue

        if (line.startswith("Please If ") or line.startswith("PleaseIf ")) and line.endswith(" then:"):
            prefix_len = len("Please If ") if line.startswith("Please If ") else len("PleaseIf ")
            cond = line[prefix_len:-len(" then:")]
            else_idx, end_idx = _find_block_end(lines, i + 1)
            branch = lines[i + 1:else_idx if else_idx is not None else end_idx] if _eval_cond(cond, api) else (lines[else_idx + 1:end_idx] if else_idx is not None else [])
            _exec_lines(branch, api)
            i = end_idx + 1
            continue

        if line.startswith("PleaseWhile ") and line.endswith(" then:"):
            cond = line[len("PleaseWhile "):-len(" then:")]
            _, end_idx = _find_block_end(lines, i + 1)
            body = lines[i + 1:end_idx]
            guards = 0
            while _eval_cond(cond, api):
                guards += 1
                if guards > 100_000:
                    raise RuntimeError("Loop guard triggered")
                try:
                    _exec_lines(body, api)
                except ContinueSignal:
                    continue
                except BreakSignal:
                    break
            i = end_idx + 1
            continue

        # PleaseExecuteInt / PleaseExecuteFloat / PleaseExecuteString "expr" into var
        m_exec = re.fullmatch(r'PleaseExecute(Int|Float|String)\s+(.+?)\s+into\s+(\w+)', line)
        if m_exec:
            kind, raw_expr, var_name = m_exec.groups()
            val = execute_typed(raw_expr, kind, lambda e: _eval_value(e, api))
            api.set_var(var_name, val, create_local=False)
            i += 1
            continue

        # PleaseSafeExecuteInt / Float / String / Dynamic "expr" into var
        m_safe = re.fullmatch(r'PleaseSafeExecute(Int|Float|String|Dynamic)\s+(.+?)\s+into\s+(\w+)', line)
        if m_safe:
            kind, raw_expr, var_name = m_safe.groups()
            val = safe_execute(kind, raw_expr, lambda e: _eval_value(e, api))
            api.set_var(var_name, val, create_local=False)
            i += 1
            continue

        if line.startswith("PleaseLet "):
            name, rhs = line[len("PleaseLet "):].split("=", 1)
            rhs_expr, bound = parse_bound_clause(rhs)
            name = name.strip()
            if is_private:
                api.private_vars.add(name)
            api.set_var(name, _eval_value(rhs_expr, api), create_local=True, bound=bound)
        elif line.startswith("PleaseSet "):
            name, rhs = line[len("PleaseSet "):].split("=", 1)
            rhs_expr, bound = parse_bound_clause(rhs)
            api.set_var(name.strip(), _eval_value(rhs_expr, api), create_local=False, bound=bound)
        elif line.startswith("PleaseSleepMs "):
            time.sleep(max(0, int(_eval_value(line[len("PleaseSleepMs "):], api))) / 1000.0)
        elif line.startswith("PleasePrint "):
            api.out.append(str(_eval_value(line[len("PleasePrint "):], api)))
        elif line.startswith("PleaseComment "):
            if not api.quiet:
                raw_comment = line[len("PleaseComment "):].strip()
                comment = _eval_value(raw_comment, api) if raw_comment.startswith(('"', "'")) else raw_comment
                api.out.append(f"[INFO] {comment}")
        elif line.startswith("PleaseTrace "):
            raw_t = line[len("PleaseTrace "):].strip()
            trace_value = _eval_value(raw_t, api) if raw_t.startswith(('"', "'")) else raw_t
            api.out.append(f"[TRACE] {trace_value}")
        else:
            raise PolitenessError(f"Unknown or impolite statement: {line}")

        i += 1


def run_politelang(source: str, api: Optional[RuntimeAPI] = None) -> List[str]:
    api = api or RuntimeAPI()
    lines = [ln.strip() for ln in source.splitlines() if ln.strip() and not ln.strip().startswith("#")]
    try:
        _exec_lines(lines, api)
    except ThrowSignal as sig:
        raise sig.error from None
    return api.out


if __name__ == "__main__":
    if "--legacy" not in sys.argv[1:]:
        from polite.__main__ import main as ast_main
        raise SystemExit(ast_main(sys.argv[1:]))

    legacy_args = [arg for arg in sys.argv[1:] if arg != "--legacy"]
    allow_fs = "--allow-fs" in legacy_args
    quiet = "--quiet" in legacy_args
    paths = [arg for arg in legacy_args if not arg.startswith("--")]
    if paths and Path(paths[0]).exists():
        target = Path(paths[0]).resolve()
        source = target.read_text(encoding="utf-8")
        root = target.parent
    else:
        source = 'PleasePrint "PoliteScript Legacy runtime ready!"'
        root = Path.cwd()

    api = RuntimeAPI(quiet=quiet, permissions=Permissions(allow_fs=allow_fs, sandbox_root=root))
    print("\n".join(run_politelang(source, api)))
