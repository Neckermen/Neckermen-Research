<!-- head -->
[Acervo](../../README.pt-BR.md) / NKR-CEX-002 / [English](README.md)

# Acumulados que não se desfazem

**O truque que funciona para somas funciona para o mínimo?**

Não. Funciona exatamente nas operações em que resultados iguais obrigam partes iguais.

Refutado. Resultado elementar, sem reivindicar prioridade. Registrado em 24 de dezembro de 2026.
<!-- /head -->

## Resumo
Guarde o total acumulado das vendas diárias e você obtém as vendas de qualquer período com uma subtração. Tente o mesmo com o mínimo acumulado e não funciona: duas histórias diferentes deixam exatamente os mesmos mínimos. Este registro dá a condição exata que separa as operações que funcionam das que não funcionam.

## Problema
Uma lista x₁, …, xₙ é combinada com uma operação ∗, e guardamos só os resultados acumulados Pᵢ = x₁ ∗ … ∗ xᵢ. Para quais operações dá para recuperar qualquer trecho da lista a partir do que foi guardado?

## Fundamentação
Suponha que ∗ é associativa, ou seja, o agrupamento não importa. O trecho de l + 1 até r tem o valor B = xₗ₊₁ ∗ … ∗ xᵣ, e Pᵣ = Pₗ ∗ B.

<!-- formula: stretch -->
<details>
<summary>Entender esta fórmula: <code>Pᵣ = Pₗ ∗ B</code></summary>

**Em palavras.** O acumulado até r é o acumulado até l, combinado com o trecho entre os dois.

| Parte | Básico | Técnico |
|:--|:--|:--|
| `Pᵣ` Acumulado até r | O resultado de combinar todos os itens, do primeiro até a posição r. r é de right, direita em inglês. | Pᵣ = x₁ ∗ … ∗ xᵣ. Fica guardado de antemão. |
| `=` Igual | Os dois lados têm o mesmo valor. | Igualdade: as duas expressões denotam o mesmo valor, nas condições ditas no texto. |
| `Pₗ` Acumulado até l | A mesma coisa, parando antes, na posição l. l é de left, esquerda em inglês. | Pₗ = x₁ ∗ … ∗ xₗ, com l menor que r. |
| `∗` Uma operação qualquer | Pode ser soma, mínimo ou outra. Não é necessariamente multiplicação. | Uma operação associativa fixada. O estudo pergunta quando Pₗ e Pᵣ determinam B. |
| `B` O trecho | O valor dos itens entre l e r. É o que queremos descobrir. | B = xₗ₊₁ ∗ … ∗ xᵣ. Sempre pode ser recuperado exatamente quando a operação é cancelativa. |

**Com números.** Com somas, a lista 3, 5, 2 tem P₁ = 3 e P₃ = 10. Então 10 = 3 + B, e o trecho 5, 2 vale B = 7.

</details>
<!-- /formula -->

Chame a operação de **cancelativa** se a ∗ x = a ∗ y sempre obriga x = y.

## Demonstração
**Proposição.** Todo trecho de toda lista pode ser recuperado dos resultados acumulados se, e somente se, ∗ é cancelativa.

Se ∗ é cancelativa, só um valor B satisfaz Pᵣ = Pₗ ∗ B, então Pₗ e Pᵣ o determinam. Se ∗ não é cancelativa, existem a e x ≠ y com a ∗ x = a ∗ y. As listas (a, x) e (a, y) têm os mesmos acumulados, mas o segundo item é diferente. ∎

**O contraexemplo do mínimo.** (1, 8) e (1, 3) têm os mesmos mínimos acumulados, 1 e 1. O mínimo do segundo item é 8 em uma e 3 na outra.

## Resultados
| Operação | Recupera qualquer trecho? |
|:--|:--|
| Soma | Sim |
| XOR de bits | Sim |
| Produto, sem zeros | Sim |
| Juntar textos | Sim |
| Produto, com zeros | Não |
| Mínimo, máximo | Não |
| Máximo divisor comum | Não |

Juntar textos é a linha interessante. Nenhum texto desfaz outro ao ser juntado, e mesmo assim dá para recuperar o trecho cortando o começo conhecido. O conselho usual pede uma inversa, e cancelar já basta.

Quando funciona, compensa. Para 768 trechos sorteados de uma lista de 768 números, somar direto custou 193.501 adições. Com totais acumulados foram 1.536 operações, contando a construção.

## Limitações
O enunciado usual pede um grupo, em que todo elemento tem inverso. O refinamento para o cancelamento é elementar e não reivindicamos prioridade. A proposição diz que a resposta está determinada, não que é barata de calcular. Mudar um item obriga a refazer os totais seguintes. Para mínimo e máximo, outras estruturas funcionam bem, como as tabelas esparsas.

## Questões abertas
- Para as operações que falham, qual é a menor informação extra por item que devolve todos os trechos?

## Referências
- [Fenwick (1994). A new data structure for cumulative frequency tables](https://doi.org/10.1002/spe.4380240306)
- [Bender e Farach-Colton (2000). The LCA problem revisited](https://doi.org/10.1007/10719839_9)
- [Yorgey (2025). Range queries, classified](https://byorgey.github.io/blog/posts/2025/06/23/range-queries-classified.html)

<!-- foot -->
## Rodar a verificação

Este programa recalcula os números citados aqui. [verify.py](verify.py), [resultados salvos](results.json).

```bash
python studies/NKR-CEX-002/verify.py
```
<!-- /foot -->
