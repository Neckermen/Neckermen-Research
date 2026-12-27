[Archive](../README.md) · [Português](PROGRESS.pt-BR.md)

# How the project is going

Updated on 27 December 2026. What advanced, what failed and what comes next.

## What advanced most
**The BSL compression line.** Four versions compressed the same 86 files, whose original size was 10,542,757 bytes:

| Version | Bytes | Against XZ |
|:--|--:|--:|
| BSL2 | 3,553,629 | +23.2% |
| BSL3 | 3,420,128 | +18.6% |
| BSL4 | 2,854,477 | −1.0% |
| BSL5 | 2,236,278 | −22.5% |

The jump came from a change of idea. The first versions rearranged the bytes and called an existing compressor. [BSL5](../studies/NKR-EXP-007/README.md) predicts each bit from what it has already read.

In a [blind test with 67 public files](../studies/NKR-EXP-008/README.md), BSL5 stayed 41.1% below XZ. It is not the best in the world: PAQ made the smaller file in 55 of them. BSL5 won on PNG images and progressive JPEG, and it is over a hundred times faster than PAQ.

## What changed in the archive
- The archive now has studies in [computational physics](../studies/NKR-PRP-007/README.md) and [information theory](../studies/NKR-PRP-008/README.md).
- Formulas now explain themselves, part by part. Start with [this one](../studies/NKR-HYP-001/README.md).
- The [learning page](LEARN.md) has five interactive experiments.
- The [method](METHOD.md) is written down, and every program was [run again in other environments](REPRODUCTIONS.md).
- Tests, links and privacy are checked automatically at every change.

## What did not work
- Starting BSL5 with trained weights saved at most 0.05%. It was not worth it.
- Replacing the counts of a context with the last byte seen made files 2.1% larger.
- Two studies gave other sizes with other versions of libraries. The conclusions held, the numbers did not. Both were corrected.
- BSL5 is slow: it extracts tens of times more slowly than XZ.

## What comes next
- An expert review of the proofs and of BSL5. Nobody outside the project has done it yet.
- A larger public corpus, with household files and not only software packages.
- A security review of the BSL5 reader before anyone uses it with unknown files.
- An answer to the [open hypothesis](../studies/NKR-HYP-001/README.md) about pairs of operations that only work together.
