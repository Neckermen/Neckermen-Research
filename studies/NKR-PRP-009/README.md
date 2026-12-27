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

<!-- formula: cost -->
<details>
<summary>Understand this formula: <code>C(q) = −p log₂ q − (1 − p) log₂(1 − q)</code></summary>

**In words.** The average cost of one event, when the real chance is p and you believe it is q.

| Part | Basic | Technical |
|:--|:--|:--|
| `C` Average cost | How many bits each event takes, on average. C is for cost. | Cross-entropy between the real chance p and the believed chance q, in bits. |
| `( )` Parentheses of a function | They do not multiply. Inside them is what the function receives. | Function application: F(x) is the value of F at the argument x. |
| `q` Chance you believe | Your guess about the chance of a 1. It may be wrong. | Model probability, with 0 < q < 1. The cost is lowest when q = p. |
| `=` Equals | Both sides have the same value. | Equality: the two expressions denote the same value, under the conditions stated in the text. |
| `−` Minus sign | The logarithm of a chance is never positive. The minus sign turns the cost into a positive number. | For 0 < q < 1, log₂ q < 0, so −log₂ q > 0. |
| `p` Real chance of a 1 | How often a 1 really happens. Here p is a chance, not a speed. | Probability of the source. It is the weight of the cost of each 1. |
| `log₂ q` What each 1 costs | With the minus sign, it is the cost in bits. The less you expected a 1, the more it costs. | −log₂ q is the ideal length of a symbol whose believed chance is q. |
| `(1 − p)` Real chance of a 0 | The rest of the time, when a 0 comes out. | Complement of p. The two weights add up to 1. |
| `log₂(1 − q)` What each 0 costs | The same idea for the 0, which you expected with chance 1 − q. | −log₂(1 − q) is the ideal length of the other symbol. |

**With numbers.** With p = 0.9 and q = 0.5, each event costs 0.9 · 1 + 0.1 · 1 = 1 bit. With q = 0.9, it costs 0.469.

</details>
<!-- /formula -->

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
