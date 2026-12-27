"""Small repeatable benchmark for AST execution (not a cross-runtime claim)."""
from time import perf_counter

from polite.interpreter import run_ast

SOURCE = """PleaseLet total = 0
PleaseLet i = 0
PleaseWhile i < 100 then:
PleaseSet total = total + i * 2
PleaseSet i = i + 1
PleaseEnd
PleasePrint total
"""

WARMUP = 100
RUNS = 2_000

for _ in range(WARMUP):
    run_ast(SOURCE)

start = perf_counter()
for _ in range(RUNS):
    run_ast(SOURCE)
elapsed = perf_counter() - start
print(f"AST interpreter: {RUNS} runs in {elapsed:.4f}s ({elapsed / RUNS * 1000:.3f} ms/run)")
