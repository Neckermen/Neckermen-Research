"""NKR-PRP-002: sums and products of positive integers reach exactly the sums."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _check import save

from itertools import combinations
from functools import reduce
from math import gcd

LIMIT = 200


def by_sums(seeds):
    ok = [False] * (LIMIT + 1)
    for n in range(1, LIMIT + 1):
        ok[n] = n in seeds or any(n > s and ok[n - s] for s in seeds)
    return {n for n in range(1, LIMIT + 1) if ok[n]}


def by_sums_and_products(seeds):
    # Independent fixed point: combine every reached pair with + and *.
    got, new = set(seeds), set(seeds)
    while new:
        add = {z for a in new for b in got for z in (a + b, a * b) if z <= LIMIT}
        new = add - got
        got |= new
    return got


checked = 0
for k in (1, 2, 3):
    for seeds in combinations(range(1, 16), k):
        a, b = by_sums(seeds), by_sums_and_products(seeds)
        assert a == b, seeds
        g = reduce(gcd, seeds)
        assert all(n % g == 0 for n in a)
        checked += 1

gaps = lambda s: [n for n in range(1, LIMIT + 1) if n not in by_sums(s)]
assert gaps((3, 5)) == [1, 2, 4, 7]
save(__file__, {"seed_sets_checked": checked, "limit": LIMIT,
                "gaps_3_5": gaps((3, 5)), "gaps_6_10_15": gaps((6, 10, 15)),
                "seven_from_2_4_6": 7 in by_sums((2, 4, 6))})
