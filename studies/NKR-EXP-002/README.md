<!-- head -->
[Archive](../../README.md) / NKR-EXP-002 / [Português](README.pt-BR.md)

# BSA: storing only the surprise

**How close can simple prediction get to FLAC?**

Within 5.51% on six recordings. FLAC won on every one.

Measured. Original measurements of known techniques. Recorded on 24 December 2026.

<picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/figures/NKR-EXP-002-en-dark.svg"><img src="../../assets/figures/NKR-EXP-002-en-light.svg" alt="Six audio recordings"></picture>
<!-- /head -->

## Summary
Instead of compressing sound directly, BSA predicts each sample from the previous ones and stores only the errors. The second version, BSA3, also looks for repetition at a distance. On six recordings it cut 30.43% from the general method BSL2. FLAC, the established audio format, was still smaller on every file.

## Problem
How much of the gap between a general compressor and a dedicated audio format can simple prediction close?

## Foundation
A prediction is a weighted sum of earlier samples, computed with whole numbers so that the decoder repeats it exactly. The stored error is taken modulo 65,536, which makes the step reversible for every input. BSA2 uses fixed differences and relations between channels. BSA3 adds fitted weights and a lag found by comparing the signal with itself.

## Evidence
Total size of six WAV files, 3,330,796 bytes in all:

| Method | Bytes |
|:--|--:|
| **FLAC, level 8** | **1,151,301** |
| BSA3 | 1,214,697 |
| BSA2 | 1,350,153 |
| BSL2 | 1,746,068 |

Every file was restored byte for byte.

## Results
Fitted prediction and lag search took 10.03% off BSA2. BSA3 stayed 5.51% above FLAC in total and lost on each of the six files.

## Limits
Six files, also used during development. Only 16-bit WAV with one or two channels. Single timings. BSA3 searches more slowly than FLAC and BSA2.

## Open questions
- How much of the remaining 5.51% comes from the way errors are coded, and how much from the prediction?

## References
- [Full report, with every file](../../compression/AUDIO_RESEARCH.md)
- [Measurements](../../compression/audio_study_results.json) and code for [BSA2](../../compression/bsl_audio.py) and [BSA3](../../compression/bsl_audio_final.py)
- [RFC 9639 (2024). Free Lossless Audio Codec](https://www.rfc-editor.org/rfc/rfc9639.html)
