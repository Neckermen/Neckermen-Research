<!-- head -->
[Archive](../../README.md) / NKR-PRP-001 / [Português](README.pt-BR.md)

# What testing in pairs cannot see

**If no single part and no pair works, can three together?**

Yes. For any n, a target can need all n parts while any n − 1 of them say nothing.

Proved. Known result, rederived or explained here. Recorded on 24 December 2026.
<!-- /head -->

## Summary
Testing parts one by one, or two by two, can miss a solution that needs three. Here is a goal that no single operation and no pair can reach, while all three together reach it easily. The general version: for any n, there is a target about which any n − 1 components say nothing at all, and all n say everything.

## Problem
Suppose you want to know which components of a method matter. You remove them one at a time, or try them in pairs. What can that kind of test never see?

## Foundation
Let v(S) = 1 if some sequence built only from the components in S reaches the goal, and 0 otherwise.

- The **Shapley value** of a component is its average contribution over every order in which components can join.
- The **interaction** of two components is v(AB) − v(A) − v(B) + v(∅). It is positive when they need each other and negative when either one is enough.

<!-- formula: interaction -->
<details>
<summary>Understand this formula: <code>v(AB) − v(A) − v(B) + v(∅)</code></summary>

**In words.** What A and B achieve together, minus what each achieves alone, corrected for what exists with neither.

| Part | Basic | Technical |
|:--|:--|:--|
| `v` Value of a set | It is 1 if those components can reach the goal and 0 if they cannot. v is for value. | Function defined on subsets of components, as in cooperative game theory. |
| `( )` Parentheses of a function | They do not multiply. Inside them is what the function receives. | Function application: F(x) is the value of F at the argument x. |
| `AB` A and B together | Both components available. It is not a multiplication. | Short form of the set {A, B}. |
| `−` Minus | Take away what comes next. | Subtraction, or the opposite of a number when nothing comes before it. |
| `A` Only A | Only component A available. | Short form of the set {A}. |
| `B` Only B | Only component B available. | Short form of the set {B}. |
| `+` Plus | Add what comes next. | Addition. |
| `∅` Nothing | No component available. The sign ∅ means “empty”. | Empty set. This term corrects the value that exists without any component. |

**With numbers.** If both are needed: 1 − 0 − 0 + 0 = 1. If either one is enough: 1 − 1 − 1 + 0 = −1.

</details>
<!-- /formula -->

## Proof
**Equal credit, opposite situations.** Case 1: both A and B are required, so v(A) = v(B) = 0 and v(AB) = 1. Case 2: either one is enough, so v(A) = v(B) = v(AB) = 1. By symmetry each component gets Shapley value 1/2 in both cases. The interaction is +1 in the first and −1 in the second. Credit alone cannot tell teammates from substitutes. ∎

**Three that only work together.** On the integers from −3 to 3, with sequences of up to three steps, the goal is 2|x| + 1 and the operations are double, absolute value and add one. Trying every sequence shows that no proper subset of the operations reaches the goal. Two sequences reach it, and both use all three.

**Any size.** Let the target be the parity of n independent fair bits. Fix any n − 1 of them. Flipping the missing bit pairs up the remaining cases with opposite parity, so the parity is still a fair bit. Any n − 1 components carry zero information and all n carry one full bit. ∎

## Results
| Operations available | Sequences that reach 2∣x∣ + 1 |
|:--|--:|
| Any one of the three | 0 |
| Any two of the three | 0 |
| Double, absolute value, add one | 2 |

In this example every interaction of order one and two is zero. Only the third-order term is not.

## Limits
This is a known fact about cooperative games and about parity, shown here with a small example that can be checked by hand. The enumeration covers seven integers and three steps. With longer sequences other solutions could exist.

## Open questions
- In problems that arise naturally, how often do interactions of order three or more decide the outcome?

## References
- [Shapley (1953). A value for n-person games](https://doi.org/10.1515/9781400881970-018)
- [Grabisch and Roubens (1999). An axiomatic approach to the concept of interaction among players in cooperative games](https://doi.org/10.1007/s001820050125)
- [Williams and Beer (2010). Nonnegative decomposition of multivariate information](https://arxiv.org/abs/1004.2515)

<!-- foot -->
## Run the check

This program recomputes the numbers quoted here. [verify.py](verify.py), [saved results](results.json).

```bash
python studies/NKR-PRP-001/verify.py
```
<!-- /foot -->
