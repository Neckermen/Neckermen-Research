<!-- head -->
[Archive](../../README.md) / NKR-NTE-001 / [Português](README.pt-BR.md)

# Accuracy without coverage

**Is getting every attempted answer right enough?**

No. Say how much was attempted, then weigh the cost of a mistake.

Worked example. Known result, rederived or explained here. Recorded on 24 December 2026.
<!-- /head -->

## Summary
Someone answers 10 questions out of 100 and gets all of them right. Someone else answers 80 and gets 72 right. Who did better? “100% accurate” hides 90 blank answers. This note shows why the two numbers belong together, and how to choose between them.

## Problem
A person or a program is allowed to skip. How should its results be compared with those of another that skips less?

## Foundation
Report two rates. **Accuracy** is right answers divided by attempted ones. **Coverage** is attempted questions divided by all of them.

## Results
| Strategy | Attempted | Right | Wrong | Accuracy | Coverage |
|:--|--:|--:|--:|--:|--:|
| Cautious | 10 | 10 | 0 | 100% | 10% |
| Bold | 80 | 72 | 8 | 90% | 80% |

The choice depends on what a mistake costs. If a right answer earns 1 point, a blank earns 0 and a mistake loses c points, the cautious score is 10 and the bold score is 72 − 8c. They tie at c = 7.75. Below that, attempting more is better. Above it, caution wins.

## Limits
The numbers are illustrative and do not come from an experiment. The calculation assumes that every question has the same value and that every mistake costs the same.

## References
- [Chow (1970). On optimum recognition error and reject tradeoff](https://doi.org/10.1109/TIT.1970.1054406)

<!-- foot -->
## Run the check

This program recomputes the numbers quoted here. [verify.py](verify.py), [saved results](results.json).

```bash
python studies/NKR-NTE-001/verify.py
```
<!-- /foot -->
