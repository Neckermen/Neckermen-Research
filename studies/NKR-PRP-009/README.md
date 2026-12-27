<!-- head -->
[Archive](../../README.md) / NKR-PRP-009 / [Português](README.pt-BR.md)

# The price of a wrong guess

**How much does it cost to believe the wrong chance?**

Always something, never a gain. Learning the right chance on the way costs only a few bits.

Proved. Known result, rederived or explained here. Recorded on 26 December 2026.

<picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/figures/NKR-PRP-009-en-dark.svg"><img src="../../assets/figures/NKR-PRP-009-en-light.svg" alt="What a belief costs when the real chance is 90%"></picture>
<!-- /head -->

## Summary
Storing an event you gave chance q costs −log₂ q bits. Expected events are cheap and surprises are expensive. If the chances you believe differ from the real ones, you pay extra, and the extra is never negative. A program that starts knowing nothing and learns by counting pays very little for it. This is the idea behind BSL5.

## Problem
What is the cost of coding with wrong chances, and what is the cost of discovering the right ones while reading?

## Foundation
A coin gives 1 with chance p. You believe the chance is q. Each 1 costs −log₂ q bits and each 0 costs −log₂(1 − q), so the average cost is C(q) = −p log₂ q − (1 − p) log₂(1 − q). When q = p, this is the entropy H(p), the lowest average any lossless code can reach for long sequences.

## Proof
**Wrong beliefs never pay.** The extra C(q) − C(p) equals −p log₂(q/p) − (1 − p) log₂((1 − q)/(1 − p)). Since log₂ x ≤ (x − 1)/ln 2, the extra is at least −(q − p + p − q)/ln 2 = 0. It is zero only when q = p. ∎

## Results
With p = 0.9, the entropy is 0.469 bit per event. Believing 50% costs 1 bit, more than twice as much. Believing 10%, the exact opposite, costs 3.005 bits: worse than not compressing at all.

**Learning is cheap.** A known rule estimates the chance of a 1 as (ones seen + ½)/(events seen + 1). In a thousand events with 900 ones, it spent 474.3 bits, against 469.0 for someone who knew the chance beforehand. In every sequence of up to 1,000 events, the extra never went above ½ log₂ n + 1 bits.

## Limits
The events here are independent and the chance does not change. In real files it does, and that is why practical compressors forget the distant past and mix many guesses. The bound for learning was checked here up to 1,000 events. The general statement comes from the reference.

## Open questions
- How fast should a counter forget when the chance changes without warning?

## References
- [Shannon (1948). A Mathematical Theory of Communication](https://doi.org/10.1002/j.1538-7305.1948.tb01338.x)
- [Krichevsky and Trofimov (1981). The performance of universal encoding](https://doi.org/10.1109/TIT.1981.1056331)
- [BSL5: learning while reading](../NKR-EXP-007/README.md)

<!-- foot -->
## Run the check

This program recomputes the numbers quoted here. [verify.py](verify.py), [saved results](results.json).

```bash
python studies/NKR-PRP-009/verify.py
```
<!-- /foot -->
