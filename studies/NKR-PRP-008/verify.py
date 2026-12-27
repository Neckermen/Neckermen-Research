"""NKR-PRP-008: counting argument against a compressor that shortens every file."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _check import save

import bz2, lzma, random, zlib
from fractions import Fraction as F


def best_lengths(n):
    """The best possible code for all n-bit files hands out the shortest outputs first, starting with the empty one."""
    return [(i + 1).bit_length() - 1 for i in range(1 << n)]


average = {}
for n in range(1, 17):
    size = best_lengths(n)
    assert sum(size) == (n - 2) * 2 ** n + n + 2
    for k in range(1, n + 1):
        share = F(sum(s <= n - k for s in size), 1 << n)
        assert share == F(2 ** (n - k + 1) - 1, 2 ** n) < F(2, 2 ** k)
    if n in (8, 16):
        average[n] = round(n - sum(size) / 2 ** n, 4)

# Whole bytes: outputs at least k bytes shorter than n are at most (256^(n-k+1) - 1) / 255.
percent = {k: float(f"{100 * 256 / 255 / 256 ** k:.3g}") for k in (1, 2, 3)}

r = random.Random(20261226)
noise = [r.randbytes(4096) for _ in range(1000)]
tools = {"zlib 9": lambda b: zlib.compress(b, 9), "bzip2 9": bz2.compress, "xz 9": lambda b: lzma.compress(b, preset=9)}
shrunk = {name: sum(len(f(b)) < len(b) for b in noise) for name, f in tools.items()}
pairs = {name: sum(len(f(bytes(divmod(i, 256)))) < 2 for i in range(0, 65536, 257 if "xz" in name else 1)) for name, f in tools.items()}
assert not any(shrunk.values()) and not any(pairs.values())
save(__file__, {"average_bits_saved_by_the_best_code": average, "at_most_this_percent_shrinks_by_k_bytes": percent,
                "random_files_4096_bytes": 1000, "random_files_that_shrank": shrunk})
