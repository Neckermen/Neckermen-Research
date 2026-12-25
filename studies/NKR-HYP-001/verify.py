"""NKR-HYP-001: the two worked examples, checked exactly."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _check import save

from fractions import Fraction as F
from math import log2

X = range(4)
A = lambda x: (x + 1) % 4
B = lambda x: (x - 1) % 4
acc = lambda f: F(sum(f(x) == x for x in X), 4)
base = F(1, 4)


def mi(pairs):
    n = len(pairs)
    p = lambda k: sum(k(q) for q in pairs) / n
    s = 0
    for a, z in set(pairs):
        j = p(lambda q: q == (a, z))
        s += j * log2(j / (p(lambda q: q[0] == a) * p(lambda q: q[1] == z)))
    return s


bits = [(x, y, x ^ y) for x in (0, 1) for y in (0, 1)]
out = {
    "utility_A": str(acc(A) - base), "utility_B": str(acc(B) - base),
    "utility_B_after_A": str(acc(lambda x: B(A(x))) - base),
    "information_X": mi([(x, z) for x, y, z in bits]),
    "information_Y": mi([(y, z) for x, y, z in bits]),
    "information_XY": mi([((x, y), z) for x, y, z in bits]),
}
assert (out["utility_A"], out["utility_B"], out["utility_B_after_A"]) == ("-1/4", "-1/4", "3/4")
assert (out["information_X"], out["information_Y"], out["information_XY"]) == (0, 0, 1)
save(__file__, out)
