# PoliteScript TODO

This roadmap tracks implementation status. A task is complete only when implemented and covered by tests.

## Frontend and AST engine
- [x] Add a dedicated lexer with token types and source locations.
- [x] Add escaped quoted strings, comments, numbers, identifiers, and operators to the lexer.
- [x] Add a Pratt expression parser with documented precedence and left associativity.
- [x] Add AST nodes for core expressions, statements, and user-defined functions.
- [x] Add frontend regression tests and a lexer/parser microbenchmark.
- [x] Add a direct AST tree-walking interpreter.
- [x] Add an opt-in `python -m polite` command.
- [x] Add AST execution tests for variables, arithmetic, builtins, conditionals, loops, break/continue, and loop limits.
- [x] Add user-defined functions, typed parameters, calls, return scopes, and bounded recursion.
- [x] Add PleasePrivate declarations and guarded public-export accessors.
- [x] Use PleaseIf, PleaseIfElse, PleaseElse, and PleaseEnd for conditional chains.
- [x] Implement inclusive integer PleaseFor loops with ascending/descending bounds and loop limits.
- [x] Implement PleaseSwitch with ordered Case matching and an optional PleaseElse default.
- [ ] Enforce private access across AST modules when module loading is implemented.
- [ ] Build and pass the AST compatibility acceptance suite; only then make AST execution the default.
- [ ] Add typed execution, module loading, comments/tracing, and throw semantics to the AST.
- [ ] Add filename-aware diagnostics and source spans to AST nodes.
- [x] Add `And`, `Or`, and `Not` with boolean-only operands, documented precedence, parentheses, and short-circuit evaluation.
- [ ] Add parser recovery or consistently fail-fast diagnostics.

## Runtime correctness and performance
- [ ] Build an AST compatibility acceptance matrix covering every example and every documented legacy feature.
- [ ] Identify unsupported legacy-only syntax and either implement it in AST or explicitly deprecate it with migration notes.
- [ ] Add end-to-end compatibility tests for every existing example and legacy feature.
- [ ] Establish v0.0.1 execution benchmarks for representative scripts.
- [ ] Compare AST execution against the legacy runtime on identical workloads.
- [ ] Profile game-like workloads before optimizing; prioritize scope lookup, dispatch, and allocation only when measurements justify it.
- [ ] Add safe compiled-program caching where source and permissions are accounted for.
- [ ] Add execution-time, recursion, nesting, and memory limits.
- [ ] Add filename, line, and column information to runtime errors.
- [ ] Remove `polite_runner.py` and the legacy execution engine only after feature parity, compatibility acceptance, CLI migration, and migration tests pass.

## Language features
- [ ] Define collection/list syntax and operations.
- [ ] Define function defaults and optional arguments.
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

## Optional Pygame addon and game loop
- [ ] Design a stable addon interface without making Pygame a core dependency.
- [ ] Design beginner-friendly Create / Update / Draw functions.
- [ ] Implement a configurable game loop targeting 30 FPS.
- [ ] Separate update timing, rendering, and input handling.
- [ ] Add a runnable Pygame example and platform tests.
- [ ] Prevent blocking sleeps and unbounded interpreter work from stalling frames.

## Documentation and release
- [ ] Add syntax and builtin API references.
- [ ] Document installation and supported Python versions.
- [ ] Add CI for tests and syntax checks.
- [ ] Add contribution guide.
- [ ] Define versioning and compatibility policy.
- [ ] Review expression evaluation, filesystem access, and module loading for security.
- [ ] Add an end-to-end acceptance suite.
