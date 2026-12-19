[Neckermen Research](../README.md) / **Reproduction**　·　[Português](#português)

# First experiment

On Linux or WSL, use Python 3.12 or 3.13 with venv, NumPy and the system libzstd shared library. Debian and Ubuntu package the library as `libzstd1`. The audio comparison additionally uses the `flac` command. Use trusted local inputs only. These experimental decoders have not been security audited.

Start at the repository root. The smoke test compresses a copy of the BSL3 report in a temporary directory. A successful `cmp` prints nothing. It checks exact restoration, not compression performance.

## Português

No Linux ou WSL, use Python 3.12 ou 3.13 com venv e a biblioteca de sistema libzstd (`libzstd1` no Debian e no Ubuntu). O comando com pip instala o NumPy. Para comparar com o FLAC, instale também o utilitário `flac`. Use apenas arquivos locais de confiança.

Comece na raiz do repositório. O teste usa o próprio relatório como entrada e grava os resultados em uma pasta temporária. Se o comando `cmp` terminar sem mensagem e com código zero, a restauração foi exata.

```bash
cd compression
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
work=$(mktemp -d)
python bsl3.py encode BSL3_RESEARCH.md "$work/sample.bsl3"
python bsl3.py decode "$work/sample.bsl3" "$work/restored.md"
cmp BSL3_RESEARCH.md "$work/restored.md"
wc -c BSL3_RESEARCH.md "$work/sample.bsl3"
```

## Benchmarks

Stay in `compression/` and use the same shell. Replace `sample.wav` with a trusted PCM16 WAV. The first command runs on the bundled report. The second requires your own audio.

Ainda em `compression/`, use o mesmo terminal. O primeiro comando usa o relatório incluído. No segundo, substitua `sample.wav` pelo caminho de uma gravação WAV PCM16 sua.

```bash
python bench_bsl3.py BSL3_RESEARCH.md --output "$work/blocks.json"
python benchmark_audio.py sample.wav --output "$work/audio.json"
```

[Compare published results](../compression/README.md) · [Report a result / Compartilhar resultados](../CONTRIBUTING.md)
