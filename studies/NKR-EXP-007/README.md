<!-- head -->
[Archive](../../README.md) / NKR-EXP-007 / [Português](README.pt-BR.md)

# BSL5: learning while reading

**Is predicting every bit better than choosing the best transform?**

In size, yes: 22.5% below XZ on 86 files never opened before. In exchange, it extracts tens of times more slowly.

Measured. Original measurements of known techniques. Recorded on 25 December 2026.

<picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/figures/NKR-EXP-007-en-dark.svg"><img src="../../assets/figures/NKR-EXP-007-en-light.svg" alt="86 files never opened before"></picture>
<!-- /head -->

## Summary
BSL2 and BSL3 choose one transform per block and hand the result to an existing compressor. BSL5 predicts every bit from what it has already read and stores only the surprise. It also opens ZIP, PNG and JPEG from the inside and rebuilds them exactly. In three proofs with files never opened during development, it came out 22.5%, 54.4% and 42.8% smaller than XZ. The price is time: the reader repeats every calculation the writer made.

## Problem
Does a model that learns while it reads beat choosing the best transform for each block? What does it cost in time and memory?

## Foundation
Each context is a question about the past, such as "what were the last two bytes?" or "what was in the pixel above?". Each one gives a guess about the next bit. A weighted sum joins the guesses, and the weights correct themselves after every bit from the error made. The reader does the same arithmetic and reaches the same weights, so they are not stored. The idea is known as context mixing. Here the lists of contexts were fixed on development files, before the proofs, in seven programs that are part of the reader.

A file that is already compressed looks like noise. BSL5 therefore undoes deflate compression and the Huffman code of JPEG files, stores the decisions it cannot predict, and rebuilds the original bytes.

## Evidence
The rules for choosing files and the code were fixed beforehand, and each proof was opened only once. Sizes in bytes, with the `padrao` (standard) profile:

| Proof | Files | Original | XZ, preset 9e | BSL4 | BSL5 | Against XZ |
|:--|--:|--:|--:|--:|--:|--:|
| Loose files | 86 | 10,542,757 | 2,884,556 | 2,854,477 | **2,236,278** | −22.5% |
| Folders and packages | 28 | 29,909,431 | 10,488,204 | 10,082,411 | **4,784,748** | −54.4% |
| Programs and sound folders | 20 | 8,725,794 | 3,835,624 | 3,420,198 | **2,195,794** | −42.8% |

Every file was recovered byte for byte.

## Results
BSL5 was the smallest on 131 of the 134 files, against twelve settings of other methods and versions. It lost by 19 and 3 bytes on two files already compressed in formats it does not open, and by 13.7% on a folder of sounds. That last loss came from a defect, fixed after the proof.

The first row is the closest to an ordinary file. The others hold many ZIP and PNG streams, which the other methods do not open. Without opening streams, the packages grow by 81.2% and the loose files by 26.6%.

On six varied files, with 8 threads, the `padrao` profile extracted at 1.6 MB/s and `leve` (light) at 3.3 MB/s. XZ extracted at 59 MB/s.

## Limits
The files come from programs installed on a single machine, not from a standard corpus. The fix made after the third proof was measured only on the files that exposed the defect. Large files need 1.2 to 2 GB of memory. The included library is for 64-bit Windows. On Linux it must be built, and there all 38 tests pass. The format is experimental and the decoder has not had a security review. Each file carries only 16 bytes of the SHA-256 of the original, enough to reveal damage and not to authenticate. The verification program redoes the arithmetic from the measured sizes without repeating the compression, because the files are not redistributed.

## Open questions
- Does the same inversion work for Brotli and Zstandard?

## References
- [NKR-EXP-008: comparison with PAQ, cmix and specialised tools](../NKR-EXP-008/README.md)
- [Full report, with usage, tables and what did not work](../../compression/BSL5_RESEARCH.md)
- [Measurements for each file](../../compression/bsl5_results.json), [code](../../compression/bsl5.py) and [tests](../../compression/test_bsl5.py)
- [NKR-PRP-009: why learning while reading costs little](../NKR-PRP-009/README.md)
- [M. Mahoney. Data Compression Explained, on context mixing](https://mattmahoney.net/dc/dce.html)
- [RFC 1951 (1996). DEFLATE Compressed Data Format](https://www.rfc-editor.org/rfc/rfc1951.html)
- [D. R. Horn and others (2017). Lepton, on recompressing JPEG](https://arxiv.org/abs/1704.06192)

<!-- foot -->
## Run the check

This program recomputes the numbers quoted here. [verify.py](verify.py), [saved results](results.json).

```bash
python studies/NKR-EXP-007/verify.py
```
<!-- /foot -->
