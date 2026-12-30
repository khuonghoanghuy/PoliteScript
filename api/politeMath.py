from .registration import register_builtins

import math
import random


def _div(a, b):
    if b == 0:
        raise ZeroDivisionError("PoliteLang Math: division by zero")
    return a / b


def _clamp(x, lo, hi):
    if lo > hi:
        lo, hi = hi, lo
    return max(lo, min(hi, x))


def register(api) -> None:
    register_builtins(api, {
        "Add": lambda a, b: a + b,
        "Sub": lambda a, b: a - b,
        "Mul": lambda a, b: a * b,
        "Div": _div,
        "Mod": lambda a, b: a % b,
        "Pow": lambda a, b: a ** b,
        "Abs": lambda x: abs(x),
        "Floor": lambda x: math.floor(x),
        "Ceil": lambda x: math.ceil(x),
        "Round": lambda x, d=0: round(x, int(d)),
        "Sign": lambda x: (x > 0) - (x < 0),
        "Min": lambda a, b: min(a, b),
        "Max": lambda a, b: max(a, b),
        "Clamp": _clamp,
        "Lerp": lambda a, b, t: a + (b - a) * t,
        "RandInt": lambda a, b: random.randint(int(a), int(b)),
        "RandFloat": lambda: random.random(),
        "Pi": lambda: math.pi,
        "E": lambda: math.e,
    }, __name__)
