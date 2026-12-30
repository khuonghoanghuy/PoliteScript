# Changelog

## v0.0.9-dev

### Added
- Added an explicit Python addon loader with metadata and addon API version checks.
- Added repeatable `python -m polite --addon PATH` options to load trusted addons before script execution.
- Added addon registration rollback, duplicate addon-name checks, a reference addon, and loader regression tests.
- Added triple-quoted multiline strings and explicit escape handling for newline, carriage return, tab, NUL, quotes, backslash, hexadecimal, and Unicode escapes.
- Preserved unknown string escapes literally and added source-aware diagnostics for unterminated or malformed strings.
- Added a shared built-in registration contract with callable/name validation, duplicate rejection, and atomic registry updates across API modules.
- Added list literals (`[value, ...]`) and object literals (`{"key": value}`), including nested collections.
- Added zero-based list/string indexing, object key lookup, and indexed list/object assignment with `PleaseSet`.
- Added 11 collection built-ins for length, mutation, membership, and object inspection.
- Added optional function parameters with default values for typed and dynamic parameters. Defaults are evaluated when the function is defined, and required parameters must precede optional ones.
- Added collection and optional-argument examples and regression tests.

### Notes
- Collection literals and indexing are implemented in the AST runtime. JSON parse results now support direct indexing and mutation before serialization.
- Python addons are trusted host-side Python code and are not sandboxed. Addons must explicitly declare the supported addon API version.

## v0.0.8-dev

### Added
- Completed the built-in API reference for all 35 functions registered by `politeTypes`, `politeMath`, `politeIO`, and `politeJSON`.
- Added a registry-to-documentation test so newly registered API built-ins cannot silently go undocumented.
- Expanded built-in API descriptions with signatures, defaults, return behavior, permission requirements, and conversion/error details.

### Verified
- Revalidated `PleaseJSONParse` and `PleaseJSONStringify` as AST built-ins with structured `PolitenessJSONError` messages.
- Expanded JSON edge-case coverage for nested unsupported values and nested non-finite numbers.

## v0.0.7-dev

### Added
- Added `PleaseJSONParse` and `PleaseJSONStringify` AST built-ins for JSON-compatible values.
- Added structured JSON errors with line/column diagnostics for invalid input and clear serialization failure messages.
- Added JSON parse/serialize tests covering nested values, Unicode, scalar types, invalid JSON, and unsupported values.

## v0.0.6-dev

### Added
- Added source-span metadata to AST nodes, including filename, start position, and end position.
- Added filename/line/column annotations to AST runtime errors.
- Added filename-aware lexer/parser diagnostics with consistent fail-fast behavior.
- Passed script filenames through the AST CLI into frontend diagnostics.
- Added typed and safe execution statements to the AST interpreter.
- Added `PleaseGetModule` and `PleaseRunModule` with sandboxed paths, caching, circular-import protection, and private-function enforcement.
- Added `PleaseComment`, `PleaseTrace`, `PleaseThrow`, and `PleaseSleepMs` AST semantics.
- Expanded AST acceptance tests to execute every repository example and verify the file I/O example round trip.
- Added differential tests against the legacy runtime for implemented legacy constructs; both runtime paths agree across the compatibility fixtures.
- Added numeric range bounds with `boundTo [minimum, maximum]` and explicit diagnostics for deprecated target-scope bounds and split conditional aliases.
- Switched the default `polite_runner.py` CLI to AST after the acceptance matrix passed; the legacy runtime remains available with `--legacy`.
- Kept the legacy compatibility matrix as a separate gate before changing the default runtime.

### Migration focus
- Retain the legacy runtime as an explicit fallback while monitoring compatibility and collecting representative performance measurements.

## v0.0.5-dev

### Added
- Added `And`, `Or`, and `Not` to AST boolean expressions with explicit precedence and parenthesized grouping.
- Added strict `Yes` / `No` operand validation and short-circuit evaluation for `And` and `Or`.
- Added regression coverage for precedence, negation, grouping, short-circuiting, and malformed expressions.

### Migration focus
- Consolidate execution on the AST interpreter, with legacy removal gated by compatibility acceptance tests.
- Complete AST parity for typed execution, modules, comments/tracing, throw semantics, source-aware diagnostics, logical expressions, and parser diagnostics.
- No legacy runtime code is removed until the acceptance matrix and migration tests pass.


## v0.0.4-dev

### Added
- Standardized conditional statement keywords as `PleaseIf`, `PleaseIfElse`, `PleaseElse`, and `PleaseEnd`.
- Added inclusive integer `PleaseFor variable = start to stop then:` loops with automatic ascending/descending iteration and bounded execution.
- Added `PleaseSwitch expression then:`, ordered `Case value:` branches, and optional `PleaseElse:` default handling.
- Added AST nodes, interpreter execution, parser coverage, and runtime tests for the new control-flow statements.
- Prevented `PleaseBreak` and `PleaseContinue` signals from escaping a user-function boundary.

### Notes
- Switch executes only the first matching case; there is no fall-through.
- Added a complete AST-compatible control-flow example and refreshed older examples to use the current `PleaseIf`, `PleaseIfElse`, `PleaseElse`, and `PleaseEnd` spellings.
- Preserved the legacy `ShoulDDynamic` type-guard alias in the AST parser.
- Preserved a top-level variable's private-export status when `PleaseFor` reuses its name.
- Python remains the implementation language/runtime host. PoliteScript's syntax and semantics are independently designed.

## v0.0.3-dev

### Added
- Added a tree-walking AST interpreter and the `python -m polite` execution entry point.
- Added user-defined functions with typed parameters, local scopes, return values, recursion, and a configurable call-depth limit.
- Added `PleasePrivate` declarations for top-level variables and functions, with guarded public-export accessors.
- Added interpreter regression tests for function behavior, type guards, private declarations, and invalid control flow.
- Added an AST interpreter benchmark scaffold.

### Compatibility and performance
- Kept `polite_runner.py` available for syntax not yet supported by the AST interpreter.
- Private access is guarded through the current public-export accessors; cross-module enforcement awaits AST module loading.
- No AST runtime speedup is claimed. Comparative benchmarks against the legacy runtime remain future work.

## v0.0.2-dev

### Added
- Added a dedicated lexer with token kinds, escaped string handling, comments, numbers, identifiers, and source line/column locations.
- Added a Pratt expression parser with explicit operator precedence and left associativity.
- Added AST nodes for literals, names, unary/binary expressions, calls, variables, print, return, conditionals, loops, break, and continue.
- Added opt-in `polite.parse(source)` frontend API and frontend regression tests.
- Added a repeatable lexer/parser microbenchmark.

### Compatibility and performance
- Kept the v0.0.1 runtime as the default execution path while the new frontend is validated.
- No runtime speedup is claimed yet. The benchmark currently measures frontend lexing/parsing, not full program execution.
- AST interpreter integration, runtime profiling, and end-to-end performance comparisons remain future work.

## v0.0.1-dev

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
- JSON helpers and typed list APIs remain outside this release.
