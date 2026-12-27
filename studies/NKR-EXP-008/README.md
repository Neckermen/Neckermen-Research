<!-- head -->
[Archive](../../README.md) / NKR-EXP-008 / [Português](README.pt-BR.md)

# BSL5 against its strongest rivals

**How does BSL5 compare with PAQ, cmix and specialised tools?**

PAQ makes smaller files in most cases. BSL5 wins on PNG images and progressive JPEG, and is over a hundred times faster.

Measured. Original measurements of known techniques. Recorded on 27 December 2026.

<picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/figures/NKR-EXP-008-en-dark.svg"><img src="../../assets/figures/NKR-EXP-008-en-light.svg" alt="BSL5 file size against the best PAQ result"></picture>
<!-- /head -->

## Summary
BSL5 belongs to the same family as PAQ and cmix, the reference programs for small files. We compared them on two standard corpora, and BSL5 with PAQ on 67 public files chosen by a rule published beforehand. PAQ predicts better: it made the smaller file in 55 of the 67 cases. BSL5 won where it opens a format that PAQ does not, or opens it better: PNG and progressive JPEG. It is also over a hundred times faster.

## Problem
Study [NKR-EXP-007](../NKR-EXP-007/README.md) left out the closest relatives of BSL5 and used private files. How does it do against them, on files anyone can download?

## Foundation
All these programs predict one bit at a time and mix many guesses. PAQ and cmix use many more guesses per bit, so they take much longer. Specialised tools know a single format: JPEG XL repacks JPEG images and FLAC stores sound. A file already compressed must first be opened and later rebuilt exactly, and each program can open different things.

## Evidence
**Blind test.** The [protocol](../../compression/corpus/PROTOCOL.md) was published first. The identifier of that commit, `88e6de4`, then decided the order of the files. The history was rewritten on 27 December 2026, with no change to the files, so the same commit is now [7a8b5c4](https://github.com/Neckermen/Neckermen-Research/commit/7a8b5c49bf0201bcd38327e32d2f358eca202b0d). The original identifier stays in the manifest, but the history alone no longer proves that it came before the choice. Sizes in bytes, 67 files, 15,525,303 originally:

| Program | Bytes | BSL5 against it |
|:--|--:|--:|
| BSL5 `maximo` | 5,507,946 | |
| **BSL5 `padrao`** | **5,649,513** | |
| paq8px v218, -8 | 5,746,090 | −1.7% |
| precomp, then XZ | 7,856,480 | −28.1% |
| ZPAQ, -m5 | 9,326,970 | −39.4% |
| XZ, preset 9e | 9,585,204 | −41.1% |
| Brotli 11 | 9,603,094 | −41.2% |
| Zstandard 22 | 9,819,308 | −42.5% |

**Standard corpora.** Rows marked "published" are the authors' own numbers. The others were measured here.

| Corpus and program | Bytes | BSL5 against it |
|:--|--:|--:|
| Canterbury, BSL5 `padrao` | 353,255 | |
| Canterbury, paq8px v218 -8 | 301,464 | +17.2% |
| Canterbury, cmix v21, published | 291,395 | +21.2% |
| Canterbury, XZ 9e | 493,080 | −28.4% |
| Silesia, BSL5 `padrao` | 35,567,209 | |
| Silesia, paq8px v218 -12L, published | 27,541,219 | +29.1% |
| Silesia, precomp and cmix v21, published | 28,261,094 | +25.9% |
| Silesia, XZ 9e | 48,456,004 | −26.6% |

Every file measured here was restored byte for byte. In the blind test, paq8px ran on GitHub's machines. Everything else ran both here and there, and all sizes matched. Our paq8px total on Canterbury is the same that its authors publish.

## Results
**The small lead over paq8px is misleading.** It comes from the PNG files alone. Without them, BSL5 is 13.3% larger.

**A fairer rival changes the picture.** paq8px reopens a PNG only when it can remake it with the usual zlib library, and here it barely shrank them. So, after the test, we let precomp open the files first and gave the result to paq8px. Taking the better of the two for each file, PAQ is ahead overall: BSL5 is 9.3% larger in the 66 files measured. On PNG, BSL5 is still 28.9% smaller and wins in all 7.

**On JPEG, opening decides.** In the 5 ordinary JPEG files, which both open, paq8px wins every time, by 3.5% in total. In the 3 progressive ones, which it stores almost as they are, BSL5 is 20.1% smaller.

**Against specialised tools, BSL5 won.** It was 11.1% smaller than JPEG XL on 8 JPEG files and 28.5% smaller than FLAC on 3 sounds. Those tools were made to open quickly, which BSL5 does not do.

**Time.** Compressing and restoring Canterbury took 5.6 seconds with BSL5, 2.4 with XZ and 766 with paq8px, on the same machine with two threads.

## Limits
There are at most eight files of each type and only three sounds, too few to generalise. PyPI holds software, not household files. cmix asks for 32 GB of memory and did not fit in our machine, so its numbers are the published ones. The authors' Silesia numbers for paq8px use a stronger setting than the one we ran. The combination of precomp and paq8px was not in the protocol, and it was not measured for png-4, which opens into a very large content. A new package may contain old files.

## Open questions
- How much would BSL5 gain with more guesses per bit, and at what cost in time?
- If paq8px could open these PNG files as images, would it win there too?

## References
- [Protocol](../../compression/corpus/PROTOCOL.md), [list of files](../../compression/corpus/manifest.json) and [size of every file](../../compression/comparison_results.json)
- [paq8px, with the authors' benchmarks](https://github.com/hxim/paq8px)
- [B. Knoll. cmix, with the author's benchmarks](https://www.byronknoll.com/cmix.html)
- [Precomp](https://github.com/schnaader/precomp-cpp), [ZPAQ](https://github.com/zpaq/zpaq), [Canterbury corpus](https://github.com/pfalcon/canterbury-corpus) and [Silesia corpus](https://github.com/MiloszKrajewski/SilesiaCorpus)

<!-- foot -->
## Run the check

This program recomputes the numbers quoted here. [verify.py](verify.py), [saved results](results.json).

```bash
python studies/NKR-EXP-008/verify.py
```
<!-- /foot -->
