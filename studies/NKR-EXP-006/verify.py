"""NKR-EXP-006: shortest addition chains, by exhaustive search."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _check import save

from statistics import mean

LIMIT = 256
KNOWN = [0, 1, 2, 2, 3, 3, 4, 3, 4, 4, 5, 4, 5, 5, 5, 4, 5, 5, 6, 5]  # OEIS A003313, n = 1..20


def search(chain, targets, left):
    top = chain[-1]
    missing = [t for t in targets if t not in chain]
    if not missing:
        return list(chain)
    if len(missing) > left or top << left < missing[-1] or missing[0] < top:
        return None
    seen = set()
    for i in range(len(chain) - 1, -1, -1):
        for j in range(i, -1, -1):
            s = chain[i] + chain[j]
            if s <= top:
                break
            if s > missing[0] or s in seen:
                continue
            seen.add(s)
            chain.append(s)
            found = search(chain, targets, left - 1)
            chain.pop()
            if found:
                return found
    return None


def shortest(*targets):
    targets = sorted(set(targets))
    n = max(targets[-1].bit_length() - 1, 0)
    while True:
        found = search([1], targets, n)
        if found:
            return found
        n += 1


binary = lambda n: n.bit_length() - 1 + bin(n).count("1") - 1
best = {n: len(shortest(n)) - 1 for n in range(1, LIMIT + 1)}
assert [best[n] for n in range(1, 21)] == KNOWN
gap = {n: binary(n) - best[n] for n in best}
assert min(gap.values()) >= 0
count = {g: sum(x == g for x in gap.values()) for g in sorted(set(gap.values()))}

apart, joint = [], []
P = 40
for a in range(2, P + 1):
    for b in range(a + 1, P + 1):
        apart.append(best[a] + best[b])
        joint.append(len(shortest(a, b)) - 1)
        assert max(best[a], best[b]) <= joint[-1] <= apart[-1]
save(__file__, {"limit": LIMIT, "numbers_by_extra_steps": count, "first_with_extra_steps": min(n for n in gap if gap[n]),
                "chain_15": shortest(15), "binary_15": binary(15), "worst": {"extra": max(gap.values()), "numbers": [n for n in gap if gap[n] == max(gap.values())]},
                "mean_steps": {"binary": round(mean(map(binary, best)), 3), "shortest": round(mean(best.values()), 3)},
                "pairs": {"limit": P, "count": len(joint), "mean_apart": round(mean(apart), 3), "mean_joint": round(mean(joint), 3)},
                "example_pair_23_31": {"apart": best[23] + best[31], "chain": shortest(23, 31)},
                "best": best, "binary": {n: binary(n) for n in best}})
