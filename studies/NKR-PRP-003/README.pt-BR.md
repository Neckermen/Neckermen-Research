<!-- head -->
[Acervo](../../README.pt-BR.md) / NKR-PRP-003 / [English](README.md)

# Quando a ordem muda o segundo item

**Retirar repetidos e depois transformar, ou o contrário?**

O conjunto final é o mesmo. O segundo item muda exatamente quando os dois primeiros valores distintos colidem.

Demonstrado. Resultado elementar, sem reivindicar prioridade. Registrado em 24 de dezembro de 2026.
<!-- /head -->

## Resumo
Pegue uma lista, retire os valores repetidos e troque cada número pelo seu valor absoluto. Importa o que vem primeiro? Para o conjunto final de valores, não. Para a posição de um item, sim: o segundo item muda exatamente quando os dois primeiros números distintos são levados ao mesmo valor, como −2 e 2.

## Problema
É comum trocar a ordem de duas etapas porque elas “fazem a mesma coisa em qualquer ordem”. Quando isso é verdade para retirar repetidos e aplicar uma função?

## Fundamentação
Para uma lista x, seja D(x) a lista que mantém só a primeira ocorrência de cada valor, na ordem. Seja f(x) a aplicação de uma função f a cada item. Assim, D(3, 3, −3, 5) = (3, −3, 5) e, com f igual ao valor absoluto, f(D(x)) = (3, 3, 5) enquanto D(f(x)) = (3, 5).

## Demonstração
**1. Uma limpeza a mais torna a ordem irrelevante.** D(f(D(x))) = D(f(x)) para toda lista e toda função. Retirar de x uma cópia posterior de um valor v retira de f(x) uma cópia posterior de f(v). Retirar uma cópia posterior nunca muda quais são as primeiras ocorrências, nem a ordem delas. ∎

<!-- formula: order -->
<details>
<summary>Entender esta fórmula: <code>D(f(D(x))) = D(f(x))</code></summary>

**Em palavras.** Retirar repetidos antes de aplicar f não muda nada, se eles forem retirados de novo no fim.

| Parte | Básico | Técnico |
|:--|:--|:--|
| `D` Retirar repetidos | Guarda só a primeira vez que cada valor aparece. D é de distintos. | D(x) é a subsequência das primeiras ocorrências de x, na mesma ordem. |
| `( )` Uma coisa dentro da outra | Leia de dentro para fora: o passo mais interno acontece primeiro. | Composição de funções. D(f(x)) aplica f primeiro e D depois. |
| `f` Uma mudança em cada item | Uma regra aplicada a cada item da lista, um por um. | Uma função qualquer, aplicada item a item. Não precisa ser injetiva. |
| `x` A lista | A lista original. Aqui x não é um número só. | Uma sequência finita de valores. A igualdade vale para todas. |
| `=` Igual | Os dois lados têm o mesmo valor. | Igualdade: as duas expressões denotam o mesmo valor, nas condições ditas no texto. |

**Com números.** Com x = (3, 3, −3, 5) e f o valor absoluto, os dois lados dão (3, 5).

</details>
<!-- /formula -->

**2. Quando o segundo item difere.** Sejam d₁ e d₂ os dois primeiros valores distintos de x. Compare o segundo item de f(D(x)) com o segundo item de D(f(x)). Eles diferem se, e somente se, f(d₁) = f(d₂).

O segundo item de f(D(x)) é f(d₂). Se f(d₁) ≠ f(d₂), então f(d₂) também é o segundo valor distinto a aparecer em f(x), e os dois coincidem. Se f(d₁) = f(d₂), então o segundo item de D(f(x)) é algum valor diferente de f(d₁), ou não existe, e os dois diferem. ∎

**Consequência.** Se f nunca leva dois valores diferentes ao mesmo, a ordem nunca importa.

## Resultados
Em todas as 19.531 listas de até seis inteiros entre −2 e 2, com f igual ao valor absoluto, o segundo item diferiu em 3.900. O critério previu exatamente essas. O menor caso é (−2, 2): uma ordem dá 2, e na outra não há segundo item.

Uma armadilha parecida: retirar repetidos também perde quantidades. Os negativos de (−2, −2, 1) somam −4. Depois de retirar os repetidos, somam −2.

## Limitações
A parte 1 é uma propriedade familiar de operações sobre listas e a parte 2 é elementar. Não reivindicamos prioridade. O critério vale para o segundo item. Posições seguintes pedem o mesmo argumento com mais valores.

## Questões abertas
- Qual é o critério mais simples para o k-ésimo item?

## Referências
- [Wadler (1989). Theorems for free!](https://doi.org/10.1145/99370.99404) Leis gerais para trocar a ordem entre uma função e uma operação sobre listas.

<!-- foot -->
## Rodar a verificação

Este programa recalcula os números citados aqui. [verify.py](verify.py), [resultados salvos](results.json).

```bash
python studies/NKR-PRP-003/verify.py
```
<!-- /foot -->
