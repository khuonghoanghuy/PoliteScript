# Polite frontend and interpreter

The package exposes a lexer, parser, AST node model, and an experimental
AST tree-walking interpreter.

```python
from polite.interpreter import run_ast

output = run_ast("""
PleaseLet answer = (6 * 7)
PleasePrint answer
""")
print("\\n".join(output))
```

The interpreter evaluates AST nodes directly. It does not reparse expression
strings during execution. The current AST grammar supports variable declaration
and assignment, print, return, if/else, while, break/continue, arithmetic and
comparison expressions, named builtin calls, and the APIs registered by
`api.load_all_apis()`.

The interpreter is an opt-in engine while language/runtime parity is built.
The legacy runner remains the compatibility path for syntax not yet represented
in the AST, including user-defined functions, typed execution statements,
module loading, comments/tracing, and private declarations. Do not use this
experimental interpreter as a drop-in replacement for every existing example
yet.
