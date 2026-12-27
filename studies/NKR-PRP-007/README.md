<!-- head -->
[Archive](../../README.md) / NKR-PRP-007 / [Português](README.pt-BR.md)

# The spring that gains energy by itself

**Why does a simulated spring swing wider and wider?**

The method adds energy at every step. Using the new speed instead of the old one stops the growth.

Proved. Known result, rederived or explained here. Recorded on 26 December 2026.

<picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/figures/NKR-PRP-007-en-dark.svg"><img src="../../assets/figures/NKR-PRP-007-en-light.svg" alt="Energy of a spring that should keep it forever"></picture>
<!-- /head -->

## Summary
A frictionless spring should swing forever with the same energy. The most direct simulation multiplies its energy by 1 + h² at every step of size h, so it explodes, no matter how small the step. A change of one word in the recipe fixes that: move with the speed just updated.

## Problem
How do you simulate motion for a long time without the method itself creating or destroying energy?

## Foundation
Let q be the position and p the speed, in units where mass and stiffness equal 1. The spring obeys q′ = p and p′ = −q, and q² + p² never changes. Up to a factor of two, that is the energy.

A computer advances in steps of size h. Euler's method uses the old values in both lines: q⁺ = q + hp and p⁺ = p − hq. The symplectic version updates the speed first and uses it right away: p⁺ = p − hq and q⁺ = q + hp⁺.

## Proof
**Euler always gains energy.** Expand the squares: (q + hp)² + (p − hq)² = (1 + h²)(q² + p²). The cross terms cancel. After n steps the energy was multiplied by (1 + h²)ⁿ, which has no ceiling. ∎

<!-- formula: euler -->
<details>
<summary>Understand this formula: <code>(q + hp)² + (p − hq)² = (1 + h²)(q² + p²)</code></summary>

**In words.** After one step, the energy is the old one multiplied by a number greater than 1.

| Part | Basic | Technical |
|:--|:--|:--|
| `(q + hp)²` New position, squared | The position q plus the walk made in one step: time h times speed p. | Square of q⁺ = q + hp, Euler's step for the position. |
| `+` Plus | Add what comes next. | Addition. |
| `(p − hq)²` New speed, squared | The speed p minus what the spring pulled back in one step. | Square of p⁺ = p − hq, Euler's step for the speed. |
| `=` Equals | Both sides have the same value. | Equality: the two expressions denote the same value, under the conditions stated in the text. |
| `(1 + h²)` Growth factor | One plus a positive number. It is always greater than 1, however small the step h. | After n steps it becomes (1 + h²)ⁿ, which has no upper limit for h ≠ 0. |
| `(q² + p²)` Energy | Position squared plus speed squared. In a real spring without friction, it never changes. | Twice the energy, in units where mass and stiffness equal 1. |

**With numbers.** With q = 1, p = 0 and h = 0.1: 1² + 0.1² = 1.01, which is 1.01 times the initial energy, 1.

</details>
<!-- /formula -->

**The symplectic version keeps another quantity.** Take I = q² + p² − hqp. Substituting p⁺ and q⁺ and collecting terms gives back exactly I. Since |qp| ≤ (q² + p²)/2, for h < 2 the energy always stays between I/(1 + h/2) and I/(1 − h/2). It wobbles, but it does not run away. ∎

<!-- formula: invariant -->
<details>
<summary>Understand this formula: <code>I = q² + p² − hqp</code></summary>

**In words.** The energy, with a small correction, keeps the same value forever.

| Part | Basic | Technical |
|:--|:--|:--|
| `I` What is conserved | A quantity that the corrected recipe does not let change. I is for invariant. | Exact invariant of the symplectic Euler method for the ideal spring. |
| `=` Equals | Both sides have the same value. | Equality: the two expressions denote the same value, under the conditions stated in the text. |
| `q²` Position squared | The part of the energy stored in the stretched spring. q is the usual letter for position. | Twice the potential energy, with stiffness 1. |
| `+` Plus | Add what comes next. | Addition. |
| `p²` Speed squared | The part of the energy that is in the motion. Here p is not a chance. It is the speed. | Twice the kinetic energy. With mass 1, momentum and speed have the same value. |
| `−` Minus | Take away what comes next. | Subtraction, or the opposite of a number when nothing comes before it. |
| `hqp` The correction | Step size times position times speed. It is small when the step is small. | Cross term. For h < 2 it keeps the energy between I/(1 + h/2) and I/(1 − h/2). |

**With numbers.** With h = 0.1, from q = 1 and p = 0, one step gives p = −0.1 and q = 0.99. Then 0.9801 + 0.01 + 0.0099 = 1, as at the start.

</details>
<!-- /formula -->

## Results
With 63 steps per turn, Euler multiplied the energy by 510 in ten turns. The symplectic version stayed between 0.95 and 1.05 of the initial energy for a hundred turns, at the same cost.

## Limits
The conserved quantity above is for the ideal spring. In other systems the symplectic version keeps the energy only approximately, and for h ≥ 2 the bound no longer applies. Keeping the energy does not make the position right: the clock of the simulated spring also drifts a little.

## Open questions
- How does the picture change when friction is small but real?

## References
- [Hairer, Lubich and Wanner (2003). Geometric numerical integration illustrated by the Störmer–Verlet method](https://doi.org/10.1017/S0962492902000144)
- [Blanes, Casas and Murua (2008). Splitting and composition methods, with this same comparison](https://arxiv.org/abs/0812.0377)

<!-- foot -->
## Run the check

This program recomputes the numbers quoted here. [verify.py](verify.py), [saved results](results.json).

```bash
python studies/NKR-PRP-007/verify.py
```
<!-- /foot -->
