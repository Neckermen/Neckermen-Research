"""NKR-CEX-001: perfect on every test, wrong as a rule."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _check import save

from itertools import product
from math import ceil, comb, log


def regions(n):  # chords between n points on a circle, general position
    return comb(n, 4) + comb(n, 2) + 1


circle = [regions(n) for n in range(1, 9)]
powers = [2 ** (n - 1) for n in range(1, 9)]
assert circle[:5] == powers[:5] and circle[5] != powers[5]


def total(x):
    return sum(map(abs, x))


def capped(x):  # caps at 16, only when signs are mixed
    s = total(x)
    return min(s, 16) if min(x) < 0 < max(x) else s


small = [x for n in range(1, 5) for x in product((-1, 0, 1, 2), repeat=n)]
queries = [x[i:j] for x in small for i in range(len(x)) for j in range(i + 1, len(x) + 1)]
extremes = [(50,) * 64, (-50,) * 64]
assert all(total(x) == capped(x) for x in queries + extremes)
bound = lambda n: 1 - .05 ** (1 / n)
save(__file__, {"circle": circle, "powers_of_two": powers,
                "cap_rule": {"passed": len(queries) + len(extremes), "counterexample": [-9, 9], "true": total((-9, 9)), "rule": capped((-9, 9))},
                "upper_bound_95_after_zero_failures_percent": {n: round(100 * bound(n), 2) for n in (1, 3, 12, 30, 100, 299, 1000)},
                "tests_needed_for_1_percent": ceil(log(.05) / log(.99)),
                "chance_12_random_lengths_1_to_64_hit_length_23_percent": round(100 * (1 - (63 / 64) ** 12), 1)})
