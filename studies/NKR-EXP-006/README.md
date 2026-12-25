<!-- head -->
[Archive](../../README.md) / NKR-EXP-006 / [Português](README.pt-BR.md)

# The shortest way to a power

**How far is the usual method from the fewest multiplications?**

At most four steps up to exponent 256, and none for 121 of them.

Measured. Known result, rederived or explained here. Recorded on 24 December 2026.

<picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/figures/NKR-EXP-006-en-dark.svg"><img src="../../assets/figures/NKR-EXP-006-en-light.svg" alt="Exponents 1 to 256, row by row: steps the usual method wastes"></picture>
<!-- /head -->

## Summary
How few multiplications does it take to compute a¹⁵? The usual method, squaring and multiplying by the binary digits, needs 6. The best possible is 5. We found the true minimum for every exponent up to 256. The usual method is already optimal for 121 of them and wastes at most four steps.

## Problem
Computing aⁿ by multiplying earlier powers is the same as building n by adding earlier numbers, starting from 1. Such a list is called an addition chain. How far is the binary method from the shortest chain? What if two powers are needed at once?

## Foundation
An addition chain for n starts at 1 and ends at n, and each entry is the sum of two earlier ones, possibly the same one twice. For 15, the binary method takes 6 additions, and 1, 2, 4, 5, 10, 15 takes 5.

The binary method costs one doubling per binary digit after the first, plus one addition for each further digit equal to 1.

## Evidence
We searched all chains of each length in turn, starting from the smallest possible length. Branches were cut only when repeated doubling could no longer reach the target, so the first chain found is a shortest one. The first twenty values match the published sequence.

| Extra steps of the binary method | Exponents from 1 to 256 |
|--:|--:|
| 0 | 121 |
| 1 | 100 |
| 2 | 34 |
| 4 | 1 |

## Results
On average the binary method uses 9.04 steps and the shortest chain 8.37. The first exponent where it wastes a step is 15. The worst up to 256 is 255, with 14 steps against 10.

**Sharing work matters more.** For the 741 pairs of different exponents from 2 to 40, one chain that reaches both needs 6.37 steps on average. Two separate shortest chains need 10.21. For 23 and 31 it is 8 against 13.

## Limits
The lengths for single exponents are known and tabulated far beyond 256. The averages over pairs are our own count, for that small range only. Fewer multiplications do not always mean less time, because squaring can be cheaper than multiplying and finding the chain has its own cost.

## Open questions
- How does the saving from sharing grow with the number of exponents and with their size?

## References
- [OEIS A003313. Length of shortest addition chain](https://oeis.org/A003313)
- [Downey, Leong and Sethi (1981). Computing sequences with addition chains](https://doi.org/10.1137/0210047)
- [Flammenkamp. Shortest addition chains](https://wwwhomes.uni-bielefeld.de/achim/addition_chain.html)

<!-- foot -->
## Run the check

This program recomputes the numbers quoted here. [verify.py](verify.py), [saved results](results.json).

```bash
python studies/NKR-EXP-006/verify.py
```
<!-- /foot -->
