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

<!-- formula: score -->
<details>
<summary>Understand this formula: <code>72 − 8c</code></summary>

**In words.** The bold strategy earns 72 points and loses c points for each of its 8 mistakes.

| Part | Basic | Technical |
|:--|:--|:--|
| `72` Right answers | The 72 questions it got right, worth 1 point each. | Gain with a reward of 1 per right answer and 0 per blank. |
| `−` Minus | Take away what comes next. | Subtraction, or the opposite of a number when nothing comes before it. |
| `8` Mistakes | The 8 questions it got wrong. Next to c, it means 8 times c. | Number of wrong answers among the 80 attempted. |
| `c` Cost of a mistake | How many points each mistake takes away. c is for cost. | Penalty per wrong answer. The two strategies tie at c = 7.75. |

**With numbers.** With c = 7.75: 72 − 8 × 7.75 = 72 − 62 = 10, the same score as the cautious one.

</details>
<!-- /formula -->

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
