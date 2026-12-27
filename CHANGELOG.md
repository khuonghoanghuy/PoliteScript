# Changelog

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
