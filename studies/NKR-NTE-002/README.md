<!-- head -->
[Archive](../../README.md) / NKR-NTE-002 / [Português](README.pt-BR.md)

# Missing is not zero

**Does a missing fee count as zero?**

No. Report the known sum with its coverage, or give an interval.

Worked example. Known result, rederived or explained here. Recorded on 24 December 2026.
<!-- /head -->

## Summary
Three blocks of a ledger report fees of 4, unknown and 6. The total is not 10. It is 10 plus something that nobody recorded. Treating “unknown” as zero turns a gap in the data into a false fact.

## Problem
How should a total be reported when some of its parts are missing?

## Foundation
A recorded zero is a measurement. A missing value is the absence of one. Many programs store both as 0, and after that nothing can tell them apart.

## Results
| If the missing fee is | The total is |
|--:|--:|
| 0 | 10 |
| 5 | 15 |

Both totals fit what was observed. An honest report gives the sum of what is known together with its coverage: “10 units, from 2 of 3 blocks”.

If fees are known to lie between 0 and some maximum m, the total lies between 10 and 10 + m. That interval uses everything we know and invents nothing.

## Limits
The numbers are illustrative. Filling the gap with an average can be reasonable, but only if the reason for the gap has nothing to do with the value. A block that fails to report because its fee was unusual breaks that assumption.

## References
- [Rubin (1976). Inference and missing data](https://doi.org/10.1093/biomet/63.3.581)

<!-- foot -->
## Run the check

This program recomputes the numbers quoted here. [verify.py](verify.py), [saved results](results.json).

```bash
python studies/NKR-NTE-002/verify.py
```
<!-- /foot -->
