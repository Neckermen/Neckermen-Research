<!-- head -->
[Archive](../../README.md) / NKR-EXP-005 / [Português](README.pt-BR.md)

# Which neighbour predicts best?

**With eight interleaved sensors, how far back should you look?**

Eight. It cut the size by about 70%, while one position back made it worse.

Measured. Original measurements of known techniques. Recorded on 24 December 2026.

<picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/figures/NKR-EXP-005-en-dark.svg"><img src="../../assets/figures/NKR-EXP-005-en-light.svg" alt="Compressed size by distance"></picture>
<!-- /head -->

## Summary
Eight sensors take turns writing one byte each. To predict the next byte, should you look at the one just before it? That one belongs to another sensor. The last reading of the same sensor is eight positions back. Looking there cut the compressed size by 72.6% with zlib-ng and by 69.7% with the classic zlib. Looking one position back made it worse than doing nothing.

## Problem
When data from several sources is interleaved, which earlier byte is worth comparing with, and does it matter whether you separate the sources first?

## Foundation
For a distance d, replace each byte by its difference from the byte d positions earlier, modulo 256. The first d bytes stay as they are. Adding the differences back in order restores the original.

Each simulated sensor moves by −1, 0 or +1 with equal chance at every reading. That carries log₂ 3 ≈ 1.585 bits per byte, so on average no lossless method can go below about 12,984 bytes for these 65,536-byte files, apart from tiny fixed costs.

<!-- formula: bits -->
<details>
<summary>Understand this formula: <code>log₂ 3 ≈ 1.585</code></summary>

**In words.** Choosing among three equally likely options takes about 1.585 bits.

| Part | Basic | Technical |
|:--|:--|:--|
| `log₂` Logarithm in base 2 | It asks: 2 raised to what gives this number? It measures information in bits. | For a uniform choice among N options, the entropy is log₂ N bits. |
| `3` Three | The three possible moves of a sensor: −1, 0 and +1. | Number of equally likely outcomes at each reading. |
| `≈` Approximately | Almost the same. The value was rounded. | Approximate equality. Here it only marks rounding. |
| `1.585` Bits per reading | The least each reading can cost, on average. Without compression it costs 8. | Entropy per byte of the simulated source. No lossless method does better on average. |

**With numbers.** 2 raised to 1.585 gives 3.00. For 65,536 readings, 65,536 × 1.585 / 8 is about 12,984 bytes.

</details>
<!-- /formula -->

## Evidence
Median compressed size over ten files, with zlib-ng 1.3.1 at level 6:

| Treatment | Eight sensors | One sensor | Pure noise |
|:--|--:|--:|--:|
| None | 57,230.5 | 28,368 | 65,564 |
| Difference, 1 back | 60,278 | **15,660** | 65,564 |
| Difference, 8 back | **15,684** | 23,374.5 | 65,564 |
| Separate sensors, then 1 back | **15,684** | 31,019 | 65,564 |

## Results
Only multiples of eight help with eight sensors: 15,684 bytes at 8, 21,823 at 16 and 24,961 at 24. Every other distance up to 23 stayed between 59,982 and 60,712.

**Separating first or last is almost the same thing.** Take differences at distance d and then separate the d sources, or separate first and then take differences at distance 1. The two results can differ in at most d − 1 bytes, the ones where a new source begins. Everywhere else both store the difference between consecutive readings of the same source. ∎ In our files the difference was at most 7 bytes, and the median sizes were equal, or 5 bytes apart with the classic zlib.

**The sizes depend on the zlib inside Python.** With the classic zlib 1.3.2, the untouched data takes 52,000 bytes and the difference 8 back takes 15,753.5. The best distance is still eight. We found this when [repeating the study](../../guides/REPRODUCTIONS.md), and [both results](results.zlib-classic.json) are saved.

## Limits
Simulated data, made so that the right distance exists. Real sensors may drop readings, and one lost byte shifts the pattern. The PNG image format has used the same idea since the 1990s, comparing each byte with the one above it. The study measures a known mechanism in a new setting.

## Open questions
- What is the cheapest reliable way to find the distance when nobody tells you the number of sources?

## References
- [PNG specification. Filter algorithms](https://www.w3.org/TR/PNG-Filters.html)
- [Masui et al. (2015). A compression scheme for radio data in high performance computing](https://doi.org/10.1016/j.ascom.2015.07.002)

<!-- foot -->
## Run the check

This program recomputes the numbers quoted here. [verify.py](verify.py), [saved results](results.json).

```bash
python studies/NKR-EXP-005/verify.py
```
<!-- /foot -->
