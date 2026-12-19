![Acervo Neckermen Research](assets/research-pt.svg)

[English](README.md) · [Português](README.pt-BR.md) · [Reprodução](guides/README.pt-BR.md) · [Fórum](https://github.com/Neckermen/Neckermen-Research/discussions) · [Como citar](AUTHORS.pt-BR.md)

# Neckermen Research

## Os mesmos dados podem ocupar menos espaço se mudarmos a forma de representá-los?

O acervo acompanha essa pergunta dos bytes brutos às amostras de áudio. Em todos os experimentos, **cada byte do arquivo original precisa voltar intacto**, inclusive os metadados do WAV.

### 01 · Estudos de compactação

| Estudo | Pergunta | Evidência |
| :--- | :--- | :--- |
| [**BSL2** · Transformações](compression/BSL2_RESEARCH.pt-BR.md) | Qual das 24 transformações reversíveis ajuda o Zstandard em cada bloco? | [8 arquivos](compression/results.json) |
| [**BSL3** · Fluxo de dados](compression/BSL3_RESEARCH.pt-BR.md) | Uma amostra pequena orienta a compactação de blocos maiores? | [11 arquivos e 2 controles](compression/BSL3_RESEARCH.pt-BR.md#medições) |
| [**BSA2** · Canais de áudio](compression/AUDIO_RESEARCH.pt-BR.md) | Quanto conseguimos prever a partir dos canais e das amostras vizinhas? | [Código](compression/bsl_audio.py) |
| [**BSA3** · Periodicidade](compression/AUDIO_RESEARCH.pt-BR.md) | O que muda ao consultar amostras mais distantes? | [6 arquivos WAV](compression/audio_study_results.json) |

### 02 · O que os resultados mostram

Nos seis arquivos WAV PCM16, o BSA3 economizou **135.456 bytes** em relação ao BSA2. O FLAC gerou o menor arquivo em todas as comparações. Como essas gravações também foram usadas durante o desenvolvimento, o próximo teste útil é repetir a comparação com outras gravações.

[Ver comparação](compression/README.pt-BR.md#áudio-pcm16)　·　[Executar o primeiro teste](guides/README.pt-BR.md)　·　[Compartilhar resultados](CONTRIBUTING.pt-BR.md)

---

Curadoria de [@Neckermen](https://github.com/Neckermen) · [Créditos e citação](AUTHORS.pt-BR.md) · [Histórico](CHANGELOG.pt-BR.md)

**Veio do bsl-v2-research?** Os comandos dos estudos agora são executados na [pasta de compactação](compression/). A [estrutura anterior](https://github.com/Neckermen/Neckermen-Research/tree/0aa6a7090c2bb538d9db67bb66f57db4f0b0a875) continua disponível.

[Ver a capa animada original](assets/cover.svg)
