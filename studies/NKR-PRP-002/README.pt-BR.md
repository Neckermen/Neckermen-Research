<!-- head -->
[Acervo](../../README.pt-BR.md) / NKR-PRP-002 / [English](README.md)

# Multiplicar não leva a lugares novos

**Que números dá para construir somando e multiplicando?**

A partir de inteiros positivos, exatamente os que já se constroem só com somas.

Demonstrado. Resultado elementar, sem reivindicar prioridade. Registrado em 24 de dezembro de 2026.

<picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/figures/NKR-PRP-002-pt-dark.svg"><img src="../../assets/figures/NKR-PRP-002-pt-light.svg" alt="Números alcançáveis a partir de 6, 10 e 15"></picture>
<!-- /head -->

## Resumo
Comece com alguns números inteiros positivos e combine-os quantas vezes quiser, somando e multiplicando. A multiplicação parece capaz de levar a lugares novos. Nunca leva: todo número que você alcança já podia ser alcançado só com somas. A partir de 3 e 5, os únicos números fora de alcance são 1, 2, 4 e 7.

## Problema
Dados os números iniciais, as sementes, quais números podem ser construídos com somas e produtos, em qualquer quantidade? Dá para saber que um alvo é impossível sem fazer a busca?

## Fundamentação
Seja S um conjunto de inteiros positivos. Escreva ⟨S⟩ para todas as somas de um ou mais elementos de S, com repetição. Quando os elementos de S não têm divisor comum além de 1, ⟨S⟩ junto com o 0 é chamado de semigrupo numérico, e só faltam nele finitos números.

## Demonstração
**Proposição.** Os números alcançáveis a partir de S por somas e produtos são exatamente ⟨S⟩.

Tudo em ⟨S⟩ é alcançável, pois somas são permitidas. No outro sentido, basta ver que ⟨S⟩ já é fechado para as duas operações. A soma de duas somas de sementes é uma soma de sementes. Para o produto, sejam a e b em ⟨S⟩. Então a·b = b + b + … + b, com a parcelas, e isso também é uma soma de sementes. ∎

<!-- formula: product -->
<details>
<summary>Entender esta fórmula: <code>a·b = b + b + … + b</code></summary>

**Em palavras.** Multiplicar a por b é o mesmo que somar b, a vezes.

| Parte | Básico | Técnico |
|:--|:--|:--|
| `a` Quantas vezes | Um número que já foi construído. Aqui ele diz quantas vezes somar. | Inteiro positivo em ⟨S⟩. O argumento falha com negativos e frações. |
| `·` Vezes | Multiplique. O ponto evita confusão com a letra x. | Multiplicação de números. |
| `b` O número repetido | Outro número que já foi construído. É ele que vai sendo somado. | Elemento de ⟨S⟩, ou seja, já é uma soma de sementes. |
| `=` Igual | Os dois lados têm o mesmo valor. | Igualdade: as duas expressões denotam o mesmo valor, nas condições ditas no texto. |
| `b + b + … + b` Soma repetida | O número b somado a vezes. As reticências são as parcelas do meio. | Soma com a parcelas, cada uma em ⟨S⟩. Logo o produto também está em ⟨S⟩. |

**Com números.** Com a = 3 e b = 5: 3 · 5 = 5 + 5 + 5 = 15.

</details>
<!-- /formula -->

**Duas consequências.** Se g divide todas as sementes, divide tudo o que é alcançável, então 7 é impossível a partir de 2, 4 e 6. Se as sementes não têm divisor comum, todo número a partir de certo ponto é alcançável. Para duas sementes a e b assim, a última lacuna é a·b − a − b, um resultado clássico.

## Resultados
| Sementes | Números nunca alcançados |
|:--|:--|
| 3, 5 | 1, 2, 4, 7 |
| 6, 10, 15 | 1, 2, 3, 4, 5, 7, 8, 9, 11, 13, 14, 17, 19, 23, 29 |
| 2, 4, 6 | todos os ímpares |

Um programa independente, que de fato aplica as duas operações, concordou com a proposição em todos os 575 conjuntos de até três sementes entre 1 e 15, conferidos até 200.

## Limitações
O argumento precisa de inteiros positivos. Só com −2, as somas dão apenas pares negativos, enquanto (−2)·(−2) = 4. A partir de 1/2, o produto 1/4 não é soma de metades. A proposição também não diz quantos passos um alvo exige, e nisso a multiplicação ajuda.

A prova tem duas linhas e os ingredientes são conhecidos. Não encontramos este enunciado exato na nossa busca e não reivindicamos prioridade.

## Questões abertas
- Para um dado conjunto de sementes, quanto as construções encurtam quando produtos são permitidos?

## Referências
- [Rosales and García-Sánchez (2009). Numerical semigroups](https://doi.org/10.1007/978-1-4419-0160-6)
- [Numerical semigroup, MathWorld](https://mathworld.wolfram.com/NumericalSemigroup.html), com as lacunas de 3 e 5

<!-- foot -->
## Rodar a verificação

Este programa recalcula os números citados aqui. [verify.py](verify.py), [resultados salvos](results.json).

```bash
python studies/NKR-PRP-002/verify.py
```
<!-- /foot -->
