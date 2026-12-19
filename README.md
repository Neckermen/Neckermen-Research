![Neckermen Research archive](assets/research-en.svg)

[English](README.md) · [Português](README.pt-BR.md) · [Reproduce](guides/README.md) · [Discussions](https://github.com/Neckermen/Neckermen-Research/discussions) · [Cite](AUTHORS.md)

# Neckermen Research

## Can a different representation make the same data smaller?

This collection follows one question from raw bytes to audio samples. Every experiment has the same constraint. **The decoder must recover every original byte**, including the WAV metadata.

### 01 · Compression studies

| Study | Question | Evidence |
| :--- | :--- | :--- |
| [**BSL2** · Block transforms](compression/BSL2_RESEARCH.md) | Which of 24 reversible transforms helps Zstandard on a given block? | [8 files](compression/results.json) |
| [**BSL3** · Streaming](compression/BSL3_RESEARCH.md) | Can a small sample guide compression across larger blocks? | [11 files + 2 controls](compression/BSL3_RESEARCH.md#benchmarks) |
| [**BSA2** · Audio channels](compression/AUDIO_RESEARCH.md) | How much can nearby samples and channels predict? | [Predictor](compression/bsl_audio.py) |
| [**BSA3** · Periodic audio](compression/AUDIO_RESEARCH.md) | What changes when the predictor looks further back? | [6 WAV files](compression/audio_study_results.json) |

### 02 · What the results show

Across six PCM16 WAV files, BSA3 saved **135,456 bytes** over BSA2. FLAC still produced the smallest file in every comparison. The samples were reused during development, so the next useful test is a fresh set of recordings.

[View the comparison](compression/README.md#pcm16-audio)　·　[Run a first experiment](guides/README.md)　·　[Share a replication](CONTRIBUTING.md)

---

Maintained by [@Neckermen](https://github.com/Neckermen) · [Credits and citation](AUTHORS.md) · [Archive history](CHANGELOG.md)

**Coming from bsl-v2-research?** Run the original commands from [compression/](compression/). The [original layout](https://github.com/Neckermen/Neckermen-Research/tree/0aa6a7090c2bb538d9db67bb66f57db4f0b0a875) remains available.

[View the original animated cover](assets/cover.svg)
