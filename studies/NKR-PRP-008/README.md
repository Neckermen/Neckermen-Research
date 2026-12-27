<!-- head -->
[Archive](../../README.md) / NKR-PRP-008 / [Português](README.pt-BR.md)

# No compressor shortens everything

**Can a perfect compressor shrink any file?**

No. At most 0.4% of the files of a given size can lose even one byte.

Proved. Known result, rederived or explained here. Recorded on 26 December 2026.
<!-- /head -->

## Summary
There are fewer short files than long ones. A lossless compressor cannot give two files the same output, so most files have no shorter output left to take. This holds for every present and future compressor, BSL5 included.

## Problem
How many files can a lossless compressor shrink, and by how much?

## Foundation
Lossless means that the output determines the input. Two different inputs therefore need two different outputs. The question becomes one of counting: how many short outputs exist?

## Proof
**Whole bytes.** There are 256ⁿ files of n bytes. The outputs with at most n − k bytes number 1 + 256 + … + 256ⁿ⁻ᵏ, which is less than (256/255) · 256ⁿ⁻ᵏ. So less than (256/255)/256ᵏ of the files can lose k bytes or more. ∎

<!-- formula: share -->
<details>
<summary>Understand this formula: <code>(256/255)/256ᵏ</code></summary>

**In words.** Less than this share of the files can lose k bytes or more.

| Part | Basic | Technical |
|:--|:--|:--|
| `(256/255)` Small excess | A number just above 1. It accounts for all the even shorter outputs. | Limit of the geometric series 1 + 1/256 + 1/256² + … |
| `/` Divided by | Split the number before it by the number after it. | Division. The divisor cannot be zero. |
| `256ᵏ` 256 to the power k | Each byte saved divides the number of possible outputs by 256. k is how many bytes were saved. | Ratio between the number of files of n bytes and of n − k bytes. |

**With numbers.** With k = 1: (256/255)/256 = 1/255, about 0.392% of the files.

</details>
<!-- /formula -->

**On average.** Hand out the shortest outputs first, which is the best any code can do. For all files of n bits, the average output then has n − 2 + (n + 2)/2ⁿ bits. Even the perfect compressor saves less than two bits per file, on average. ∎

## Results
| Bytes saved | Largest possible share of files |
|:--|--:|
| 1 or more | 0.392% |
| 2 or more | 0.00153% |
| 3 or more | 0.00000598% |

We tried zlib, bzip2 and XZ on a thousand random 4,096-byte files. None got smaller.

## Limits
The count treats all files of one size as equally likely. The files people keep are not: they have repetition, order and meaning. Compressors live on that difference. The result says nothing about how small a particular file can get.

## Open questions
- How can the share of compressible files be estimated for one specific kind of data, before choosing a compressor?

## References
- [Shannon (1948). A Mathematical Theory of Communication](https://doi.org/10.1002/j.1538-7305.1948.tb01338.x)
- [Mahoney. Data Compression Explained, on the counting argument](https://mattmahoney.net/dc/dce.html)

<!-- foot -->
## Run the check

This program recomputes the numbers quoted here. [verify.py](verify.py), [saved results](results.json).

```bash
python studies/NKR-PRP-008/verify.py
```
<!-- /foot -->
