<!-- head -->
[Archive](../../README.md) / NKR-CEX-001 / [Português](README.pt-BR.md)

# Right on every test and still wrong

**If a rule passes every test, is it the right rule?**

Not by itself. After 100 random passes, up to 2.95% failures remain compatible.

Refuted. Known result, rederived or explained here. Recorded on 24 December 2026.

<picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/figures/NKR-CEX-001-en-dark.svg"><img src="../../assets/figures/NKR-CEX-001-en-light.svg" alt="What zero failures still allows"></picture>
<!-- /head -->

## Summary
A rule can pass every test you give it and still be wrong. The sequence 1, 2, 4, 8, 16 looks like doubling, and for one famous counting problem the next number is 31. This record collects two such cases, proves that no finite set of tests can ever settle the matter alone, and shows what a clean record does allow you to say.

## Problem
When every observed case fits, how much has been established?

## Foundation
**Fitting** a rule means agreeing with the cases that were observed. **Identifying** it means being the only rule that could have produced them. The second is much stronger.

## Proof
**The circle.** Join n points on a circle with straight lines, with no three lines crossing at one inner point. The number of regions is C(n, 4) + C(n, 2) + 1, which gives 1, 2, 4, 8, 16, 31. It agrees with doubling five times and fails at the sixth. ∎

**The hidden ceiling.** One rule adds up the absolute values in a list. Another does the same but never goes above 16 when the list mixes signs. They agree on 2,998 test inputs: every stretch of every list of up to four numbers from −1 to 2, plus two extreme lists of 64 equal numbers. For (−9, 9) the first gives 18 and the second 16. ∎

**In general.** Let T be any finite set of tests on an infinite domain, and r any rule. Choose an input outside T and change the answer of r there alone. The new rule passes every test in T and is different from r. So a finite set of tests never identifies a rule unless something else restricts which rules are possible. ∎

## Results
What a clean record does give is a bound. If n cases are drawn at random from the same source as future cases, and none fails, then with 95% confidence the failure rate is at most 1 − 0.05^(1/n).

<!-- formula: bound -->
<details>
<summary>Understand this formula: <code>1 − 0.05^(1/n)</code></summary>

**In words.** The highest failure rate that still fits n tests with no failure, at 95% confidence.

| Part | Basic | Technical |
|:--|:--|:--|
| `1` The whole | It stands for 100%. Taking away the success rate leaves the failure rate. | If u is the failure rate, a case passes with probability 1 − u. The formula solves (1 − u)ⁿ = 0.05 for u. |
| `−` Minus | Take away what comes next. | Subtraction, or the opposite of a number when nothing comes before it. |
| `0.05` Accepted risk | The 5% that is missing to reach 95% confidence. | The probability of n passes in a row when the failure rate is exactly at the bound. |
| `^(1/ )` Root of order n | It undoes a multiplication repeated once per test. The sign ^ means “raised to”. | Raising to 1/n is the inverse of raising to n. It relies on independent cases drawn from the same source. |
| `n` Number of tests | How many tests were done, all without failure. n is for number. | Number of cases drawn at random, with zero failures observed. |

**With numbers.** With n = 100 tests: 1 − 0.05^(1/100) = 0.0295, that is, 2.95%.

</details>
<!-- /formula -->

| Random tests, no failures | Failure rate is at most |
|--:|--:|
| 12 | 22.1% |
| 30 | 9.5% |
| 100 | 2.95% |
| 299 | 1.0% |
| 1,000 | 0.30% |

Rare exceptions slip through easily. If a rule fails only for lists of length 23, twelve lists with random lengths from 1 to 64 will include that length just 17.2% of the time.

## Limits
Both ideas are known. The circle problem is the classic warning, and the bound is a standard one, often shortened to 3/n. The bound holds only for independent cases drawn from the same source. It says nothing about inputs that the source never produces, which is how the hidden ceiling escapes.

## Open questions
- Which restrictions on the possible rules are weak enough to be believable and still strong enough to make a few tests decisive?

## References
- [Noy (1996). A short solution of a problem in combinatorial geometry](https://doi.org/10.1080/0025570x.1996.11996383)
- [OEIS A000127](https://oeis.org/A000127), the sequence 1, 2, 4, 8, 16, 31
- [Hanley and Lippman-Hand (1983). If nothing goes wrong, is everything all right?](https://doi.org/10.1001/jama.1983.03330370053031)

<!-- foot -->
## Run the check

This program recomputes the numbers quoted here. [verify.py](verify.py), [saved results](results.json).

```bash
python studies/NKR-CEX-001/verify.py
```
<!-- /foot -->
