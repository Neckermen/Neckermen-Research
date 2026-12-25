<!-- head -->
[Acervo](../../README.pt-BR.md) / NKR-EXP-002 / [English](README.md)

# BSA: guardar só a surpresa

**Até onde uma previsão simples chega perto do FLAC?**

A 5,51% em seis gravações. O FLAC venceu em todas.

Medido. Medições próprias de técnicas conhecidas. Registrado em 24 de dezembro de 2026.

<picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/figures/NKR-EXP-002-pt-dark.svg"><img src="../../assets/figures/NKR-EXP-002-pt-light.svg" alt="Seis gravações de áudio"></picture>
<!-- /head -->

## Resumo
Em vez de comprimir o som diretamente, o BSA prevê cada amostra a partir das anteriores e guarda só os erros. A segunda versão, o BSA3, também procura repetições a distância. Em seis gravações, reduziu 30,43% em relação ao método geral BSL2. O FLAC, o formato de áudio estabelecido, ainda foi menor em todos os arquivos.

## Problema
Quanto da distância entre um compressor geral e um formato dedicado a áudio uma previsão simples consegue eliminar?

## Fundamentação
A previsão é uma soma ponderada de amostras anteriores, calculada com números inteiros para que o decodificador a repita exatamente. O erro guardado é tomado módulo 65.536, o que torna a etapa reversível para qualquer entrada. O BSA2 usa diferenças fixas e relações entre canais. O BSA3 acrescenta pesos ajustados e um atraso encontrado comparando o sinal com ele mesmo.

## Evidência
Tamanho total de seis arquivos WAV, que somam 3.330.796 bytes:

| Método | Bytes |
|:--|--:|
| **FLAC, nível 8** | **1.151.301** |
| BSA3 | 1.214.697 |
| BSA2 | 1.350.153 |
| BSL2 | 1.746.068 |

Todos os arquivos foram recuperados byte a byte.

## Resultados
A previsão ajustada e a busca de atrasos tiraram 10,03% do BSA2. O BSA3 ficou 5,51% acima do FLAC no total e perdeu em cada um dos seis arquivos.

## Limitações
Seis arquivos, usados também no desenvolvimento. Só WAV de 16 bits com um ou dois canais. Tempos de medição única. A busca do BSA3 é mais lenta que a do FLAC e a do BSA2.

## Questões abertas
- Quanto dos 5,51% restantes vem da forma de codificar os erros, e quanto vem da previsão?

## Referências
- [Relatório completo, com cada arquivo](../../compression/AUDIO_RESEARCH.pt-BR.md)
- [Medições](../../compression/audio_study_results.json) e código do [BSA2](../../compression/bsl_audio.py) e do [BSA3](../../compression/bsl_audio_final.py)
- [RFC 9639 (2024). Free Lossless Audio Codec](https://www.rfc-editor.org/rfc/rfc9639.html)
