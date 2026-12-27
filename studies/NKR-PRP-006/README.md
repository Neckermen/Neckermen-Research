<!-- head -->
[Archive](../../README.md) / NKR-PRP-006 / [Português](README.pt-BR.md)

# When failures share a cause

**Are four reliable machines as safe as they look?**

Not if they can fail together. The better the machines, the more the shared cause dominates.

Proved. Known result, rederived or explained here. Recorded on 24 December 2026.

<picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/figures/NKR-PRP-006-en-dark.svg"><img src="../../assets/figures/NKR-PRP-006-en-light.svg" alt="Chance of losing two of four machines"></picture>
<!-- /head -->

## Summary
Four servers that each fail 1% of the time look very safe together: two failing at once should happen about 0.06% of the time. Now suppose that in one case out of ten, whatever hits one hits all of them. The chance of losing two rises to 0.15%. The more reliable the machines, the more the shared cause dominates.

## Problem
A system stops when at least k of its n machines are down. Each machine fails with probability p. How much does the answer depend on whether the failures are independent?

## Foundation
If failures are independent, the chance of at least k failures is the binomial tail

I = Σ C(n, i)·pⁱ·(1 − p)ⁿ⁻ⁱ, for i from k to n.

<!-- formula: tail -->
<details>
<summary>Understand this formula: <code>I = Σ C(n, i)·pⁱ·(1 − p)ⁿ⁻ⁱ</code></summary>

**In words.** Add the chances of exactly i machines failing, for each i from k to n.

| Part | Basic | Technical |
|:--|:--|:--|
| `I` Risk if independent | The chance of losing at least k machines when one does not affect another. I is for independent. | Upper tail of the binomial distribution with parameters n and p. |
| `=` Equals | Both sides have the same value. | Equality: the two expressions denote the same value, under the conditions stated in the text. |
| `Σ` Sum of many terms | Repeat the calculation for each i, from k to n, and add everything. Σ is the Greek letter sigma, for sum. | Finite summation over the index i, with limits k and n. |
| `C( , )` Ways to choose | In how many ways i machines can be chosen out of n. For 2 out of 4, there are 6. | Binomial coefficient n! / (i!·(n − i)!). |
| `n` Number of machines | How many machines there are. | Size of the group. The system stops with at least k of the n down. |
| `i` How many failed | The number of machines down in this term of the sum. | Summation index, an integer from k to n. |
| `·` Times | Multiply. The dot avoids confusion with the letter x. | Multiplication of numbers. |
| `pⁱ` These i fail | The chance of i machines failing: p multiplied by itself i times. | Product of i equal probabilities. It uses independence. |
| `(1 − p)ⁿ⁻ⁱ` The others work | The chance of all the remaining machines working. | Product of n − i probabilities 1 − p. It uses independence. |

**With numbers.** Four machines, 1% each, at least two down: the terms for 2, 3 and 4 failures add up to 0.0592%.

</details>
<!-- /formula -->

For a shared cause, use the simplest mixture. With probability β the whole group shares one fate, and all machines fail together with probability p. With probability 1 − β the machines are independent. This is a version of the beta-factor model used in reliability engineering. Each machine still fails with probability p, so tests on single machines cannot reveal β.

## Proof
Splitting on whether the fate is shared gives P = β·p + (1 − β)·I.

<!-- formula: mixture -->
<details>
<summary>Understand this formula: <code>P = β·p + (1 − β)·I</code></summary>

**In words.** The total risk mixes two worlds: the one where all fail together and the one where each fails alone.

| Part | Basic | Technical |
|:--|:--|:--|
| `P` Total risk | The chance of the system stopping, counting both possibilities. | Law of total probability, splitting on whether the fate is shared. |
| `=` Equals | Both sides have the same value. | Equality: the two expressions denote the same value, under the conditions stated in the text. |
| `β` Shared cause | How often the whole group shares the same fate. β is the Greek letter beta. | Mixture weight, from 0 to 1, of the beta-factor model. Tests on a single machine do not reveal it. |
| `·` Times | Multiply. The dot avoids confusion with the letter x. | Multiplication of numbers. |
| `p` Chance of one failing | The chance of one machine failing. If the fate is shared, it is also the chance of all failing. | Marginal failure probability, the same in both cases. |
| `+` Plus | Add what comes next. | Addition. |
| `(1 − β)` No shared cause | The rest of the time, when each machine fails on its own. | Complementary weight. The two weights add up to 1. |
| `I` Risk if independent | The chance of losing at least k machines when one does not affect another. I is for independent. | Upper tail of the binomial distribution with parameters n and p. |

**With numbers.** With p = 1%, β = 10% and I = 0.0592%: 0.1 · 1% + 0.9 · 0.0592% = 0.1533%.

</details>
<!-- /formula -->

For small p, I ≈ C(n, k)·pᵏ. With k ≥ 2 the first term shrinks like p and the second like pᵏ. So for any fixed β > 0 the ratio P / I grows without limit as p tends to 0. ∎

## Results
Chance of losing at least two machines out of four:

| Each machine fails | Independent | One in ten shared | Always shared |
|--:|--:|--:|--:|
| 8% | 3.44% | 3.90% | 8% |
| 1% | 0.0592% | 0.1533% | 1% |
| 0.1% | 0.0006% | 0.0105% | 0.1% |

At 0.1%, a one-in-ten shared cause makes the double failure 17.6 times more likely.

## Limits
The effect is well known in reliability engineering, and this record only makes it easy to see. The probabilities are examples and were not measured on any real system. Real shared causes often hit only part of a group, which calls for richer models.

## Open questions
- How many joint observations are needed to estimate β when failures are rare?

## References
- [Mosleh (1991). Common cause failures: an analysis methodology and examples](https://doi.org/10.1016/0951-8320%2891%2990104-f)
- [Jones (2025). Common cause failures dominate and defeat redundancy](https://ntrs.nasa.gov/citations/20240013164)

<!-- foot -->
## Run the check

This program recomputes the numbers quoted here. [verify.py](verify.py), [saved results](results.json).

```bash
python studies/NKR-PRP-006/verify.py
```
<!-- /foot -->
