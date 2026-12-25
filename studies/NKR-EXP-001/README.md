<!-- head -->
[Archive](../../README.md) / NKR-EXP-001 / [Português](README.pt-BR.md)

# BSL2: one file, 24 disguises

**Can rearranging bytes help a general compressor?**

Yes against Zstandard, by 11.85%. No against XZ or, for audio, FLAC.

Measured. Original measurements of known techniques. Recorded on 24 December 2026.

<picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/figures/NKR-EXP-001-en-dark.svg"><img src="../../assets/figures/NKR-EXP-001-en-light.svg" alt="Eight real files"></picture>
<!-- /head -->

## Summary
BSL2 rearranges the bytes of a file in 24 reversible ways, compresses each version, and keeps the smallest. On eight real files it beat the general-purpose compressor it is built on by 11.85%. It lost to XZ by 14.87%, and on the two audio recordings FLAC did much better.

## Problem
Can the same bytes, seen through different arithmetic relationships, reveal patterns that a general compressor misses, with the original always restored exactly?

## Foundation
The file is cut into blocks of 65,536 bytes. Each block is tried with 24 reversible transforms: grouping bits or bytes by position, XOR with the previous word, differences between neighbours, and combinations of these. Every version goes through Zstandard at level 3 and the smallest is kept, or the raw block if nothing helps. All headers are counted.

## Evidence
Total size of eight real files, 17,282,049 bytes in all:

| Method | Bytes |
|:--|--:|
| XZ, preset 6 | 4,338,632 |
| **BSL2** | **4,983,832** |
| Zstandard, level 9 | 5,278,203 |
| Zstandard, level 3 | 5,654,046 |
| Zstandard, level 3, same blocks | 5,896,140 |

## Results
The gain came mostly from two audio recordings, where taking differences between neighbouring samples works well. On a CSV, a Python source file and a PDF, no transform helped and BSL2 stored exactly what the block baseline stored.

## Limits
The eight files are a small and convenient sample. FLAC produced 645,287 and 87,348 bytes on the two recordings, against 920,279 and 163,630 for BSL2. Timings were single observations. The decoder is a research prototype for trusted files.

## Open questions
- Do the gains hold on a standard collection of files chosen by someone else?

## References
- [Full report, with every file and hash](../../compression/BSL2_RESEARCH.md)
- [Measurements](../../compression/results.json) and [code](../../compression/bsl_v2.py)
- [Masui et al. (2015). A compression scheme for radio data in high performance computing](https://doi.org/10.1016/j.ascom.2015.07.002)
