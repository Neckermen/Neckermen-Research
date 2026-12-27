[Compression](../README.md) · [Português](PROTOCOL.pt-BR.md)

# Blind test of BSL5 on public files

This protocol was published before any test file was chosen or opened.

## Why it is blind

- The BSL5 code was published on 26 December 2026 at 02:22 UTC. Since then only comments, library loading on Linux and the removal of functions the format does not use have changed. The bytes written are the same. The SHA-256 of the files used are in [frozen.sha256](frozen.sha256).
- The files come from packages uploaded to PyPI after that moment.
- The order of the packages depends on the identifier of the commit that publishes this protocol, which did not exist when the rules were written.

## Selection rule

1. Take the 6,000 most recently changed PyPI projects and sort them by the SHA-256 of `commit identifier + project name`.
2. In each project, use the first package of up to 20 MB uploaded after the freeze, preferring `.whl`.
3. From each package, take at most one file per type, from 16 KiB to 2 MiB, also in SHA-256 order. The package itself counts as one type.
4. Stop at eight files of each type or after 1,500 projects. An incomplete type stays incomplete and is reported.
5. Repeated contents and files from earlier BSL5 measurements are left out.

The nine types are program, code, text, data, PNG, JPEG, sound, font and package. The program [build_corpus.py](build_corpus.py) applies the rule.

## What will be measured

The size, with the round trip checked byte by byte, in BSL5 `padrao` and `maximo`, BSL4, XZ 9e, Zstandard 22, Brotli 11, BZip2 9, paq8px -8, ZPAQ -m5 and precomp with XZ. JPEG XL enters only for JPEG files, and FLAC only for WAV files. The program is [compare.py](../compare.py).

Questions, in order:

1. Is the BSL5 `padrao` total below the XZ 9e total?
2. Is the BSL5 `padrao` total below the paq8px -8 total?
3. For each type, does BSL5 beat the specialised tool?

## Commitments

- The test is opened only once. The code does not change between choosing the files and the result.
- Every result is published, favourable or not.
- If a method fails to restore a file, the failure is published.

## Limits known in advance

A new package may contain old files copied from earlier versions. PyPI represents software projects, not household files. There are few files per type.
