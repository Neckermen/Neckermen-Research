"""NKR-PRP-001: what single and pairwise tests can and cannot see."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _check import save

from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import factorial


def shapley(n, v):
    s = [F(0)] * n
    for order in permutations(range(n)):
        seen = frozenset()
        for i in order:
            s[i] += v(seen | {i}) - v(seen)
            seen |= {i}
    return [str(x / factorial(n)) for x in s]


def moebius(n, v):
    subsets = [frozenset(c) for k in range(n + 1) for c in combinations(range(n), k)]
    return {tuple(sorted(S)): sum((-1) ** (len(S) - len(T)) * v(T) for T in subsets if T <= S) for S in subsets}


both = lambda S: int(len(S) == 2)
either = lambda S: int(len(S) >= 1)
pair = {name: {"shapley": shapley(2, v), "interaction": v({0, 1}) - v({0}) - v({1}) + v(set())}
        for name, v in (("both_required", both), ("either_enough", either))}

# Three operations on integers. Words of 1 to 3 steps, repetition allowed.
OPS = {"double": lambda x: 2 * x, "abs": abs, "successor": lambda x: x + 1}
GRID = range(-3, 4)


def solutions(names, goal):
    found = []
    for k in range(1, 4):
        for w in product(names, repeat=k):
            def run(x):
                for o in w:
                    x = OPS[o](x)
                return x
            if all(run(x) == goal(x) for x in GRID):
                found.append(" > ".join(w))
    return found


names = list(OPS)
v3 = lambda S: int(bool(solutions([names[i] for i in sorted(S)], lambda x: 2 * abs(x) + 1)))
m = moebius(3, v3)
subsets = {"+".join(c): len(solutions(c, lambda x: 2 * abs(x) + 1)) for k in (1, 2, 3) for c in combinations(names, k)}

# Parity of n bits: every proper subset of the bits leaves the parity exactly balanced.
for n in range(2, 9):
    rows = list(product((0, 1), repeat=n))
    for S in (c for k in range(n) for c in combinations(range(n), k)):
        tally = {}
        for r in rows:
            tally.setdefault(tuple(r[i] for i in S), [0, 0])[sum(r) % 2] += 1
        assert all(a == b for a, b in tally.values())

assert pair["both_required"]["shapley"] == pair["either_enough"]["shapley"] == ["1/2", "1/2"]
assert [k for k, x in m.items() if x] == [(0, 1, 2)]
save(__file__, {"two_components": pair, "solutions_by_subset": subsets,
                "solutions": solutions(names, lambda x: 2 * abs(x) + 1),
                "nonzero_interaction_orders": [len(k) for k, x in m.items() if x],
                "parity_checked_up_to_bits": 8})
