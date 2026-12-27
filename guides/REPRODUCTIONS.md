[Archive](../README.md) · [Português](REPRODUCTIONS.pt-BR.md)

# Reproductions

Every program that recalculates the numbers of a study was run again in separate environments. Here is what matched and what did not.

## Results
<!-- table -->
| Environment | Python | NumPy | zlib | Programs | Same numbers | Divergent |
|:--|:--|:--|:--|--:|--:|:--|
| Linux, clean environment | 3.12.3 | 1.26.4 | 1.3.1.zlib-ng | 14 | 14 | 0 |
| Linux, clean environment | 3.12.3 | 2.5.3 | 1.3.1.zlib-ng | 14 | 14 | 0 |
| Linux, clean environment | 3.13.18 | 2.5.3 | 1.3.1.zlib-ng | 14 | 14 | 0 |
| Linux, clean environment | 3.14.6 | 2.5.5 | 1.3.2 | 14 | 13 | EXP-005: same as the other saved version |
| GitHub, Ubuntu | 3.12.16 | 2.5.3 | 1.3 | 19 | 18 | EXP-005: same as the other saved version |
| GitHub, macOS | 3.13.17 | 2.5.3 | 1.2.12 | 19 | 17 | EXP-004: same as the other saved version, EXP-005: same as the other saved version |
| GitHub, Ubuntu | 3.14.10 | 2.5.3 | 1.3 | 19 | 18 | EXP-005: same as the other saved version |
<!-- /table -->

The first four rows cover the fourteen programs published up to 25 December 2026. The rows from GitHub cover all nineteen of today, on 27 December. The row with Python 3.13 uses the same versions as the original results, so it only shows that the program is repeatable.

## The divergences
**[NKR-EXP-005](../studies/NKR-EXP-005/README.md) gives other sizes with another zlib.** Some Python builds carry the classic zlib and others carry zlib-ng. Both write valid files, but they search for repetitions in different ways, so the sizes change:

| Case with eight sensors, in bytes | zlib-ng 1.3.1 | zlib 1.3.2 |
|:--|--:|--:|
| Untouched | 57,230.5 | 52,000 |
| Difference, 8 back | 15,684 | 15,753.5 |
| Reduction | 72.6% | 69.7% |

The conclusion is the same in both: only multiples of eight help, and eight is the best. The study now quotes both numbers, and both results are saved. This library comes inside Python and cannot be fixed by a requirements file.

**[NKR-EXP-004](../studies/NKR-EXP-004/README.md) changes a little with another Zstandard.** GitHub's macOS machine gave a different size, and we traced it to the library. With version 1.5.5 the failed case takes 57,260 bytes. With 1.5.7 it takes 57,213, or 0.08% less. The same single position fails in both.

## What these runs show
They were made by the same team that maintains the archive, in clean environments and, in the automatic checks, on GitHub's machines. They confirm that the numbers do not depend on one computer. They do not replace a review by someone else.

## Run it yourself
```bash
python -m pip install --require-hashes -r compression/requirements.txt
python tools/reproduce.py
```

The comparison ignores only the names of the versions. NKR-EXP-004 also needs the libzstd library, which comes from the system. Tell us what you got in a [replication report](https://github.com/Neckermen/Neckermen-Research/issues/new/choose).
