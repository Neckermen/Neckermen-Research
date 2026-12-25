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

For a shared cause, use the simplest mixture. With probability β the whole group shares one fate, and all machines fail together with probability p. With probability 1 − β the machines are independent. This is a version of the beta-factor model used in reliability engineering. Each machine still fails with probability p, so tests on single machines cannot reveal β.

## Proof
Splitting on whether the fate is shared gives P = β·p + (1 − β)·I.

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
