![Neckermen Research — acervo independente de pesquisa](assets/cover.svg)

<p align="center"><a href="README.md">English</a>　·　<b>Português</b>　·　<a href="guides/README.md#português">Reproduzir</a>　·　<a href="https://github.com/Neckermen/Neckermen-Research/discussions">Fórum</a>　·　<a href="CITATION.cff">Citar</a></p>

## Os mesmos dados podem ocupar menos espaço se mudarmos a forma de representá-los?

O acervo acompanha essa pergunta dos bytes brutos às amostras de áudio. Em todos os experimentos, **cada byte do arquivo original precisa voltar intacto**, inclusive os metadados do WAV.

### Índice de pesquisas

| Estudo | Pergunta | Evidência |
| :--- | :--- | :--- |
| [**BSL2** · Transformações](compression/BSL2_RESEARCH.md) | Qual das 24 transformações reversíveis ajuda o Zstandard em cada bloco? | [8 arquivos](compression/results.json) |
| [**BSL3** · Fluxo de dados](compression/BSL3_RESEARCH.md) | Uma amostra pequena orienta a compactação de blocos maiores? | [11 arquivos e 2 controles](compression/BSL3_RESEARCH.md#benchmarks) |
| [**BSA2** · Canais de áudio](compression/AUDIO_RESEARCH.md) | Quanto conseguimos prever a partir dos canais e das amostras vizinhas? | [Código](compression/bsl_audio.py) |
| [**BSA3** · Periodicidade](compression/AUDIO_RESEARCH.md) | O que muda ao consultar amostras mais distantes? | [6 arquivos WAV](compression/audio_study_results.json) |

### Um resultado para investigar

Nos seis arquivos WAV PCM16, o BSA3 economizou **135.456 bytes** em relação ao BSA2. O FLAC gerou o menor arquivo em todas as comparações. Como essas gravações também foram usadas durante o desenvolvimento, o próximo teste útil é repetir a comparação com outras gravações.

[Ver comparação](compression/README.md#pcm16-audio)　·　[Executar o primeiro teste](guides/README.md#português)　·　[Compartilhar resultados](CONTRIBUTING.md)

---

Curadoria de [@Neckermen](https://github.com/Neckermen) · [Créditos e citação](AUTHORS.md) · [Histórico](CHANGELOG.md)

**Veio do bsl-v2-research?** Execute os comandos antigos dentro de [compression/](compression/). A [estrutura anterior](https://github.com/Neckermen/Neckermen-Research/tree/0aa6a7090c2bb538d9db67bb66f57db4f0b0a875) continua disponível. Os relatórios técnicos estão em inglês.
