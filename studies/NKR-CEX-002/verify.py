"""NKR-CEX-002: which running totals can answer a range query."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _check import save

import random
from itertools import product
from math import gcd
from operator import add, mul, or_, xor


def answers_everything(op, values):
    """True if (before, before.op(x)) always determines x inside this finite set."""
    seen = {}
    for a, x in product(values, repeat=2):
        if seen.setdefault((a, op(a, x)), x) != x:
            return False
    return True


V = range(0, 13)
words = ["".join(w) for n in range(0, 4) for w in product("ab", repeat=n)]
table = {"sum": answers_everything(add, V), "xor": answers_everything(xor, V),
         "product, no zero": answers_everything(mul, range(1, 13)), "product with zero": answers_everything(mul, V),
         "text joining": answers_everything(add, words), "minimum": answers_everything(min, V),
         "maximum": answers_everything(max, V), "gcd": answers_everything(gcd, V), "bitwise or": answers_everything(or_, V)}

rng = random.Random(20261224)
cost = {}
for n in (12, 48, 192, 768):
    direct = []
    x = [rng.randrange(-9, 10) for _ in range(n)]
    p = [0]
    for v in x:
        p.append(p[-1] + v)
    for _ in range(n):
        i, j = sorted((rng.randrange(n), rng.randrange(n)))
        assert sum(x[i:j + 1]) == p[j + 1] - p[i]
        direct.append(j - i)
    cost[n] = {"queries": n, "direct_additions": sum(direct), "running_total_operations": 2 * n}
A, B = [1, 8], [1, 3]
save(__file__, {"answers_every_range": table, "cost": cost,
                "minimum_counterexample": {"lists": [A, B], "running_minima": [[1, 1], [1, 1]], "minimum_of_second_item": [8, 3]}})
