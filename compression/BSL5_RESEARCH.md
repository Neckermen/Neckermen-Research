[Home](../README.md) · [Compression](README.md) · [Português](BSL5_RESEARCH.pt-BR.md)

# BSL5: a model that learns while it reads

BSL5 is an experimental lossless format. It describes each piece of a file as a program, its parameters and a residue, and it also reads BSL2, BSL3 and BSL4. Earlier versions are unchanged. BSL4 had not been published: [bsl_max.py](bsl_max.py) and [predictors.py](predictors.py) are added now because the reader and the comparisons depend on it.

The summary is in study [NKR-EXP-007](../studies/NKR-EXP-007/README.md).

## Usage

Requires Python 3.12 or newer and NumPy. The library for 64-bit Windows is included. On Linux and macOS, build it once with `./build_bsl5.sh`, which needs an installed Rust. Only Windows and Linux on 64-bit Intel and AMD processors were tested. In the `compression/` folder:

```bash
python bsl5.py compactar input.bin file.bsl5
python bsl5.py compactar --perfil maximo input.bin file.bsl5
python bsl5.py extrair file.bsl5 restored.bin
```

`compactar` compresses, `extrair` extracts and `--perfil` sets the profile. You can also drag a file onto `BSL5.cmd`. The command extracts and compares before it writes the result, and it never overwrites. For a folder, join it first with `tar -cf folder.tar folder`.

| Profile | What it does | When to use it |
|---|---|---|
| `leve` (light) | The most important contexts of each program | Large files |
| `padrao` (standard) | Nearly complete programs | Normal use |
| `maximo` (maximum) | Complete programs and a search for contexts for each file | Archiving once |
| `rapido` (fast) | BSL4 records, made with Zstandard, inside a BSL5 container | When only fast extraction matters |

`--linhas N` sets the number of threads. It changes the time and never the bytes written. `--autossuficiente` stores the programs in the file itself, without relying on the catalogue. The `rapido` profile and the older formats need libzstd.

### What is in the file

Every `.bsl5` file starts with the four letters `BSL5` and **the first 16 bytes of the SHA-256** of the original, not the whole 32-byte hash. Then comes a tree of pieces. Sixteen bytes are enough to reveal accidental damage. They do not prove who made the file.

The `rapido` profile does not produce a BSL4 file. It writes the same BSL5 header, and the content is a single piece of BSL4 records. An older BSL4 reader does not open it. If the records do not make the file smaller, the original bytes are stored.

## How it works

1. **Open.** Deflate streams (ZIP, PNG, gzip, PDF) and JPEG are undone when they can be rebuilt bit by bit. What the predicted generator does not explain is stored as a correction.
2. **Split.** Known headers and changes in behaviour divide the file. Raw sounds and images are taken out of other data and joined with those of the same format.
3. **Propose.** Cheap detectors suggest a period, row width, channels, recurrences and decimal places.
4. **Eliminate.** Plans run on short samples, and the best ones on longer samples.
5. **Encode.** The model predicts bit by bit, and an arithmetic coder stores the surprise.

The cost of a bit y is −log₂ p(y). Each context gives a vote xᵢ, as a logit, and the prediction is p = σ(Σ wᵢ·xᵢ), with a second layer that joins several sets of weights. After each bit, wᵢ receives rate·(y − p)·xᵢ. The reader repeats the arithmetic, so the weights are not stored.

For sounds, images and series, a recursive regression predicts the next value, and only the difference is stored. The arithmetic uses only IEEE operations in a fixed order, so the way back is exact.

The seven programs in the [catalogue](catalogo.py) are context formulas, with no training data, dictionary or learned weights. Storing them in the file itself cost 0.6% on the loose files.

## Benchmarks

Python 3.14.7, NumPy 2.5.5, Zstandard 1.5.7, Ryzen 9 5900XT, Windows 11. The files came from installed programs, chosen by a fixed rule. The code was frozen before each proof, and each one was opened only once.

| Proof | Files | Original | XZ 9e | BSL4 | BSL5 `padrao` | Against XZ | Against BSL4 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Loose files | 86 | 10,542,757 | 2,884,556 | 2,854,477 | **2,236,278** | −22.5% | −21.7% |
| Folders and packages | 28 | 29,909,431 | 10,488,204 | 10,082,411 | **4,784,748** | −54.4% | −52.5% |
| Programs and sound folders | 20 | 8,725,794 | 3,835,624 | 3,420,198 | **2,195,794** | −42.8% | −35.8% |

With equal weight for every file, the mean reduction against XZ is 25.6%, 45.5% and 27.9%.

All methods on the 86 loose files:

