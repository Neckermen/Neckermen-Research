<!-- head -->
[Archive](../../README.md) / NKR-HYP-001 / [Português](README.pt-BR.md)

# Two wrong moves, one right answer

**Can two operations that fail alone succeed together?**

Yes, it can happen. How to find useful pairs in new problems is still open.

Open hypothesis. General hypothesis by Neckermen, illustrated with known examples. Recorded on 24 December 2026.
<!-- /head -->

## Summary
A move that fails on its own can still be part of a solution. On a four-position dial, one step forward misses the goal of ending where you started, and so does one step back. One after the other, they succeed from every position. This record proves that such cases exist. Whether they can be found systematically in new problems is an open hypothesis.

## Problem
Can an operation discarded for one problem become useful in another context, or in combination with other operations? Can judging a whole algorithm hide the value of one of its parts?

## Foundation
Let U(f, c) be the usefulness of operation f in context c, for a stated measure, baseline and resource budget. The context includes the task, the input distribution, the goal and the constraints.

Suppose f was tested only on a subset S of all contexts C, and U(f, c) = 0 for every c in S. It does not follow that U(f, c) = 0 on the rest of C. Take C = {0, 1}, S = {0} and U(f, c) = c. This limits what can be inferred. It does not say that every operation is useful somewhere.

<!-- formula: useful -->
<details>
<summary>Understand this formula: <code>U(f, c) = 0</code></summary>

**In words.** In context c, operation f did not help more than the baseline.

| Part | Basic | Technical |
|:--|:--|:--|
| `U` Usefulness | How much the operation helped, compared with a baseline agreed beforehand. U is for usefulness. | A function of two arguments. It has a value only after the measure, the baseline and the resource budget are fixed. |
| `( )` Parentheses of a function | They do not multiply. Inside them is what the function receives. | Function application: F(x) is the value of F at the argument x. |
| `f` Operation | The step being tested. It may be one part of a larger method. f is the usual letter for something that acts. | An element of the set of operations considered. On the dial they are called A and B. |
| `,` Comma | It separates the things that go in. | It separates the arguments of a function. |
| `c` Context | The situation in which the operation is used. c is for context. | An element of the set C. It includes the task, the input distribution, the objective and the constraints. |
| `=` Equals | Both sides have the same value. | Equality: the two expressions denote the same value, under the conditions stated in the text. |
| `0` Zero | The same as the baseline. It does not mean that the operation does nothing, nor that it is useless elsewhere. | Zero is the level of the baseline, and worse than that is negative. Being 0 for every c in S does not force 0 outside S. |

**With numbers.** On the dial, blind guessing is right 1/4 of the time. A method that is also right 1/4 of the time has usefulness 1/4 − 1/4 = 0.

</details>
<!-- /formula -->

## Hypothesis
- Parts of low-performing algorithms can improve solutions in specific contexts.
- Combinations of discarded parts can beat conventional alternatives on an equal budget.
- Keeping negative results helps to map where a method is valid.

A fair test fixes tasks, measures and budgets in advance. It separates development from evaluation, compares against conventional search, single parts and random controls, repeats on independent families of problems, and publishes the failures.

## Proof
**The dial.** Let X be uniform on {0, 1, 2, 3}. The goal is to return X, blind guessing scores 1/4, and usefulness is accuracy minus 1/4. Let A(x) = (x + 1) mod 4 and B(x) = (x − 1) mod 4. Neither ever returns x, so U(A) = U(B) = −1/4. But B(A(x)) = x for all x, so U(B∘A) = 1 − 1/4 = 3/4. ∎

**Zero information each, everything together.** Let X and Y be independent fair bits and Z = X XOR Y. Knowing X alone leaves Z a fair bit, and the same holds for Y, so I(X; Z) = I(Y; Z) = 0. Knowing both determines Z, so I((X, Y); Z) = 1 bit. ∎

## Results
| Move | Usefulness |
|:--|--:|
| One step forward | −1/4 |
| One step back | −1/4 |
| Forward, then back | 3/4 |

## Limits
Both examples were built to show the effect. They prove that it can happen, and say nothing about how often it does. No general advantage has been measured. The XOR example is a classic.

## Open questions
- How frequent are such pairs in problems nobody designed for the purpose?
- Is there a test on single parts that predicts which combinations are worth trying? [NKR-PRP-001](../NKR-PRP-001/README.md) shows that no such test can work in every case.

## References
- [Shannon (1948). A mathematical theory of communication](https://doi.org/10.1002/j.1538-7305.1948.tb01338.x)
- [Wolpert and Macready (1997). No free lunch theorems for optimization](https://doi.org/10.1109/4235.585893)
- [Williams and Beer (2010). Nonnegative decomposition of multivariate information](https://arxiv.org/abs/1004.2515)

<!-- foot -->
## Run the check

This program recomputes the numbers quoted here. [verify.py](verify.py), [saved results](results.json).

```bash
python studies/NKR-HYP-001/verify.py
```
<!-- /foot -->
