[Neckermen Research](../README.md) / **Lossless compression** · [Português](README.pt-BR.md)

# Three ways to expose a pattern

BSL2 and BSL3 rearrange bytes before compression. BSL5 predicts every bit from what it has already read. BSA predicts audio samples and encodes the errors. All of them must preserve the original file exactly. The tables below summarize different datasets, so compare methods **within** each table.

## BSL5, the latest version

| Method | Encoded bytes across 86 files | Implementation |
|---|---:|---|
| BSL5 `padrao` | 2,236,278 | [Model-based codec](bsl5.py) |
| BSL4 | 2,854,477 | [Block codec](bsl_max.py) |
| XZ preset 9e | 2,884,556 | [Measurements](bsl5_results.json) |
| BSL3 | 3,420,128 | [Streaming codec](bsl3.py) |
| BSL2 | 3,553,629 | [Block codec](bsl_v2.py) |

BSL5 finished 22.5% below XZ and extracts tens of times more slowly. PAQ and cmix, of the same family, make [smaller files](../studies/NKR-EXP-008/README.md).

[BSL5 study](BSL5_RESEARCH.md) · [Per-file measurements](bsl5_results.json) · [BSL5 tests](test_bsl5.py) · [Native library](bsl5_nucleo/src/lib.rs) · [Blind test protocol](corpus/PROTOCOL.md)

## General data, BSL2 and BSL3

| Method | Encoded bytes across 11 files | Implementation |
|---|---:|---|
| XZ preset 6 | 4,894,416 | [Benchmark](bench_bsl3.py) |
| BSL3 | 5,430,095 | [Streaming codec](bsl3.py) |
| BSL2 | 5,710,622 | [Block codec](bsl_v2.py) |
| Zstandard level 3 | 6,375,114 | [Benchmark](bench_bsl3.py) |

BSL3 saved 280,527 bytes over BSL2 in aggregate. On the PNG it grew by 49 bytes. The [per-file results](BSL3_RESEARCH.md#benchmarks) show where the extra work helped.

[BSL2 study](BSL2_RESEARCH.md) · [Historical measurements](results.json) · [BSL3 study](BSL3_RESEARCH.md) · [BSL2 tests](test_bsl.py) · [BSL3 tests](test_bsl3.py)

## PCM16 audio

| Method | Encoded bytes across 6 WAV files | Implementation |
|---|---:|---|
| FLAC -8 | 1,151,301 | [Reference comparison](benchmark_audio.py) |
| BSA3 | 1,214,697 | [Periodic prediction](bsl_audio_final.py) |
| BSA2 | 1,350,153 | [Channel prediction](bsl_audio.py) |
| BSL2 | 1,746,068 | [Generic baseline](bsl_v2.py) |

[Audio study](AUDIO_RESEARCH.md) · [Six-file measurements](audio_study_results.json) · [Earlier checks](audio_extra.json)

### Try it

Use the [reproduction guide](../guides/README.md) to run a byte comparison with a small local input. The historical datasets are not bundled. Compare input hashes before treating a new measurement as a replication.
