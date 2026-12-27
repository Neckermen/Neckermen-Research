<!-- head -->
[Acervo](../../README.pt-BR.md) / NKR-EXP-004 / [English](README.md)

# Uma amostra ruim no meio

**E se a única parte que você olha for a exceção?**

A transformação errada vence e a saída cresce quase sete vezes.

Medido. Medições próprias de técnicas conhecidas. Registrado em 24 de dezembro de 2026.

<picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/figures/NKR-EXP-004-pt-dark.svg"><img src="../../assets/figures/NKR-EXP-004-pt-light.svg" alt="Só uma posição engana a amostra"></picture>
<!-- /head -->

## Resumo
O BSL3 decide como comprimir um bloco de cerca de um milhão de bytes olhando 8.192 bytes no meio dele. Colocamos ruído exatamente ali e deixamos o resto intacto. A escolha deu errado e a saída cresceu de 8.420 para 57.260 bytes, quase sete vezes mais. Deslocando o ruído meia amostra, a escolha volta a ser certa.

## Problema
O [NKR-EXP-003](../NKR-EXP-003/README.pt-BR.md) avisou que classificar transformações por uma amostra central é um atalho, não uma garantia. Quanto ele pode errar, e quão frágil é?

## Fundamentação
O bloco contém a sequência i² + 3i + 1 em inteiros de 64 bits, 1 MiB no total. As segundas diferenças a transformam em uma constante, então uma das transformações a comprime em 100 bytes. Trocamos 8.192 bytes por ruído aleatório em 23 posições diferentes. Em cada uma, comparamos a escolha normal com o teste completo das 30 transformações. O modo opcional de blocos pequenos foi desligado para isolar a escolha.

## Evidência
| Ruído exatamente no centro | Bytes |
|:--|--:|
| As 30 transformações testadas | 8.420 |
| BSL3 padrão, com a alternativa de blocos pequenos | 13.147 |
| A amostra central decide | 57.260 |
| Zstandard, nível 3 | 394.666 |

Todas as saídas foram decodificadas e coincidiram com o original.

## Resultados
Das 23 posições, só falhou a que cobre a amostra inteira. A 4.096 bytes para qualquer lado, metade da amostra continua limpa, e isso bastou para escolher a transformação certa. Neste teste, o atalho só é frágil quando a amostra é totalmente enganosa.

A alternativa de blocos pequenos, ligada por padrão, recupera a maior parte da perda, mas ainda termina 56% acima da melhor escolha.

## Limitações
Um único bloco sintético, construído para provocar a falha. Ele mostra que a falha existe e não estima com que frequência arquivos reais a provocam. Os tamanhos exatos dependem da versão da biblioteca Zstandard. Os números acima são da 1.5.5. Com a 1.5.7, o caso que falha ocupa 57.213 bytes em vez de 57.260, e a conclusão é a mesma. Veja as [reproduções](../../guides/REPRODUCTIONS.pt-BR.md).

## Questões abertas
- Várias amostras pequenas, espalhadas pelo bloco e com o mesmo tamanho total, evitariam a falha sem custar tempo em arquivos comuns?

## Referências
- [Código do BSL3](../../compression/bsl3.py), função `select`
- [Relatório do BSL3](../../compression/BSL3_RESEARCH.pt-BR.md)

<!-- foot -->
## Rodar a verificação

Este programa recalcula os números citados aqui. [verify.py](verify.py), [resultados salvos](results.json).

```bash
python studies/NKR-EXP-004/verify.py
```
<!-- /foot -->
