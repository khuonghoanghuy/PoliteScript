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
- [x] Enforce private function access across AST module boundaries.
- [x] Build and pass an AST acceptance suite covering every repository example, file I/O round trips, typed execution, modules, tracing, throw, source spans, booleans, and control flow.
- [x] Complete the supported legacy compatibility matrix and migration/deprecation decisions; switch the default CLI to AST only after the matrix passes.
- [x] Add typed execution, sandboxed AST module loading, comments/tracing, and throw semantics to the AST.
- [x] Add filename-aware lexer/parser diagnostics and source spans to AST nodes.
- [x] Add `And`, `Or`, and `Not` with boolean-only operands, documented precedence, parentheses, and short-circuit evaluation.
- [x] Keep parser diagnostics consistently fail-fast with filename, line, and column context.

## Runtime correctness and performance
- [x] Build and pass an AST compatibility acceptance matrix covering every example and every active documented legacy feature.
- [x] Identify unsupported legacy-only syntax and either implement it in AST or explicitly deprecate it with migration notes.
- [x] Add end-to-end AST execution coverage for every existing repository example.
- [x] Add differential compatibility tests for implemented legacy constructs: arithmetic, functions, if/while, typed/safe execution, modules, private access, comments/tracing, sleep, throw, and sandboxed file I/O.
- [x] Port numeric range `boundTo [minimum, maximum]`; reject the unused target-scope form with a migration diagnostic.
- [x] Deprecate legacy split conditional aliases (`Please If`, `Please Else`, `Please End`) with a migration diagnostic pointing to the standardized keywords.
- [ ] Establish v0.0.1 execution benchmarks for representative scripts.
- [ ] Compare AST execution against the legacy runtime on identical workloads.
- [ ] Profile representative workloads before optimizing; prioritize scope lookup, dispatch, and allocation only when measurements justify it.
- [ ] Add safe compiled-program caching where source and permissions are accounted for.
- [ ] Add execution-time, recursion, nesting, and memory limits.
- [x] Add filename, line, and column information to AST runtime errors.
- [ ] Remove `polite_runner.py` and the legacy execution engine only after feature parity, compatibility acceptance, CLI migration, and migration tests pass.

## Language features
- [x] Define collection/list syntax and operations: list/object literals, indexing, indexed assignment, and collection built-ins.
- [x] Define function defaults and optional arguments for typed and dynamic parameters, with trailing optional parameters only.
- [x] Review string escaping and multiline strings for compatibility: define single-line and triple-quoted forms, supported escapes, and source-aware diagnostics; cover them with lexer tests.
- [x] Define and test a stable API registration contract: validate registry shape, names, callables, duplicate handling, and atomic registration across API modules.

## Addons
- [x] Define addon metadata and API-version compatibility requirements.
- [x] Add an explicit Python addon loader with duplicate-name checks and registration rollback.
- [x] Add native PoliteScript `.polite` addons that share the main runtime context, with rollback on load failure.
- [x] Add repeatable CLI `--addon PATH` loading before script execution.
- [x] Add a reference addon and addon-loader regression tests.
- [ ] Define addon distribution, dependency, and discovery conventions.
- [ ] Add addon namespace conventions and lifecycle hooks if real addons need them.

## Types, safety, and permissions
- [ ] Test ShouldInt, ShouldString, ShouldFloat, and ShouldDynamic guards.
- [x] Deprecate the unused BoundRule.target_scope form; AST supports numeric range bounds.
- [ ] Make PleaseExecute* and PleaseSafeExecute* conversion rules consistent and documented.
- [x] Enforce sandbox boundaries for module imports as well as file I/O.
- [x] Test circular imports, path caching, module aliases, and private access.
- [ ] Clarify allow_shell: implement a restricted API only if intended, otherwise remove the unused permission.
- [x] Test filesystem access is denied unless --allow-fs is enabled.
- [ ] Review symlink and path traversal behavior.

## Built-in APIs
- [x] Document every builtin registered by the api modules; verify API reference coverage against the runtime registry.
- [x] Add PleaseJSON parse/serialize helpers with useful errors; cover invalid input, strict JSON constants, Unicode, unsupported values, circular references, and non-finite numbers.
- [ ] Add list helpers and typed-list behavior, including the proposed PleaseList ShouldInt.

## Documentation and release
- [x] Add syntax and builtin API references, including every currently registered API-module builtin.
- [x] Document installation and supported Python versions.
- [x] Add CI for tests and syntax checks.
- [x] Document installation and supported Python versions (Python 3.10+; CI-tested on 3.10, 3.11, and 3.12).
- [x] Add CI for tests and syntax checks (GitHub Actions matrix, compileall, and unittest).
- [ ] Add contribution guide.
- [ ] Define versioning and compatibility policy.
- [ ] Review expression evaluation, filesystem access, and module loading for security.
- [x] Add an end-to-end acceptance suite.
