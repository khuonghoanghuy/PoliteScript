# PoliteLang TODO

This roadmap is based on the uploaded source snapshot. Items are not considered complete unless implemented and tested.

## Runtime and language
- [ ] Add automated tests for expressions, scopes, functions, return, break/continue, conditionals, loops, exceptions, modules, and built-ins.
- [ ] Fix argument parsing for nested calls, quoted commas, escaped quotes, and nested collections.
- [ ] Define operator precedence, associativity, unary operators, and parentheses.
- [ ] Review the duplicated function-call parsing block in _eval_value.
- [ ] Add filename, line, and column information to errors.
- [ ] Implement PleaseFor and define iteration semantics.
- [ ] Implement PleaseSwitchOf, typed cases, and optional default.
- [ ] Define collection/list syntax and operations.
- [ ] Add logical operators and a complete boolean-expression grammar.
- [ ] Define string escaping and multiline strings.
- [ ] Define function defaults, optional arguments, and return behavior.

## Types, safety, and permissions
- [ ] Test ShouldInt, ShouldString, ShouldFloat, and ShouldDynamic guards.
- [ ] Implement or remove the currently unused BoundRule.target_scope behavior.
- [ ] Make PleaseExecute* and PleaseSafeExecute* conversion rules consistent and documented.
- [ ] Add recursion, nesting, and execution-time limits.
- [ ] Enforce sandbox boundaries for module imports as well as file I/O.
- [ ] Test circular imports, caching, aliases, and private access.
- [ ] Clarify allow_shell: implement a restricted API only if intended, otherwise remove the unused permission.
- [ ] Test filesystem access is denied unless --allow-fs is enabled.
- [ ] Review symlink and path traversal behavior.

## Built-in APIs
- [ ] Document every builtin registered by the api modules.
- [ ] Add PleaseJSON parse/serialize helpers with useful errors.
- [ ] Add list helpers and typed-list behavior, including the proposed PleaseList ShouldInt.
- [ ] Add sprite-sheet loading API if still in scope.
- [ ] Define and test a stable API registration contract.

## Pygame and game loop
- [ ] Decide whether Pygame is optional or a core dependency.
- [ ] Design beginner-friendly Create / Update / Draw functions.
- [ ] Implement a configurable game loop targeting 30 FPS.
- [ ] Separate update timing, rendering, and input handling.
- [ ] Add a runnable Pygame example and platform tests.
- [ ] Prevent blocking sleeps and unbounded interpreter work from stalling frames.

## Documentation and release
- [ ] Add examples for variables, conditions, loops, functions, modules, safe conversion, and file I/O.
- [ ] Write syntax and builtin API references.
- [ ] Document installation and supported Python versions.
- [ ] Add CLI help, version output, and clear exit codes.
- [ ] Add packaging metadata and a stable entry point.
- [ ] Add CI for tests and syntax checks.
- [ ] Add license, contribution guide, and changelog.
- [ ] Define versioning and compatibility policy.
- [ ] Review expression evaluation, filesystem access, and module loading for security.
- [ ] Add an end-to-end acceptance suite.

## Snapshot notes
- The uploaded runtime currently contains variables, arithmetic, comparisons, conditionals, while-loops, typed functions, module loading, exception signals, and API registration.
- The uploaded api/ files provide math, file I/O, type-safety helpers, function helpers, module support, and custom errors.
- All eight uploaded Python files passed Python bytecode compilation. This is a syntax check, not proof of runtime correctness.
- Pygame, JSON helpers, PleaseFor, PleaseSwitchOf, and the proposed list/sprite-sheet helpers are not present in this snapshot.