| Method | Bytes | BSL5 `padrao` against it |
|---|---:|---:|
| BSL5 `maximo` | 2,188,998 | |
| **BSL5 `padrao`** | **2,236,278** | |
| BSL5 `leve` | 2,359,599 | |
| BSL4 | 2,854,477 | −21.7% |
| XZ 9e | 2,884,556 | −22.5% |
| Brotli 11 | 2,963,598 | −24.5% |
| Zstandard 22 | 3,088,673 | −27.6% |
| BZip2 | 3,347,708 | −33.2% |
| BSL3 | 3,420,128 | −34.6% |
| BSL2 | 3,553,629 | −37.1% |

### Speed and memory

Six files, 33.7 MB in all: source code, sound, JPEG, PNG, a program and a library. One measurement per file, 8 threads, with other programs open on the machine.

| Method | Bytes | Compress, MB/s | Extract, MB/s | Peak memory, MB |
|---|---:|---:|---:|---:|
| BSL5 `maximo` | 8,559,036 | 0.14 | 0.67 | 1,307 |
| BSL5 `padrao` | 8,803,848 | 1.3 | 1.6 | 1,624 |
| BSL5 `leve` | 9,460,520 | 2.0 | 3.3 | 1,232 |
| BSL4 | 12,895,243 | 0.19 | 51 | 37 |
| XZ 9e | 13,070,704 | 2.9 | 59 | 226 |
| Zstandard 19 | 13,776,381 | 2.9 | 301 | 92 |

### What each proof showed

Defects appeared after each proof. Once they were fixed, those files counted as development data, and the next proof used others. The three rows of the first table therefore come from three moments of the code.

- **Before them**, a first round with other files and generated series showed that the period detector mistook multiples of the period for the period.
- **Loose files.** The command refused files that grow more than 64 times when opened, and very distant repetitions went unnoticed.
- **Folders and packages.** Only the first sound in a package was recognised.
- **Programs and sound folders.** Sounds with another block before the format were missed, and BSL4 won on one folder: 249,878 against 284,156 bytes. With the fix it fell to 106,795. **That last fix has not been through a new proof.**

The code published here gives 2,232,148, 4,614,834 and 1,841,079 bytes on the same files. Those figures no longer count as proof, because those files are the ones that exposed the defects.

### What each part contributes

Growth in size when one part is switched off, on files already known:

| Without this part | 59 loose files | 48 packages and programs |
|---|---:|---:|
| Opening deflate and JPEG | +26.6% | +81.2% |
| The chosen contexts, classic ones only | +12.6% | |
| One program per kind of data | +11.1% | |
| Numeric transforms | +7.7% | |
| Recursive regression | +4.8% | |
| Program for machine code | +2.7% | |
| Splitting by content | +1.0% | +11.5% |
| Joining raw sounds and images | 0 | +10.3% |

Empty cells were not measured. Each remaining part contributed up to 0.5%.

### What did not work

| Hypothesis | Result |
|---|---|
| Trained initial weights instead of equal ones | −0.02% to −0.05%: not worth making part of the format |
| Replacing a context's counts with the last byte seen | +2.1% |
| Training each set of weights on the error of the whole mixture | +5.8% |
| Sorting the members of a tar by extension | From −8.9% to +12.2%, with no cheap way to predict it |
| More pieces in the sample that chooses the plan | +0.02% to +0.05%, with losses of up to 4.5% |

## Verification

The published code passed 38 tests on Python 3.14 and 3.12, on Windows, and on Python 3.13, on Linux. On Linux one test failed at first: it hid the libzstd library in a way that only worked on Windows. The test was corrected and the format did not change. In a separate process, 762 files came back identical with the `leve` and `padrao` profiles, and 648 with `maximo`. The bytes written were the same with 1, 2, 5, 6 and 8 threads. About 86 thousand files damaged on purpose, in the new and older formats, led to a refusal or to the original, never to wrong data. This does not replace a security review.

## Limits

- Extraction is tens of times slower than XZ. For data read all the time, Zstandard is the right choice.
- Large files need 1.2 to 2 GB of memory. If it runs out, the process may end without a clear message.
- Brotli, WebP, GIF and Zstandard are not opened.
- PAQ and cmix, the closest relatives of BSL5, make smaller files. See the comparison in [NKR-EXP-008](../studies/NKR-EXP-008/README.md).
- The format is experimental: keep the original of anything that matters. The 16 bytes of the SHA-256 reveal damage and do not authenticate.
- The files of the three proofs are not redistributed, because they belong to installed programs. The [measurements](bsl5_results.json) give the type, size and SHA-256 of every input.

## Reproduction

In the `compression/` folder:

```bash
python -B -X utf8 -m unittest test_bsl5
python -B -X utf8 stress_bsl5.py 1 60
```

The first command runs the tests. The second builds random inputs for 60 seconds, checks the way back and damages the files. `build_bsl5.cmd`, or `build_bsl5.sh` outside Windows, rebuilds the [native library](bsl5_nucleo/src/lib.rs) with an installed Rust. The code and its comments are in Portuguese.

From the root, `python studies/NKR-EXP-007/verify.py` redoes the totals and percentages from the measurements.
