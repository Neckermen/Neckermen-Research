<!-- head -->
[Archive](../../README.md) / NKR-PRP-002 / [Português](README.pt-BR.md)

# Multiplying takes you nowhere new

**Which numbers can you build by adding and multiplying?**

From positive whole numbers, exactly those you can build by adding alone.

Proved. Elementary result, no priority claimed. Recorded on 24 December 2026.

<picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/figures/NKR-PRP-002-en-dark.svg"><img src="../../assets/figures/NKR-PRP-002-en-light.svg" alt="Numbers reachable from 6, 10 and 15"></picture>
<!-- /head -->

## Summary
Start with a few positive whole numbers and combine them as often as you like by adding and multiplying. Multiplication feels as if it should take you to new places. It never does: every number you can reach, you could already reach by adding alone. From 3 and 5, the only numbers out of reach are 1, 2, 4 and 7.

## Problem
Given starting numbers, called seeds, which numbers can be built with sums and products, in any amount? Can we tell that a target is impossible without searching?

## Foundation
Let S be a set of positive integers. Write ⟨S⟩ for all the sums of one or more elements of S, repetition allowed. When the elements of S have no common divisor other than 1, ⟨S⟩ together with 0 is called a numerical semigroup, and only finitely many numbers are missing from it.

## Proof
**Proposition.** The numbers reachable from S by sums and products are exactly ⟨S⟩.

Everything in ⟨S⟩ is reachable, since sums are allowed. For the other direction it is enough to see that ⟨S⟩ is already closed under both operations. A sum of two sums of seeds is a sum of seeds. For a product, let a and b be in ⟨S⟩. Then a·b = b + b + … + b, with a terms, and that is again a sum of seeds. ∎

<!-- formula: product -->
<details>
<summary>Understand this formula: <code>a·b = b + b + … + b</code></summary>

**In words.** Multiplying a by b is the same as adding b, a times.

| Part | Basic | Technical |
|:--|:--|:--|
| `a` How many times | A number that was already built. Here it says how many times to add. | A positive integer in ⟨S⟩. The argument fails for negatives and fractions. |
| `·` Times | Multiply. The dot avoids confusion with the letter x. | Multiplication of numbers. |
| `b` The number repeated | Another number that was already built. It is the one being added. | An element of ⟨S⟩, that is, already a sum of seeds. |
| `=` Equals | Both sides have the same value. | Equality: the two expressions denote the same value, under the conditions stated in the text. |
| `b + b + … + b` Repeated sum | The number b added a times. The dots stand for the ones in between. | A sum with a terms, each in ⟨S⟩. So the product also belongs to ⟨S⟩. |

**With numbers.** With a = 3 and b = 5: 3 · 5 = 5 + 5 + 5 = 15.

</details>
<!-- /formula -->

**Two consequences.** If g divides every seed, it divides everything reachable, so 7 is impossible from 2, 4 and 6. If the seeds have no common divisor, every number beyond some point is reachable. For two such seeds a and b, the last gap is a·b − a − b, a classical result.

## Results
| Seeds | Numbers never reached |
|:--|:--|
| 3, 5 | 1, 2, 4, 7 |
| 6, 10, 15 | 1, 2, 3, 4, 5, 7, 8, 9, 11, 13, 14, 17, 19, 23, 29 |
| 2, 4, 6 | every odd number |

An independent program that really applies both operations agreed with the proposition for all 575 sets of up to three seeds between 1 and 15, checked up to 200.

## Limits
The argument needs positive integers. From −2 alone, sums give only negative even numbers, while (−2)·(−2) = 4. From 1/2, the product 1/4 is not a sum of halves. The proposition also says nothing about how many steps a target takes, and there multiplication does help.

The proof is two lines long and the ingredients are standard. We did not find this exact statement in our search, and we claim no priority.

## Open questions
- For a given set of seeds, how much shorter do constructions get when products are allowed?

## References
- [Rosales and García-Sánchez (2009). Numerical semigroups](https://doi.org/10.1007/978-1-4419-0160-6)
- [Numerical semigroup, MathWorld](https://mathworld.wolfram.com/NumericalSemigroup.html), with the gaps of 3 and 5

<!-- foot -->
## Run the check

This program recomputes the numbers quoted here. [verify.py](verify.py), [saved results](results.json).

```bash
python studies/NKR-PRP-002/verify.py
```
<!-- /foot -->
