[Início](../README.pt-BR.md) · [English](README.md)

# Três formas de revelar padrões nos dados

O BSL2 e o BSL3 reorganizam bytes antes de compactar. O BSL5 prevê cada bit a partir do que já leu. O BSA prevê amostras de áudio e codifica os erros de previsão. Todos precisam reconstruir o arquivo exatamente. Os conjuntos são diferentes: compare métodos **dentro** de cada tabela.

## BSL5, a versão mais recente

| Método | Bytes codificados em 86 arquivos | Implementação |
|---|---:|---|
| BSL5 `padrao` | 2.236.278 | [Codec com modelo](bsl5.py) |
| BSL4 | 2.854.477 | [Codec por blocos](bsl_max.py) |
| XZ preset 9e | 2.884.556 | [Medições](bsl5_results.json) |
| BSL3 | 3.420.128 | [Codec de fluxo](bsl3.py) |
| BSL2 | 3.553.629 | [Codec por blocos](bsl_v2.py) |

O BSL5 ficou 22,5% abaixo do XZ e extrai dezenas de vezes mais devagar. PAQ e cmix, da mesma família, fazem [arquivos menores](../studies/NKR-EXP-008/README.pt-BR.md).

[Estudo BSL5](BSL5_RESEARCH.pt-BR.md) · [Medições por arquivo](bsl5_results.json) · [Testes do BSL5](test_bsl5.py) · [Biblioteca nativa](bsl5_nucleo/src/lib.rs) · [Protocolo da prova cega](corpus/PROTOCOL.pt-BR.md)

## Dados gerais, BSL2 e BSL3

| Método | Bytes codificados em 11 arquivos | Implementação |
|---|---:|---|
| XZ preset 6 | 4,894,416 | [Medição](bench_bsl3.py) |
| BSL3 | 5,430,095 | [Codec de fluxo](bsl3.py) |
| BSL2 | 5,710,622 | [Codec por blocos](bsl_v2.py) |
| Zstandard level 3 | 6,375,114 | [Medição](bench_bsl3.py) |

No total, o BSL3 economizou 280.527 bytes em relação ao BSL2. No PNG, a saída cresceu 49 bytes. Os [resultados por arquivo](BSL3_RESEARCH.pt-BR.md#medições) mostram onde o trabalho a mais ajudou.

[Estudo BSL2](BSL2_RESEARCH.pt-BR.md) · [Medições históricas](results.json) · [Estudo BSL3](BSL3_RESEARCH.md) · [Testes do BSL2](test_bsl.py) · [Testes do BSL3](test_bsl3.py)

## Áudio PCM16

| Método | Bytes codificados em 6 WAVs | Implementação |
|---|---:|---|
| FLAC -8 | 1,151,301 | [Comparação de referência](benchmark_audio.py) |
| BSA3 | 1,214,697 | [Previsão periódica](bsl_audio_final.py) |
| BSA2 | 1,350,153 | [Previsão por canais](bsl_audio.py) |
| BSL2 | 1,746,068 | [Referência genérica](bsl_v2.py) |

[Estudo de áudio](AUDIO_RESEARCH.pt-BR.md) · [Medições dos seis arquivos](audio_study_results.json) · [Testes anteriores](audio_extra.json)

### Faça o teste

Use o [guia de reprodução](../guides/README.pt-BR.md) para comparar os bytes de uma entrada local. As amostras históricas não acompanham o acervo. Confira os hashes das entradas antes de comparar uma nova medição com a anterior.
