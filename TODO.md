# PoliteLang TODO

This roadmap tracks implementation status for the v0.0.2 development branch. A task is complete only when implemented and covered by tests.

## Frontend (v0.0.2)
- [x] Add a dedicated lexer with token types and source locations.
- [x] Add escaped quoted strings, comments, numbers, identifiers, and operators to the lexer.
- [x] Add a Pratt expression parser with documented precedence and left associativity.
- [x] Add AST nodes for core expressions and statements.
- [x] Add frontend regression tests.
- [x] Add a repeatable lexer/parser microbenchmark.
- [ ] Integrate AST parsing into the normal runtime without changing existing program behavior.
- [ ] Add an AST interpreter and migrate expression evaluation.
- [ ] Add filename-aware diagnostics and source spans to AST nodes.
- [ ] Expand grammar coverage for PleasePrivate, typed execution, modules, functions, logical operators, and all existing API syntax.
- [ ] Add parser recovery or consistently fail-fast diagnostics.

## Runtime correctness and performance
- [ ] Add end-to-end tests for expressions, scopes, functions, return, break/continue, conditionals, loops, exceptions, modules, and built-ins.
- [ ] Establish v0.0.1 execution benchmarks for representative scripts.
- [ ] Compare v0.0.2 end-to-end performance against the v0.0.1 baseline.
- [ ] Profile before optimizing; prioritize scope lookup, repeated parsing, and function dispatch only when measurements justify it.
- [ ] Cache compiled ASTs for unchanged source where safe.
- [ ] Add recursion, nesting, and execution-time limits.
- [ ] Add filename, line, and column information to runtime errors.

## Language features
- [ ] Implement PleaseFor and define iteration semantics.
- [ ] Implement PleaseSwitchOf, typed cases, and optional default.
- [ ] Define collection/list syntax and operations.
- [ ] Add logical operators and a complete boolean-expression grammar.
- [ ] Define function defaults, optional arguments, and return behavior.
- [ ] Review string escaping and multiline strings for compatibility.
- [ ] Define and test a stable API registration contract.

## Types, safety, and permissions
- [ ] Test ShouldInt, ShouldString, ShouldFloat, and ShouldDynamic guards.
- [ ] Implement or remove the currently unused BoundRule.target_scope behavior.
- [ ] Make PleaseExecute* and PleaseSafeExecute* conversion rules consistent and documented.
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
- [ ] Add contribution guide.
- [ ] Define versioning and compatibility policy.
- [ ] Review expression evaluation, filesystem access, and module loading for security.
- [ ] Add an end-to-end acceptance suite.
