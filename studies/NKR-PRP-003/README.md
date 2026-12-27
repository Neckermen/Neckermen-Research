<!-- head -->
[Archive](../../README.md) / NKR-PRP-003 / [Português](README.pt-BR.md)

# When order changes the second item

**Remove repeats, then transform, or the other way round?**

The final set is the same. The second item changes exactly when the first two distinct values collide.

Proved. Elementary result, no priority claimed. Recorded on 24 December 2026.
<!-- /head -->

## Summary
Take a list, remove the repeated values, and replace each number by its absolute value. Does it matter which you do first? For the final set of values, no. For the position of an item, yes: the second item changes exactly when the first two distinct numbers are mapped to the same value, such as −2 and 2.

## Problem
Two processing steps are often swapped because they “do the same thing in either order”. When is that true for removing repeats and applying a function?

## Foundation
For a list x, let D(x) keep only the first occurrence of each value, in order. Let f(x) apply a function f to every item. So D(3, 3, −3, 5) = (3, −3, 5), and with f the absolute value, f(D(x)) = (3, 3, 5) while D(f(x)) = (3, 5).

## Proof
**1. One extra clean-up makes the order irrelevant.** D(f(D(x))) = D(f(x)) for every list and every function. Removing from x a later copy of a value v removes from f(x) a later copy of f(v). Removing a later copy never changes which first occurrences exist, nor their order. ∎

<!-- formula: order -->
<details>
<summary>Understand this formula: <code>D(f(D(x))) = D(f(x))</code></summary>

**In words.** Removing repeats before applying f makes no difference if they are removed again at the end.

| Part | Basic | Technical |
|:--|:--|:--|
| `D` Remove repeats | It keeps only the first time each value appears. D is for distinct. | D(x) is the subsequence of first occurrences of x, in the same order. |
| `( )` One thing inside another | Read from the inside out: the innermost step happens first. | Composition of functions. D(f(x)) applies f first and D afterwards. |
| `f` A change to each item | A rule applied to every item in the list, one by one. | Any function, applied item by item. It does not need to be one-to-one. |
| `x` The list | The original list. Here x is not a single number. | A finite sequence of values. The equality holds for all of them. |
| `=` Equals | Both sides have the same value. | Equality: the two expressions denote the same value, under the conditions stated in the text. |

**With numbers.** With x = (3, 3, −3, 5) and f the absolute value, both sides give (3, 5).

</details>
<!-- /formula -->

**2. When the second item differs.** Let d₁ and d₂ be the first two distinct values of x. Compare the second item of f(D(x)) with the second item of D(f(x)). They differ if and only if f(d₁) = f(d₂).

The second item of f(D(x)) is f(d₂). If f(d₁) ≠ f(d₂), then f(d₂) is also the second distinct value to appear in f(x), so the two agree. If f(d₁) = f(d₂), then in D(f(x)) the second item is some value different from f(d₁), or does not exist, so they differ. ∎

**Consequence.** If f never sends two different values to the same one, the order never matters.

## Results
On all 19,531 lists of up to six integers from −2 to 2, with f the absolute value, the second item differed in 3,900. The criterion predicted exactly those. The smallest case is (−2, 2): one order gives 2, and the other has no second item.

A related trap is that removing repeats also loses quantities. The negatives of (−2, −2, 1) add up to −4. After removing repeats they add up to −2.

## Limits
Part 1 is a familiar property of list operations and part 2 is elementary. No priority is claimed. The criterion is for the second item. Later positions need the same argument applied to more values.

## Open questions
- What is the simplest criterion for the k-th item?

## References
- [Wadler (1989). Theorems for free!](https://doi.org/10.1145/99370.99404) General laws for swapping a function with a list operation.

<!-- foot -->
## Run the check

This program recomputes the numbers quoted here. [verify.py](verify.py), [saved results](results.json).

```bash
python studies/NKR-PRP-003/verify.py
```
<!-- /foot -->
