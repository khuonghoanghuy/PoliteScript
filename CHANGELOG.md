# Changelog

## v0.0.2-dev

### Added
- Added a dedicated lexer with token kinds, escaped string handling, comments, and source line/column locations.
- Added a Pratt expression parser with explicit operator precedence and left associativity.
- Added AST nodes for literals, names, unary/binary expressions, calls, variables, print, return, conditionals, loops, break, and continue.
- Added opt-in `polite.parse(source)` frontend API and frontend regression tests.
- Added a repeatable lexer/parser microbenchmark.

### Compatibility and performance
- Kept the v0.0.1 runtime as the default execution path while the new frontend is validated.
- No runtime speedup is claimed yet. The benchmark currently measures frontend lexing/parsing, not full program execution.
- AST interpreter integration, runtime profiling, and end-to-end performance comparisons remain future work.

## v0.0.1 Pre-release

### Fixed
- Corrected duplicate function-call parsing code in the runtime.
- Improved argument splitting for nested calls, quoted commas, escaped quotes, and malformed argument lists.
- Made same-precedence arithmetic operators left-associative.
- Added support for expressions wrapped in parentheses.
- Preserved the original expression for typed and safe execution, avoiding accidental double evaluation of string variables.
- Reworked comment and trace formatting to remain compatible with Python 3.10 and newer.

### Added
- Initial automated runtime regression tests.
- GitHub Actions checks for Python 3.10, 3.11, and 3.12.

### Notes
- This is an early pre-release. Language features listed as planned in TODO.md are not implied to be implemented.
- Pygame integration, PleaseFor, PleaseSwitchOf, JSON helpers, and typed list/sprite-sheet APIs remain outside this release.
