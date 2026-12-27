<!-- head -->
[Archive](../../README.md) / NKR-CEX-002 / [Português](README.pt-BR.md)

# Running totals that cannot be undone

**Does the trick for sums also work for the minimum?**

No. It works exactly for operations in which equal results force equal parts.

Refuted. Elementary result, no priority claimed. Recorded on 24 December 2026.
<!-- /head -->

## Summary
Keep a running total of daily sales and you can get the sales of any period with one subtraction. Try the same with a running minimum and it breaks: two different histories leave exactly the same running minima. This record gives the exact condition that separates the operations that work from those that do not.

## Problem
A list x₁, …, xₙ is combined with an operation ∗, and we store only the running results Pᵢ = x₁ ∗ … ∗ xᵢ. For which operations can any stretch of the list be recovered from what was stored?

## Foundation
Assume that ∗ is associative, so grouping does not matter. A stretch from l + 1 to r has the value B = xₗ₊₁ ∗ … ∗ xᵣ, and Pᵣ = Pₗ ∗ B.

<!-- formula: stretch -->
<details>
<summary>Understand this formula: <code>Pᵣ = Pₗ ∗ B</code></summary>

**In words.** The running result up to r is the one up to l, combined with the stretch between them.

| Part | Basic | Technical |
|:--|:--|:--|
| `Pᵣ` Running result up to r | The result of combining every item from the first to position r. r is for right. | Pᵣ = x₁ ∗ … ∗ xᵣ. It is stored beforehand. |
| `=` Equals | Both sides have the same value. | Equality: the two expressions denote the same value, under the conditions stated in the text. |
| `Pₗ` Running result up to l | The same thing, stopping earlier, at position l. l is for left. | Pₗ = x₁ ∗ … ∗ xₗ, with l smaller than r. |
| `∗` Some operation | It can be a sum, a minimum or another one. It is not necessarily multiplication. | A fixed associative operation. The study asks when Pₗ and Pᵣ determine B. |
| `B` The stretch | The value of the items between l and r. It is what we want to find out. | B = xₗ₊₁ ∗ … ∗ xᵣ. It can always be recovered exactly when the operation is cancellative. |

**With numbers.** With sums, the list 3, 5, 2 has P₁ = 3 and P₃ = 10. So 10 = 3 + B, and the stretch 5, 2 is worth B = 7.

</details>
<!-- /formula -->

Call the operation **cancellative** if a ∗ x = a ∗ y always forces x = y.

## Proof
**Proposition.** Every stretch of every list can be recovered from the running results if and only if ∗ is cancellative.

If ∗ is cancellative, only one value B satisfies Pᵣ = Pₗ ∗ B, so Pₗ and Pᵣ determine it. If ∗ is not cancellative, there are a and x ≠ y with a ∗ x = a ∗ y. The lists (a, x) and (a, y) have the same running results, but their second items differ. ∎

**The counterexample for the minimum.** (1, 8) and (1, 3) both have running minima 1, 1. The minimum of the second item is 8 in one and 3 in the other.

## Results
| Operation | Recovers any stretch? |
|:--|:--|
| Sum | Yes |
| XOR of bits | Yes |
| Product, no zeros | Yes |
| Joining text | Yes |
| Product, zeros allowed | No |
| Minimum, maximum | No |
| Greatest common divisor | No |

Joining text is the interesting row. There is no text you can join to undo another, yet the stretch can still be recovered by cutting off the known beginning. The usual advice asks for an inverse, and cancelling is enough.

When it works, it pays. For 768 random stretches of a list of 768 numbers, adding directly took 193,501 additions. Running totals took 1,536 operations, including building them.

## Limits
The usual statement asks for a group, where every element has an inverse. The refinement to cancellation is elementary and we claim no priority. The proposition says that the answer is determined, not that it is cheap to compute. Changing one item forces the later totals to be recomputed. For minimum and maximum other structures work well, such as sparse tables.

## Open questions
- For operations that fail, what is the least extra information per item that restores every stretch?

## References
- [Fenwick (1994). A new data structure for cumulative frequency tables](https://doi.org/10.1002/spe.4380240306)
- [Bender and Farach-Colton (2000). The LCA problem revisited](https://doi.org/10.1007/10719839_9)
- [Yorgey (2025). Range queries, classified](https://byorgey.github.io/blog/posts/2025/06/23/range-queries-classified.html)

<!-- foot -->
## Run the check

This program recomputes the numbers quoted here. [verify.py](verify.py), [saved results](results.json).

```bash
python studies/NKR-CEX-002/verify.py
```
<!-- /foot -->
