<!-- head -->
[Acervo](../../README.pt-BR.md) / NKR-EXP-001 / [English](README.md)

# BSL2: um arquivo, 24 disfarces

**Reorganizar bytes ajuda um compressor geral?**

Sim contra o Zstandard, por 11,85%. Não contra o XZ nem, em áudio, contra o FLAC.

Medido. Medições próprias de técnicas conhecidas. Registrado em 24 de dezembro de 2026.

<picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/figures/NKR-EXP-001-pt-dark.svg"><img src="../../assets/figures/NKR-EXP-001-pt-light.svg" alt="Oito arquivos reais"></picture>
<!-- /head -->

## Resumo
O BSL2 reorganiza os bytes de um arquivo de 24 maneiras reversíveis, comprime cada versão e fica com a menor. Em oito arquivos reais, superou em 11,85% o compressor geral em que se apoia. Perdeu do XZ por 14,87% e, nas duas gravações de áudio, o FLAC foi muito melhor.

## Problema
Os mesmos bytes, vistos por relações aritméticas diferentes, podem revelar padrões que um compressor geral não percebe, com o original sempre recuperado exatamente?

## Fundamentação
O arquivo é cortado em blocos de 65.536 bytes. Cada bloco é testado com 24 transformações reversíveis: agrupar bits ou bytes por posição, XOR com a palavra anterior, diferenças entre vizinhos e combinações dessas. Cada versão passa pelo Zstandard no nível 3 e a menor é guardada, ou o bloco original se nada ajudar. Todos os cabeçalhos entram na conta.

## Evidência
Tamanho total de oito arquivos reais, que somam 17.282.049 bytes:

| Método | Bytes |
|:--|--:|
| XZ, nível 6 | 4.338.632 |
| **BSL2** | **4.983.832** |
| Zstandard, nível 9 | 5.278.203 |
| Zstandard, nível 3 | 5.654.046 |
| Zstandard, nível 3, mesmos blocos | 5.896.140 |

## Resultados
O ganho veio principalmente de duas gravações de áudio, em que as diferenças entre amostras vizinhas funcionam bem. Em um CSV, um código Python e um PDF, nenhuma transformação ajudou, e o BSL2 guardou exatamente o mesmo que a referência em blocos.

## Limitações
Os oito arquivos são uma amostra pequena e de conveniência. O FLAC produziu 645.287 e 87.348 bytes nas duas gravações, contra 920.279 e 163.630 do BSL2. Os tempos foram observações únicas. O decodificador é um protótipo de pesquisa para arquivos confiáveis.

## Questões abertas
- Os ganhos se mantêm em uma coleção padrão de arquivos escolhida por outra pessoa?

## Referências
- [Relatório completo, com cada arquivo e seu hash](../../compression/BSL2_RESEARCH.pt-BR.md)
- [Medições](../../compression/results.json) e [código](../../compression/bsl_v2.py)
- [Masui et al. (2015). A compression scheme for radio data in high performance computing](https://doi.org/10.1016/j.ascom.2015.07.002)
