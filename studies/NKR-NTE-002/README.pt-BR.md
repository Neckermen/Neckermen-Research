<!-- head -->
[Acervo](../../README.pt-BR.md) / NKR-NTE-002 / [English](README.md)

# Ausente não é zero

**Uma taxa ausente vale zero?**

Não. Informe a soma conhecida com a cobertura, ou dê um intervalo.

Exemplo. Resultado conhecido, deduzido de novo ou explicado aqui. Registrado em 24 de dezembro de 2026.
<!-- /head -->

## Resumo
Três blocos de um registro informam taxas de 4, desconhecida e 6. O total não é 10. É 10 mais alguma coisa que ninguém registrou. Tratar “desconhecido” como zero transforma uma lacuna nos dados em um fato falso.

## Problema
Como informar um total quando faltam algumas de suas partes?

## Fundamentação
Um zero registrado é uma medição. Um valor ausente é a falta dela. Muitos programas guardam os dois como 0 e, depois disso, nada mais os distingue.

## Resultados
| Se a taxa ausente é | O total é |
|--:|--:|
| 0 | 10 |
| 5 | 15 |

Os dois totais são compatíveis com o que foi observado. Um relato honesto dá a soma do que se conhece junto com a cobertura: “10 unidades, de 2 dos 3 blocos”.

Se as taxas ficam sempre entre 0 e um máximo m, o total está entre 10 e 10 + m. Esse intervalo usa tudo o que sabemos e não inventa nada.

## Limitações
Os números são ilustrativos. Preencher a lacuna com uma média pode ser razoável, mas só se o motivo da ausência não tiver relação com o valor. Um bloco que deixou de informar porque a taxa era incomum quebra essa hipótese.

## Referências
- [Rubin (1976). Inference and missing data](https://doi.org/10.1093/biomet/63.3.581)

<!-- foot -->
## Rodar a verificação

Este programa recalcula os números citados aqui. [verify.py](verify.py), [resultados salvos](results.json).

```bash
python studies/NKR-NTE-002/verify.py
```
<!-- /foot -->
