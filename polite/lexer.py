"""Tokenizer for the PoliteLang v0.0.2 frontend.

The lexer is deliberately independent from the runtime so it can be adopted
incrementally without breaking the v0.0.1 execution path.
"""
from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class Token:
    kind: str
    value: str
    line: int
    column: int
    end_line: int = 0
    end_column: int = 0


class LexerError(SyntaxError):
    def __init__(self, message: str, line: int, column: int, filename: str = None):
        location = f"{filename}:" if filename else ""
        super().__init__(f"{location}{line}:{column}: {message}")
        self.line = line
        self.column = column
        self.filename = filename


class Lexer:
    _TWO_CHAR = {"==", "!=", ">=", "<="}
    _SINGLE = set("+-*/%()=,:<>[]{}")

    def __init__(self, source: str, filename: str = None):
        self.source = source
        self.filename = filename
        self.index = 0
        self.line = 1
        self.column = 1
        self.tokens: List[Token] = []

    def _peek(self, offset: int = 0) -> str:
        pos = self.index + offset
        return self.source[pos] if pos < len(self.source) else ""

    def _advance(self) -> str:
        ch = self._peek()
        if ch:
            self.index += 1
            if ch == "\n":
                self.line += 1
                self.column = 1
            else:
                self.column += 1
        return ch

    def _emit(self, kind: str, value: str, line: int, column: int) -> None:
        self.tokens.append(Token(kind, value, line, column, self.line, self.column))

    def tokenize(self) -> List[Token]:
        while self._peek():
            ch = self._peek()
            if ch in " \t\r":
                self._advance()
                continue
            if ch == "\n":
                line, col = self.line, self.column
                self._advance()
                self._emit("NEWLINE", "\n", line, col)
                continue
            if ch == "#":
                while self._peek() and self._peek() != "\n":
                    self._advance()
                continue
            line, col = self.line, self.column
            if ch in "\"'":
                self._string()
            elif ch.isdigit():
                self._number()
            elif ch.isalpha() or ch == "_":
                self._identifier()
            elif self._peek() + self._peek(1) in self._TWO_CHAR:
                op = self._advance() + self._advance()
                self._emit("OP", op, line, col)
            elif ch in self._SINGLE:
                self._advance()
                kind = "PUNCT" if ch in "(),:[]{}" else "OP"
                self._emit(kind, ch, line, col)
            else:
                raise LexerError(f"Unexpected character {ch!r}", line, col, self.filename)
        self._emit("EOF", "", self.line, self.column)
        return self.tokens

    def _string(self) -> None:
        quote = self._advance()
        line, col = self.line, self.column - 1
        triple = self._peek() == quote and self._peek(1) == quote
        if triple:
            self._advance()
            self._advance()
        chars = []
        simple = {"n": "\n", "r": "\r", "t": "\t", "0": "\0",
                  "\\": "\\", "'": "'", '"': '"'}

        while self._peek():
            if triple:
                if self._peek() == quote and self._peek(1) == quote and self._peek(2) == quote:
                    self._advance()
                    self._advance()
                    self._advance()
                    self._emit("STRING", "".join(chars), line, col)
                    return
            elif self._peek() == quote:
                self._advance()
                self._emit("STRING", "".join(chars), line, col)
                return

            ch = self._advance()
            if ch == "\n" and not triple:
                raise LexerError("Unterminated string literal", line, col, self.filename)
            if ch != "\\":
                chars.append(ch)
                continue

            esc_line, esc_col = self.line, self.column - 1
            escaped = self._advance()
            if not escaped:
                raise LexerError("Unterminated escape sequence", esc_line, esc_col, self.filename)
            if escaped in simple:
                chars.append(simple[escaped])
                continue
            widths = {"x": 2, "u": 4, "U": 8}
            if escaped in widths:
                width = widths[escaped]
                digits = "".join(self._advance() for _ in range(width))
                if len(digits) != width or any(c not in "0123456789abcdefABCDEF" for c in digits):
                    raise LexerError(f"Invalid \\{escaped} escape; expected {width} hexadecimal digits",
                                     esc_line, esc_col, self.filename)
                try:
                    chars.append(chr(int(digits, 16)))
                except ValueError:
                    raise LexerError("Invalid Unicode code point in string escape",
                                     esc_line, esc_col, self.filename) from None
                continue
            # Unknown escapes remain literal instead of silently losing the slash.
            chars.extend(("\\", escaped))

        raise LexerError("Unterminated string literal", line, col, self.filename)
    def _number(self) -> None:
        line, col = self.line, self.column
        chars = []
        while self._peek().isdigit():
            chars.append(self._advance())
        kind = "INT"
        if self._peek() == "." and self._peek(1).isdigit():
            kind = "FLOAT"
            chars.append(self._advance())
            while self._peek().isdigit():
                chars.append(self._advance())
        self._emit(kind, "".join(chars), line, col)

    def _identifier(self) -> None:
        line, col = self.line, self.column
        chars = [self._advance()]
        while self._peek().isalnum() or self._peek() == "_":
            chars.append(self._advance())
        value = "".join(chars)
        self._emit("IDENT", value, line, col)


def tokenize(source: str, filename: str = None) -> List[Token]:
    return Lexer(source, filename=filename).tokenize()
