[Início](../README.pt-BR.md) · [English](README.md)

# Reproduza o primeiro experimento

No Linux ou WSL, use Python 3.12, 3.13 ou 3.14 com suporte a venv e a biblioteca libzstd (`libzstd1` no Debian e Ubuntu). O pip instala o NumPy. A comparação de áudio usa também o comando `flac`. Use arquivos locais de confiança: os decodificadores experimentais não passaram por auditoria de segurança.

Na raiz do repositório, rode os comandos abaixo. O teste usa o relatório como entrada; `cmp` sem saída e com código zero confirma a restauração byte a byte. Isso verifica correção, não desempenho.

```bash
cd compression
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --require-hashes -r requirements.txt
python -m unittest -v
work=$(mktemp -d)
python bsl3.py encode BSL3_RESEARCH.md "$work/sample.bsl3"
python bsl3.py decode "$work/sample.bsl3" "$work/restored.md"
cmp BSL3_RESEARCH.md "$work/restored.md"
wc -c BSL3_RESEARCH.md "$work/sample.bsl3"
```

## Medições

Ainda em `compression/`, use o mesmo terminal. O primeiro comando mede o relatório incluído. Para o segundo, substitua `sample.wav` por um WAV PCM16 local de confiança.

```bash
python bench_bsl3.py BSL3_RESEARCH.md --output "$work/blocks.json"
python benchmark_audio.py sample.wav --output "$work/audio.json"
```

[Resultados publicados](../compression/README.pt-BR.md) · [Como compartilhar uma reprodução](../CONTRIBUTING.pt-BR.md)
