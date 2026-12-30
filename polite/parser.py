"""Recursive-descent statement parser and Pratt expression parser."""
from typing import List, Sequence

from . import ast_nodes as ast
from .lexer import Token, tokenize


class ParserError(SyntaxError):
    def __init__(self, message: str, token: Token, filename: str = None):
        location = f"{filename}:" if filename else ""
        super().__init__(f"{location}{token.line}:{token.column}: {message}")
        self.line = token.line
        self.column = token.column
        self.filename = filename


class Parser:
    _PRECEDENCE = {
        "Or": 5,
        "And": 7,
        "==": 10, "!=": 10, ">": 10, "<": 10, ">=": 10, "<=": 10,
        "+": 20, "-": 20,
        "*": 30, "/": 30, "%": 30,
    }
    _TYPE_GUARDS = {
        "ShouldInt": "Int",
        "ShouldFloat": "Float",
        "ShouldString": "String",
        "ShouldDynamic": "Dynamic",
        "ShoulDDynamic": "Dynamic",
    }

    def __init__(self, tokens: Sequence[Token], filename: str = None):
        self.tokens = tokens
        self.filename = filename
        self.index = 0

    @property
    def current(self) -> Token:
        return self.tokens[self.index]

    def _advance(self) -> Token:
        token = self.current
        if token.kind != "EOF":
            self.index += 1
        return token

    def _check(self, value: str) -> bool:
        return self.current.value == value

    def _match(self, value: str) -> bool:
        if self._check(value):
            self._advance()
            return True
        return False

    def _expect(self, value: str) -> Token:
        if not self._check(value):
            raise ParserError(f"Expected {value!r}, got {self.current.value!r}", self.current, self.filename)
        return self._advance()

    def _skip_newlines(self) -> None:
        while self.current.kind == "NEWLINE":
            self._advance()

    def parse(self) -> ast.Program:
        statements = self._block(stop_words=())
        self._expect("")
        return ast.Program(tuple(statements))

    def _span(self, start: Token, end: Token) -> ast.SourceSpan:
        return ast.SourceSpan(self.filename, start.line, start.column, end.end_line or end.line, end.end_column or end.column)

    def _block(self, stop_words: Sequence[str]) -> List[object]:
        statements = []
        self._skip_newlines()
        while self.current.kind != "EOF" and self.current.value not in stop_words:
            start = self.current
            statement = self._statement()
            end = self.tokens[max(0, self.index - 1)]
            statement.span = self._span(start, end)
            statements.append(statement)
            if self.current.kind == "NEWLINE":
                self._skip_newlines()
            elif self.current.kind != "EOF" and self.current.value not in stop_words:
                raise ParserError("Expected a new line", self.current, self.filename)
        return statements

    def _header_end(self) -> None:
        self._expect("then")
        self._expect(":")
        self._skip_newlines()

    def _statement(self):
        is_private = self._match("PleasePrivate")
        word = self.current.value
        if word == "Please" and self.index + 1 < len(self.tokens) and self.tokens[self.index + 1].value in ("If", "Else", "End"):
            raise ParserError("Legacy split conditional syntax is deprecated; use PleaseIf, PleaseIfElse, PleaseElse, and PleaseEnd", self.current, self.filename)

        if word == "PleaseCreateFunction":
            self._advance()
            name = self._expect_ident()
            self._expect("(")
            parameters = []
            if not self._check(")"):
                saw_default = False
                while True:
                    type_name = "Dynamic"
                    if self.current.value in self._TYPE_GUARDS:
                        type_name = self._TYPE_GUARDS[self._advance().value]
                        self._expect("(")
                        param_name = self._expect_ident()
                        has_default = self._match("=")
                        default_value = self._expression() if has_default else None
                        self._expect(")")
                    else:
                        param_name = self._expect_ident()
                        has_default = self._match("=")
                        default_value = self._expression() if has_default else None
                    if saw_default and not has_default:
                        raise ParserError("Required parameters cannot follow parameters with defaults", self.current, self.filename)
                    saw_default = saw_default or has_default
                    parameters.append(ast.Parameter(param_name, type_name, default_value, has_default))
                    if not self._match(","):
                        break
            self._expect(")")
            self._expect(":")
            self._skip_newlines()
            body = self._block(("PleaseEnd",))
            self._expect("PleaseEnd")
            return ast.FunctionDef(name, tuple(parameters), tuple(body), is_private)

        if word in ("PleaseLet", "PleaseSet"):
            self._advance()
            if word == "PleaseSet":
                if is_private:
                    raise ParserError("PleasePrivate can only prefix PleaseLet or PleaseCreateFunction", self.current, self.filename)
                target = self._expression()
                self._expect("=")
                value = self._expression()
                bound = self._bound_clause()
                if isinstance(target, ast.Name):
                    return ast.SetVar(target.identifier, value, bound)
                if isinstance(target, ast.Index):
                    if bound is not None:
                        raise ParserError("boundTo can only be used with variable assignments", self.current, self.filename)
                    return ast.SetIndex(target.collection, target.key, value)
                raise ParserError("PleaseSet target must be a variable or indexed collection item", self.current, self.filename)
            name = self._expect_ident()
            self._expect("=")
            value = self._expression()
            bound = self._bound_clause()
            if is_private and word != "PleaseLet":
                raise ParserError("PleasePrivate can only prefix PleaseLet or PleaseCreateFunction", self.current, self.filename)
            return ast.Let(name, value, is_private, bound)
        if is_private:
            raise ParserError("PleasePrivate must prefix PleaseLet or PleaseCreateFunction", self.current, self.filename)
        if word == "PleaseGetModule":
            self._advance()
            path = self._expect_string()
            self._expect("as")
            return ast.ModuleImport(path, self._expect_ident())
        if word in ("PleaseExecuteInt", "PleaseExecuteFloat", "PleaseExecuteString"):
            kind = word[len("PleaseExecute"):]
            self._advance()
            value = self._expression()
            self._expect("into")
            return ast.TypedExecute(kind, value, self._expect_ident())
        if word in ("PleaseSafeExecuteInt", "PleaseSafeExecuteFloat", "PleaseSafeExecuteString", "PleaseSafeExecuteDynamic"):
            kind = word[len("PleaseSafeExecute"):]
            self._advance()
            value = self._expression()
            self._expect("into")
            return ast.SafeExecute(kind, value, self._expect_ident())
        if word in ("PleaseComment", "PleaseTrace"):
            self._advance()
            parts = []
            while self.current.kind not in ("NEWLINE", "EOF"):
                parts.append(self._advance())
            message = parts[0].value if len(parts) == 1 and parts[0].kind == "STRING" else " ".join(part.value for part in parts)
            return ast.Comment(message) if word == "PleaseComment" else ast.Trace(message)
        if word == "PleaseSleepMs":
            self._advance()
            return ast.Sleep(self._expression())
        if word == "PleaseThrow":
            self._advance()
            return ast.Throw(self._expression())
        if word == "PleasePrint":
            self._advance()
            return ast.Print(self._expression())
        if word == "PleaseReturn":
            self._advance()
            if self.current.kind in ("NEWLINE", "EOF"):
                return ast.Return()
            return ast.Return(self._expression())
        if word == "PleaseBreak":
            self._advance()
            return ast.Break()
        if word == "PleaseContinue":
            self._advance()
            return ast.Continue()
        if word == "PleaseIf":
            self._advance()
            condition = self._expression()
            self._header_end()
            body = self._block(("PleaseIfElse", "PleaseElse", "PleaseEnd"))
            branches = []
            while self._match("PleaseIfElse"):
                branch_condition = self._expression()
                self._header_end()
                branch_body = self._block(("PleaseIfElse", "PleaseElse", "PleaseEnd"))
                branches.append(ast.If(branch_condition, tuple(branch_body)))
            otherwise = ()
            if self._match("PleaseElse"):
                self._header_end()
                otherwise = tuple(self._block(("PleaseEnd",)))
            self._expect("PleaseEnd")
            for branch in reversed(branches):
                otherwise = (ast.If(branch.condition, branch.body, otherwise),)
            return ast.If(condition, tuple(body), otherwise)
        if word == "PleaseWhile":
            self._advance()
            condition = self._expression()
            self._header_end()
            body = self._block(("PleaseEnd",))
            self._expect("PleaseEnd")
            return ast.While(condition, tuple(body))
        if word == "PleaseFor":
            self._advance()
            variable = self._expect_ident()
            self._expect("=")
            start = self._expression()
            self._expect("to")
            stop = self._expression()
            self._header_end()
            body = self._block(("PleaseEnd",))
            self._expect("PleaseEnd")
            return ast.For(variable, start, stop, tuple(body))
        if word == "PleaseSwitch":
            self._advance()
            value = self._expression()
            self._header_end()
            cases = []
            otherwise = ()
            self._skip_newlines()
            while self._match("Case"):
                case_value = self._expression()
                self._expect(":")
                self._skip_newlines()
                case_body = self._block(("Case", "PleaseElse", "PleaseEnd"))
                cases.append(ast.Case(case_value, tuple(case_body)))
                self._skip_newlines()
            if self._match("PleaseElse"):
                self._expect(":")
                self._skip_newlines()
                otherwise = tuple(self._block(("PleaseEnd",)))
            self._expect("PleaseEnd")
            if not cases:
                raise ParserError("PleaseSwitch requires at least one Case", self.current, self.filename)
            return ast.Switch(value, tuple(cases), otherwise)
        raise ParserError(f"Unknown statement {word!r}", self.current, self.filename)

    def _bound_endpoint(self):
        negative = self._match("-")
        token = self.current
        if token.kind == "IDENT" and token.value.lower() in ("none", "inf"):
            self._advance()
            return None
        if token.kind not in ("INT", "FLOAT"):
            raise ParserError("Range bounds must be numeric or None/inf", token, self.filename)
        self._advance()
        value = float(token.value)
        return -value if negative else value

    def _bound_clause(self):
        if not self._match("boundTo"):
            return None
        if not self._match("["):
            raise ParserError("AST supports range bounds only: use boundTo [minimum, maximum]; target-scope bounds are deprecated", self.current, self.filename)
        minimum = self._bound_endpoint()
        self._expect(",")
        maximum = self._bound_endpoint()
        self._expect("]")
        return ast.BoundRange(minimum, maximum)

    def _expect_string(self) -> str:
        if self.current.kind != "STRING":
            raise ParserError("Expected a quoted module path", self.current, self.filename)
        return self._advance().value

    def _expect_ident(self) -> str:
        if self.current.kind != "IDENT":
            raise ParserError("Expected an identifier", self.current, self.filename)
        return self._advance().value

    def _expression(self, min_precedence: int = 0):
        start = self.current
        node = self._parse_expression(min_precedence)
        end = self.tokens[max(0, self.index - 1)]
        node.span = self._span(start, end)
        return node

    def _parse_expression(self, min_precedence: int = 0):
        token = self._advance()
        if token.kind == "INT":
            left = ast.Literal(int(token.value))
        elif token.kind == "FLOAT":
            left = ast.Literal(float(token.value))
        elif token.kind == "STRING":
            left = ast.Literal(token.value)
        elif token.kind == "IDENT" and token.value in ("Yes", "No"):
            left = ast.Literal(token.value == "Yes")
        elif token.kind == "IDENT" and token.value == "None":
            left = ast.Literal(None)
        elif token.value == "[":
            elements = []
            self._skip_newlines()
            if not self._check("]"):
                while True:
                    elements.append(self._expression())
                    self._skip_newlines()
                    if not self._match(","):
                        break
                    self._skip_newlines()
            self._expect("]")
            left = ast.ListLiteral(tuple(elements))
        elif token.value == "{":
            entries = []
            self._skip_newlines()
            if not self._check("}"):
                while True:
                    if self.current.kind == "STRING":
                        key = self._advance().value
                    elif self.current.kind == "IDENT":
                        key = self._advance().value
                    else:
                        raise ParserError("Object keys must be strings or identifiers", self.current, self.filename)
                    self._expect(":")
                    value = self._expression()
                    entries.append((key, value))
                    self._skip_newlines()
                    if not self._match(","):
                        break
                    self._skip_newlines()
            self._expect("}")
            left = ast.ObjectLiteral(tuple(entries))
        elif token.value == "Not":
            # Not binds below comparisons but above And/Or.
            left = ast.Unary(token.value, self._expression(8))
        elif token.kind == "IDENT":
            left = ast.Name(token.value)
        elif token.value in ("-", "+"):
            left = ast.Unary(token.value, self._expression(40))
        elif token.value == "(":
            left = self._expression()
            self._expect(")")
        else:
            raise ParserError("Expected an expression", token, self.filename)

        left.span = self._span(token, token)
        while True:
            if self._match("("):
                args = []
                if not self._check(")"):
                    while True:
                        args.append(self._expression())
                        if not self._match(","):
                            break
                self._expect(")")
                left = ast.Call(left, tuple(args))
                continue
            if self._match("["):
                key = self._expression()
                self._expect("]")
                left = ast.Index(left, key)
                continue
            op = self.current.value
            precedence = self._PRECEDENCE.get(op, -1)
            if precedence < min_precedence:
                break
            self._advance()
            right = self._expression(precedence + 1)
            left = ast.Binary(left, op, right)
            left.span = self._span(token, self.tokens[max(0, self.index - 1)])
        return left


def parse(source: str, filename: str = None) -> ast.Program:
    parser = Parser(tokenize(source, filename=filename), filename=filename)
    program = parser.parse()
    if parser.tokens:
        program.span = parser._span(parser.tokens[0], parser.tokens[-2] if len(parser.tokens) > 1 else parser.tokens[0])
    return program
