<!-- head -->
[Archive](../../README.md) / NKR-EXP-003 / [Português](README.pt-BR.md)

# BSL3: differences of differences

**Did larger blocks make every file smaller?**

No. The total fell 4.91% against BSL2, but a PNG grew by 49 bytes.

Measured. Original measurements of known techniques. Recorded on 24 December 2026.

<picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/figures/NKR-EXP-003-en-dark.svg"><img src="../../assets/figures/NKR-EXP-003-en-light.svg" alt="Eleven real files"></picture>
<!-- /head -->

## Summary
BSL3 looks at larger blocks than BSL2, 1 MiB at a time, and can take differences of differences. On eleven real files it used 4.91% fewer bytes than BSL2. XZ was still the smallest overall, and on a PNG image BSL3 came out 49 bytes larger than BSL2.

## Problem
Do larger blocks and higher-order differences improve on BSL2 without reading the whole file into memory?

## Foundation
Taking differences between neighbouring words is reversible in modular arithmetic, because running sums undo it. Doing it twice or three times is reversible too, and it flattens sequences that follow a polynomial. BSL3 has 30 transforms. To save time it ranks them on one 8 KiB sample from the middle of the block and fully tests only four.

## Evidence
Total size over eleven real files:

| Method | Bytes |
|:--|--:|
| **XZ, preset 6** | **4,894,416** |
| BSL3 | 5,430,095 |
| BSL2 | 5,710,622 |
| Zstandard, level 9 | 5,963,088 |
| Zstandard, level 3 | 6,375,114 |

## Results
BSL3 saved 280,527 bytes against BSL2 and finished 10.95% above XZ. On a synthetic quadratic sequence of 1 MiB it needed 100 bytes, against 4,724 for BSL2. That sequence matches one of its transforms by design and predicts nothing about real files.

## Limits
Eleven convenient files. BSL3 is slower than plain Zstandard. The ranking on one central sample can choose badly, which [NKR-EXP-004](../NKR-EXP-004/README.md) shows. The decoder has not had a security review.

## Open questions
- How do the results change on a standard corpus, with equal integrity checks for every method?

## References
- [Full report, with every file and hash](../../compression/BSL3_RESEARCH.md)
- [Code](../../compression/bsl3.py) and [benchmark](../../compression/bench_bsl3.py)
