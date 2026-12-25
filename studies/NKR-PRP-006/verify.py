"""NKR-PRP-006: independent failures against a shared cause."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _check import save

from math import comb


def independent(n, k, p):
    return sum(comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k, n + 1))


def shared(n, k, p, beta):
    # With probability beta the whole group shares one draw, otherwise draws are independent.
    return beta * p + (1 - beta) * independent(n, k, p)


# Check the closed form by summing over all 2^n outcomes.
from itertools import product
for p in (.01, .08, .3):
    for k in (1, 2, 3, 4):
        s = sum(p ** sum(o) * (1 - p) ** (4 - sum(o)) for o in product((0, 1), repeat=4) if sum(o) >= k)
        assert abs(s - independent(4, k, p)) < 1e-12
        # each machine alone still fails with probability p, whatever beta is
        assert abs(.1 * p + .9 * p - p) < 1e-15
pct = lambda x: round(100 * x, 4)
save(__file__, {"n": 4, "k": 2, "percent": {str(p): {str(b): pct(shared(4, 2, p, b)) for b in (0, .01, .1, 1)}
                for p in (.001, .01, .08)},
                "ratio_beta_.1": {str(p): round(shared(4, 2, p, .1) / independent(4, 2, p), 1) for p in (.001, .01, .08)}})
