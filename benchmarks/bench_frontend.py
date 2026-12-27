"""Run with: python benchmarks/bench_frontend.py"""
from timeit import timeit

from polite import parse, tokenize

SOURCE = "\n".join(
    f"PleaseLet value_{i} = ({i} + 2) * 3 - 1" for i in range(250)
)

if __name__ == "__main__":
    lex_seconds = timeit(lambda: tokenize(SOURCE), number=200)
    parse_seconds = timeit(lambda: parse(SOURCE), number=200)
    print(f"source bytes: {len(SOURCE.encode('utf-8'))}")
    print(f"lex:   {lex_seconds:.6f}s / 200 runs")
    print(f"parse: {parse_seconds:.6f}s / 200 runs")
