<!-- head -->
[Archive](../../README.md) / NKR-PRP-004 / [Português](README.pt-BR.md)

# Jumping a thousand steps ahead

**Must you simulate every step of a two-state system?**

No. One formula gives the state after any number of steps.

Proved. Known result, rederived or explained here. Recorded on 24 December 2026.

<picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/figures/NKR-PRP-004-en-dark.svg"><img src="../../assets/figures/NKR-PRP-004-en-light.svg" alt="Three systems, all starting in state 0"></picture>
<!-- /head -->

## Summary
A machine is either working or broken, and each day it switches with fixed chances. To know its state in 1,000 days there is no need to simulate 1,000 days. One short formula jumps straight there. The same formula shows when the machine settles into a long-run balance and when it never does.

## Problem
A system switches between state 0 and state 1. Each step it goes from 0 to 1 with probability p, and from 1 to 0 with probability q. If it is in state 1 with probability x now, what is that probability after n steps?

## Foundation
One step sends x to T(x) = p + (1 − p − q)·x, because state 1 is entered from 0 with probability p and kept with probability 1 − q.

When p + q > 0, exactly one value stays put under T: π = p / (p + q).

## Proof
Subtract π from both sides of the step: T(x) − π = (1 − p − q)·(x − π). Each step multiplies the distance to π by the same number λ = 1 − p − q. After n steps

xₙ = π + λⁿ·(x₀ − π). ∎

<!-- formula: jump -->
<details>
<summary>Understand this formula: <code>xₙ = π + λⁿ·(x₀ − π)</code></summary>

**In words.** The chance after n steps is the balance point plus what is left of the initial distance.

| Part | Basic | Technical |
|:--|:--|:--|
| `xₙ` Chance after n steps | The chance of being in state 1 after n steps. The small n is a label, not a power. | Probability of state 1 at time n, a number from 0 to 1. |
| `=` Equals | Both sides have the same value. | Equality: the two expressions denote the same value, under the conditions stated in the text. |
| `π` Balance point | The chance that no longer changes. Here π is not 3.14. It is only a letter. | Stationary probability of state 1: π = p / (p + q), when p + q > 0. |
| `+` Plus | Add what comes next. | Addition. |
| `λⁿ` What is left after n steps | Each step multiplies the distance by λ. The raised n says how many times. λ is the Greek letter lambda. | λ = 1 − p − q, the second eigenvalue of the chain. If \|λ\| < 1, λⁿ tends to 0. |
| `·` Times | Multiply. The dot avoids confusion with the letter x. | Multiplication of numbers. |
| `( )` Parentheses that group | Work out what is inside them first. | They fix the order of the operations. |
| `x₀` Initial chance | The chance of being in state 1 at the start, before any step. | Initial probability of state 1. x₀ − π is the initial distance to the balance point. |
| `−` Minus | Take away what comes next. | Subtraction, or the opposite of a number when nothing comes before it. |

**With numbers.** With p = 0.3, q = 0.4 and x₀ = 0, the balance is 3/7 and λ = 0.3. After 2 steps: 3/7 + 0.09 · (0 − 3/7) = 0.39.

</details>
<!-- /formula -->

If p + q = 0, nothing ever changes and xₙ = x₀.

**What λ tells you.** If |λ| < 1, the starting point is forgotten and x tends to π. If p = q = 1, then λ = −1 and the system alternates forever: 0, 1, 0, 1. The balance point π = 1/2 still exists and is never approached.

## Results
The formula matched step-by-step evolution in 882 cases, using exact fractions.

| Chances | λ | Steps until 1% of the initial distance is left |
|:--|--:|--:|
| p = 0.03, q = 0.10 | 0.87 | 34 |
| p = 0.30, q = 0.40 | 0.30 | 4 |

## Limits
This is a textbook result, rederived and checked here. It assumes that p and q never change. If they do, the formula with the old values gives the wrong answer. It covers two states only. With more states the same idea needs the eigenvalues of a matrix.

## Open questions
- From a short record of observations, how reliably can we tell that p and q have changed?

## References
- [Levin and Peres (2017). Markov chains and mixing times](https://doi.org/10.1090/mbk/107)

<!-- foot -->
## Run the check

This program recomputes the numbers quoted here. [verify.py](verify.py), [saved results](results.json).

```bash
python studies/NKR-PRP-004/verify.py
```
<!-- /foot -->
