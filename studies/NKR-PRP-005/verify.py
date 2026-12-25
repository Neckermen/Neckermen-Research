"""NKR-PRP-005: subtractive and division-based Euclid, counted."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _check import save

from math import gcd, log, pi


def quotients(a, b):
    q = []
    while b:
        q.append(a // b)
        a, b = b, a % b
    return q


def subtractive(a, b):
    n = 0
    while a and b:
        if a >= b:
            a -= b
        else:
            b -= a
        n += 1
    return n, a or b


for a in range(1, 301):
    for b in range(1, 301):
        n, g = subtractive(a, b)
        assert g == gcd(a, b) and n == sum(quotients(a, b))

means = {}
for n in (10, 30, 100, 300, 1000, 3000, 10000, 30000):
    s = d = 0
    for m in range(1, n + 1):
        q = quotients(n, m)
        s += sum(q)
        d += len(q)
    means[n] = {"subtractions": round(s / n, 2), "divisions": round(d / n, 2),
                "leading_term_subtractions": round(6 / pi**2 * log(n) ** 2, 2),
                "leading_term_divisions": round(12 * log(2) / pi**2 * log(n), 2)}
fa, fb = 1, 1
while fb < 10**6:
    fa, fb = fb, fa + fb
save(__file__, {"pairs_checked": 300 * 300, "means": means,
                "fibonacci": {"a": fb, "b": fa, "subtractions": sum(quotients(fb, fa)), "divisions": len(quotients(fb, fa))},
                "lopsided": {"a": 10**6, "b": 1, "subtractions": 10**6, "divisions": 1}})
