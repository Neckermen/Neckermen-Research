<!-- head -->
[Archive](../../README.md) / NKR-EXP-004 / [Português](README.pt-BR.md)

# A bad sample in the middle

**What if the only part you look at is the odd one out?**

The wrong transform wins and the output grows almost sevenfold.

Measured. Original measurements of known techniques. Recorded on 24 December 2026.

<picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/figures/NKR-EXP-004-en-dark.svg"><img src="../../assets/figures/NKR-EXP-004-en-light.svg" alt="Only one position fools the sample"></picture>
<!-- /head -->

## Summary
BSL3 decides how to compress a block of about a million bytes by looking at 8,192 bytes in its middle. We put noise exactly there and left the rest untouched. The choice went wrong and the output grew from 8,420 to 57,260 bytes, almost seven times. Shift the noise by half a sample and the choice is right again.

## Problem
[NKR-EXP-003](../NKR-EXP-003/README.md) warned that ranking transforms on one central sample is a shortcut and not a guarantee. How badly can it fail, and how fragile is it?

## Foundation
The block holds the sequence i² + 3i + 1 as 64-bit integers, 1 MiB in all. Second differences turn it into a constant, so one transform compresses it to 100 bytes. We replaced 8,192 bytes with random noise at 23 different positions. For each one we compared the normal choice with a full test of all 30 transforms. The optional small-block mode was turned off to isolate the choice.

## Evidence
| Noise in the exact centre | Bytes |
|:--|--:|
| All 30 transforms tested | 8,420 |
| Default BSL3, with its small-block fallback | 13,147 |
| Central sample decides | 57,260 |
| Zstandard, level 3 | 394,666 |

Every output was decoded and matched the original.

## Results
Of the 23 positions, only the one covering the whole sample failed. At 4,096 bytes to either side, half of the sample is still clean, and that was enough to pick the right transform. In this test the shortcut is fragile only when the sample is completely unrepresentative.

The small-block fallback, on by default, recovers most of the loss, though it still ends 56% above the best choice.

## Limits
One synthetic block, built to provoke the failure. It shows that the failure exists and does not estimate how often real files trigger it. Exact sizes depend on the version of the Zstandard library. The numbers above are from 1.5.5. With 1.5.7 the failed case takes 57,213 bytes instead of 57,260, and the conclusion is the same. See the [reproductions](../../guides/REPRODUCTIONS.md).

## Open questions
- Would several small samples, spread over the block and with the same total size, avoid the failure without costing time on ordinary files?

## References
- [BSL3 code](../../compression/bsl3.py), function `select`
- [BSL3 report](../../compression/BSL3_RESEARCH.md)

<!-- foot -->
## Run the check

This program recomputes the numbers quoted here. [verify.py](verify.py), [saved results](results.json).

```bash
python studies/NKR-EXP-004/verify.py
```
<!-- /foot -->
