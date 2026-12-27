[Neckermen Research](README.md) / **Archive history** · [Português](CHANGELOG.pt-BR.md)

## 27 December 2026 · New look and clearer experiments

- The [learning page](guides/LEARN.md) was rebuilt. The five experiments now show the thing itself: a dial, a hundred machines, two springs, a diary and a row of keys. Each one starts with a guess and ends with what was seen.
- The spring used to be drawn as a graph of position and speed, and the cost of a guess only as a number. Both were hard to understand without knowing the subject.
- The site has a new look built on the square of the number board. The top of each study takes the colour of its kind of evidence.
- Animations show a cause or a change. Those who ask their device for less motion see the final state at once.

## 27 December 2026 · Interactive notation

- Seventeen formulas in fifteen studies can be explored part by part, in words or with rigour. See [U(f, c) = 0](studies/NKR-HYP-001/README.md#foundation) and [the jump of a thousand steps](studies/NKR-PRP-004/README.md#proof).
- Each study explains its own letters, because the same letter means different things in different studies. Every example has its arithmetic checked by a program.
- Correction in NKR-EXP-005: the floor is about 12,984 bytes. The text said 12,983.

## 27 December 2026 · BSL5, public blind test and new fields

- **BSL5 joins the archive**, with its code, [report](compression/BSL5_RESEARCH.md) and [study](studies/NKR-EXP-007/README.md). BSL4, which had not been published, comes with it as part of the reader. Older formats did not change.
- [New study](studies/NKR-EXP-008/README.md) compares BSL5 with PAQ, cmix and specialised tools, on standard corpora and in a [blind test with public files](compression/corpus/PROTOCOL.md). The rule was published before the files were chosen.
- Two corrections in the BSL5 text: the `rapido` profile stores BSL4 records inside a BSL5 container, and each file carries the first 16 bytes of the SHA-256, not the whole hash.
- BSL5 now also runs on Linux. One of its tests only worked on Windows and was corrected. The bytes written did not change.
- [Every checking program was run again](guides/REPRODUCTIONS.md) in other environments. Two studies gave slightly different sizes with other versions of libraries. NKR-EXP-004 and NKR-EXP-005 now say so, and both sets of numbers are saved.
- Library versions are fixed, with the SHA-256 of each package.
- Two new fields: [computational physics](studies/NKR-PRP-007/README.md) and information theory, with [NKR-PRP-008](studies/NKR-PRP-008/README.md) and [NKR-PRP-009](studies/NKR-PRP-009/README.md). The results are known and the studies say so.
- New pages: [method](guides/METHOD.md), [learning by trying](guides/LEARN.md), [progress](guides/PROGRESS.md) and [reproductions](guides/REPRODUCTIONS.md).
- Pages, links, privacy, studies and compressors are checked automatically at every change.

## 26 December 2026 · Site security and stability

- Pages now carry a content policy: only this site's own scripts, styles, fonts and images load, and pages cannot send data elsewhere.
- The page no longer jumps while the interactive parts load.
- Menus and tables are clearly labelled for screen readers.

## 25 December 2026 · The archive becomes a laboratory

- Every study now has an identifier, a stated kind of evidence and the same structure in both languages. See [studies/](studies/).
- Eleven new studies in mathematics, statistics, algorithms, distributed systems and compression, plus two short notes. Most explain known results, and each one says so.
- Every new study comes with a program that recomputes its numbers.
- New website in [docs/](docs/), with search, filters and interactive demonstrations.
- NKR-HYP-001 moved from `mathematics/contextual-utility/` to [studies/NKR-HYP-001](studies/NKR-HYP-001/README.md). Its hypothesis, proofs and limits are unchanged.
- Two summaries were withdrawn because their data were not public and nobody else could check them. The archive now publishes only what a reader can verify.
- The original compression reports, code and measurements are unchanged.

## 24 December 2026 · Questions by field

Added two summaries of earlier trials, worked examples on coverage and missing data, and a bilingual HTML edition. Original measurements remain unchanged.

## December 2026 · Multidisciplinary index

The home page now leads with a bilingual subject index. The BSL and BSA work remains in its own section; no new experiments or measurements were published in this update.

## December 2026 · Bilingual archive

Refreshed the cover and navigation; added Portuguese versions of the guides and all three reports. Code, published measurements, and citation metadata are unchanged.

## December 2026 · Neckermen Research

The public collection moved from `bsl-v2-research` to `Neckermen-Research`. Run existing scripts inside [compression/](compression/). The original README is now [BSL2_RESEARCH.md](compression/BSL2_RESEARCH.md). The codec implementations, tests and measurement files are unchanged.

To update an existing clone, run the following only if `origin` points to the former Neckermen repository.

```bash
git remote get-url origin
git remote set-url origin https://github.com/Neckermen/Neckermen-Research.git
```

## Research milestones

| Snapshot | Contribution |
|---|---|
| [BSL5](compression/BSL5_RESEARCH.md) | A model that learns while it reads, deflate and JPEG inversion, proofs with unseen files |
| [BSL3](https://github.com/Neckermen/Neckermen-Research/tree/0aa6a7090c2bb538d9db67bb66f57db4f0b0a875) | Multiscale blocks, streaming and synthetic controls |
| [BSA2 and BSA3](https://github.com/Neckermen/Neckermen-Research/tree/60b28a9edd01f14369c58877e634b9e66cc43e16) | PCM16 prediction and comparison with FLAC |
| [BSL2](https://github.com/Neckermen/Neckermen-Research/tree/6a3edaed237857fbfbe1c6149a48a320518e0f0a) | Adaptive block transforms and exploratory measurements |
