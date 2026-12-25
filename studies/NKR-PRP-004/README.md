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
