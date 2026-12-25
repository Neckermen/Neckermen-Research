"""NKR-PRP-004: jumping n steps ahead in a two-state chain."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _check import save

from fractions import Fraction as F


def jump(p, q, x, n):
    if p + q == 0:
        return x
    pi = p / (p + q)
    return pi + (1 - p - q) ** n * (x - pi)


def walk(p, q, x, n):
    for _ in range(n):
        x = x * (1 - q) + (1 - x) * p
    return x


grid = [F(i, 6) for i in range(7)]
cases = 0
for p in grid:
    for q in grid:
        for x in (F(0), F(7, 11), F(1)):
            for n in (0, 1, 2, 3, 7, 32):
                assert jump(p, q, x, n) == walk(p, q, x, n)
                cases += 1
swing = [str(jump(F(1), F(1), F(0), n)) for n in range(6)]


def steps_to(p, q, tol):
    n, lam, gap = 0, abs(1 - p - q), 1.0
    while gap > tol:
        gap *= lam
        n += 1
    return n


save(__file__, {"exact_cases": cases, "p1_q1_from_0": swing,
                "steps_until_1_percent": {"p=.03 q=.10": steps_to(.03, .10, .01), "p=.30 q=.40": steps_to(.3, .4, .01)},
                "example_p=.03_q=.10_from_0": {n: round(float(jump(F(3, 100), F(1, 10), F(0), n)), 4) for n in (0, 1, 5, 10, 20, 40)}})
