<!-- head -->
[Archive](../../README.md) / NKR-PRP-005 / [Português](README.pt-BR.md)

# From subtraction to remainder

**What does a division skip in Euclid’s algorithm?**

Whole runs of repeated subtraction: on average 65 steps become 8 for n = 30,000.

Proved. Known result, rederived or explained here. Recorded on 24 December 2026.

<picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/figures/NKR-PRP-005-en-dark.svg"><img src="../../assets/figures/NKR-PRP-005-en-light.svg" alt="Average steps to find the common divisor"></picture>
<!-- /head -->

## Summary
To find the largest number that divides both a and b, you can keep subtracting the smaller from the larger. Watch closely and most of the work is repetition: subtracting the same number again and again. Skipping that repetition is exactly what a division with remainder does. This record derives the shortcut, proves that it is safe, and counts what it saves.

## Problem
When does a loop of repeated subtractions collapse into a single step, and how much does that save?

## Foundation
For integers a ≥ 0 and b > 0, write a = q·b + r with 0 ≤ r < b. The number q is the quotient and r the remainder.

<!-- formula: division -->
<details>
<summary>Understand this formula: <code>a = q·b + r</code></summary>

**In words.** The number a holds b exactly q times, and r is left over.

| Part | Basic | Technical |
|:--|:--|:--|
| `a` The larger number | The number from which we keep subtracting. | Dividend, an integer a ≥ 0. |
| `=` Equals | Both sides have the same value. | Equality: the two expressions denote the same value, under the conditions stated in the text. |
| `q` Quotient | How many times b fits in a. It is also how many subtractions are skipped at once. | The only integer with 0 ≤ a − q·b < b. |
| `·` Times | Multiply. The dot avoids confusion with the letter x. | Multiplication of numbers. |
| `b` The number subtracted | The number taken away each time. | Divisor, an integer b > 0. With b = 0 the subtraction never advances. |
| `+` Plus | Add what comes next. | Addition. |
| `r` Remainder | What is left when b no longer fits. r is for remainder. | Remainder, with 0 ≤ r < b. The pairs (a, b) and (b, r) have the same common divisors. |

**With numbers.** With a = 17 and b = 5: 17 = 3 · 5 + 2. Three subtractions become one division.

</details>
<!-- /formula -->

## Proof
**The jump.** Subtracting b from a, k times, gives a − k·b. While k < q, the value is still at least b, so the loop goes on. At k = q the value is r < b, and the loop stops. The whole phase takes q subtractions and leaves r.

**The answer is preserved.** Any number that divides a and b divides r = a − q·b. Any number that divides b and r divides a = q·b + r. So the pairs (a, b) and (b, r) have the same common divisors.

**It ends.** Each step replaces the second number by a smaller one that is never negative. ∎

**The count.** Subtraction takes as many steps as the sum of all the quotients. Division takes as many steps as there are quotients.

## Results
Average steps over every m from 1 to n, for a fixed n:

| n | Subtractions | Divisions |
|--:|--:|--:|
| 100 | 15.79 | 3.57 |
| 1,000 | 32.52 | 5.42 |
| 10,000 | 55.62 | 7.34 |
| 30,000 | 65.01 | 7.97 |

Yao and Knuth proved that the average number of subtractions grows like (6/π²)·(ln n)². For n = 30,000 that leading term is 64.61.

The extremes tell the story. For 1,000,000 and 1, subtraction takes 1,000,000 steps and division takes 1. For the neighbouring Fibonacci numbers 1,346,269 and 832,040, it is 30 against 29: every quotient but the last is 1, so there is almost nothing to skip.

## Limits
This is Euclid’s algorithm, over two thousand years old. Nothing here is new. The counts are steps, not time, since a division costs more than a subtraction. The averages were computed for single values of n and oscillate from one n to the next. The jump also needs b > 0: with b = 0 subtraction makes no progress, and with b < 0 the value grows.

## Open questions
- Which other loops hide a phase that a single known operation can replace, and how can that be recognised from their behaviour alone?

## References
- [Yao and Knuth (1975). Analysis of the subtractive algorithm for greatest common divisors](https://doi.org/10.1073/pnas.72.12.4720)
- [Knopfmacher (1992). Elementary properties of the subtractive Euclidean algorithm](https://www.mathstat.dal.ca/FQ/Scanned/30-1/knopfmacher.pdf)

<!-- foot -->
## Run the check

This program recomputes the numbers quoted here. [verify.py](verify.py), [saved results](results.json).

```bash
python studies/NKR-PRP-005/verify.py
```
<!-- /foot -->
