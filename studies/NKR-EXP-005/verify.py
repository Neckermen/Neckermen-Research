"""NKR-EXP-005: how far back should a byte look?"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _check import save

import random, zlib
from math import log2
from statistics import median

N = 65536


def walk(channels, seed):
    r = random.Random(seed)
    v = [r.randrange(256) for _ in range(channels)]
    out = bytearray()
    while len(out) < N:
        v = [(x + r.choice((-1, 0, 1))) % 256 for x in v]
        out += bytes(v)
    return bytes(out[:N])


def back(x, d):
    return x[:d] + bytes((x[i] - x[i - d]) % 256 for i in range(d, len(x)))


def undo(r, d):
    x = bytearray(r[:d])
    for i in range(d, len(r)):
        x.append((r[i] + x[i - d]) % 256)
    return bytes(x)


def split(x, c):
    return b"".join(x[k::c] for k in range(c))


size = lambda x: len(zlib.compress(x, 6))
seeds = range(10)
eight = [walk(8, s) for s in seeds]
by_distance = {d: median(size(back(x, d)) for x in eight) for d in range(1, 25)}
for x in eight[:2]:
    for d in (1, 5, 8, 24):
        assert undo(back(x, d), d) == x

most = 0
for x in eight:
    a, b = split(back(x, 8), 8), back(split(x, 8), 1)
    most = max(most, sum(p != q for p, q in zip(a, b)))
assert most <= 8
one = [walk(1, s) for s in seeds]
noise = [random.Random(s).randbytes(N) for s in seeds]
# The conclusions must hold with any zlib, even where the sizes differ.
best = min(by_distance, key=by_distance.get)
assert best == 8 and all((by_distance[d] < 0.6 * by_distance[1]) == (d % 8 == 0) for d in by_distance)
row = lambda data: {"untouched": median(map(size, data)), "back_1": median(size(back(x, 1)) for x in data),
                    "back_8": median(size(back(x, 8)) for x in data), "split": median(size(split(x, 8)) for x in data),
                    "split_then_back_1": median(size(back(split(x, 8), 1)) for x in data)}
save(__file__, {"zlib": zlib.ZLIB_RUNTIME_VERSION, "bytes": N, "seeds": 10,
                "floor_bytes_log2_3": round(N * log2(3) / 8), "median_bytes_by_distance": by_distance,
                "eight_channels": row(eight), "one_channel": row(one), "noise": row(noise),
                "most_bytes_that_differ_between_the_two_orders": most})
