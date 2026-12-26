[Neckermen Research](README.md) / **Archive history** · [Português](CHANGELOG.pt-BR.md)

## 25 December 2026 · BSL5

- New version of BSL, with a model that predicts every bit and opens ZIP, PNG and JPEG from the inside. See [study NKR-EXP-007](studies/NKR-EXP-007/README.md) and the [full report](compression/BSL5_RESEARCH.md).
- BSL4, which had not been published, is included as part of the reader.
- BSL2, BSL3, BSA2 and BSA3 are unchanged. BSL5 reads BSL2, BSL3 and BSL4.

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
