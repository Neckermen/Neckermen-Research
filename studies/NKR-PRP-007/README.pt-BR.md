<!-- head -->
[Acervo](../../README.pt-BR.md) / NKR-PRP-007 / [English](README.md)

# A mola que ganha energia sozinha

**Por que uma mola simulada balança cada vez mais?**

O método cria energia a cada passo. Usar a velocidade nova, e não a antiga, acaba com o crescimento.

Demonstrado. Resultado conhecido, deduzido de novo ou explicado aqui. Registrado em 26 de dezembro de 2026.

<picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/figures/NKR-PRP-007-pt-dark.svg"><img src="../../assets/figures/NKR-PRP-007-pt-light.svg" alt="Energia de uma mola que deveria conservá-la para sempre"></picture>
<!-- /head -->

## Resumo
Uma mola sem atrito deveria balançar para sempre com a mesma energia. A simulação mais direta multiplica a energia por 1 + h² a cada passo de tamanho h, então explode, por menor que seja o passo. Mudar uma palavra da receita resolve: ande com a velocidade que acabou de ser atualizada.

## Problema
Como simular um movimento por muito tempo sem que o próprio método crie ou destrua energia?

## Fundamentação
Seja q a posição e p a velocidade, em unidades em que massa e rigidez valem 1. A mola obedece a q′ = p e p′ = −q, e q² + p² nunca muda. A menos de um fator dois, essa é a energia.

O computador avança em passos de tamanho h. O método de Euler usa os valores antigos nas duas linhas: q⁺ = q + hp e p⁺ = p − hq. A versão simplética atualiza primeiro a velocidade e já a usa: p⁺ = p − hq e q⁺ = q + hp⁺.

## Demonstração
**Euler sempre ganha energia.** Abra os quadrados: (q + hp)² + (p − hq)² = (1 + h²)(q² + p²). Os termos cruzados se cancelam. Depois de n passos, a energia foi multiplicada por (1 + h²)ⁿ, que não tem teto. ∎

<!-- formula: euler -->
<details>
<summary>Entender esta fórmula: <code>(q + hp)² + (p − hq)² = (1 + h²)(q² + p²)</code></summary>

**Em palavras.** Depois de um passo, a energia é a antiga multiplicada por um número maior que 1.

| Parte | Básico | Técnico |
|:--|:--|:--|
| `(q + hp)²` Nova posição, ao quadrado | A posição q mais o quanto se andou em um passo: tempo h vezes velocidade p. | Quadrado de q⁺ = q + hp, o passo de Euler para a posição. |
| `+` Mais | Some o que vem depois. | Adição. |
| `(p − hq)²` Nova velocidade, ao quadrado | A velocidade p menos o que a mola puxou de volta em um passo. | Quadrado de p⁺ = p − hq, o passo de Euler para a velocidade. |
| `=` Igual | Os dois lados têm o mesmo valor. | Igualdade: as duas expressões denotam o mesmo valor, nas condições ditas no texto. |
| `(1 + h²)` Fator de crescimento | Um mais um número positivo. É sempre maior que 1, por menor que seja o passo h. | Depois de n passos vira (1 + h²)ⁿ, que não tem limite superior para h ≠ 0. |
| `(q² + p²)` Energia | Posição ao quadrado mais velocidade ao quadrado. Numa mola real sem atrito, não muda nunca. | O dobro da energia, em unidades em que massa e rigidez valem 1. |

**Com números.** Com q = 1, p = 0 e h = 0,1: 1² + 0,1² = 1,01, que é 1,01 vez a energia inicial, 1.

</details>
<!-- /formula -->

**A versão simplética conserva outra quantidade.** Tome I = q² + p² − hqp. Substituir p⁺ e q⁺ e juntar os termos devolve exatamente I. Como |qp| ≤ (q² + p²)/2, para h < 2 a energia fica sempre entre I/(1 + h/2) e I/(1 − h/2). Ela oscila, mas não dispara. ∎

<!-- formula: invariant -->
<details>
<summary>Entender esta fórmula: <code>I = q² + p² − hqp</code></summary>

**Em palavras.** A energia, com uma pequena correção, mantém o mesmo valor para sempre.

| Parte | Básico | Técnico |
|:--|:--|:--|
| `I` O que se conserva | Uma quantidade que a receita corrigida não deixa mudar. I é de invariante. | Invariante exato do método de Euler simplético para a mola ideal. |
| `=` Igual | Os dois lados têm o mesmo valor. | Igualdade: as duas expressões denotam o mesmo valor, nas condições ditas no texto. |
| `q²` Posição ao quadrado | A parte da energia guardada na mola esticada. q é a letra usual para posição. | O dobro da energia potencial, com rigidez 1. |
| `+` Mais | Some o que vem depois. | Adição. |
| `p²` Velocidade ao quadrado | A parte da energia que está no movimento. Aqui p não é chance. É a velocidade. | O dobro da energia cinética. Com massa 1, momento e velocidade têm o mesmo valor. |
| `−` Menos | Tire o que vem depois. | Subtração, ou o oposto de um número quando não há nada antes. |
| `hqp` A correção | Tamanho do passo vezes posição vezes velocidade. É pequena quando o passo é pequeno. | Termo cruzado. Para h < 2, mantém a energia entre I/(1 + h/2) e I/(1 − h/2). |

**Com números.** Com h = 0,1, partindo de q = 1 e p = 0, um passo dá p = −0,1 e q = 0,99. Então 0,9801 + 0,01 + 0,0099 = 1, como no início.

</details>
<!-- /formula -->

## Resultados
Com 63 passos por volta, Euler multiplicou a energia por 510 em dez voltas. A versão simplética ficou entre 0,95 e 1,05 da energia inicial durante cem voltas, com o mesmo custo.

## Limitações
A quantidade conservada acima vale para a mola ideal. Em outros sistemas a versão simplética conserva a energia só aproximadamente, e para h ≥ 2 o limite deixa de valer. Conservar a energia não garante a posição certa: o relógio da mola simulada também atrasa ou adianta um pouco.

## Questões abertas
- O que muda quando o atrito é pequeno, mas existe?

## Referências
- [Hairer, Lubich e Wanner (2003). Geometric numerical integration illustrated by the Störmer–Verlet method](https://doi.org/10.1017/S0962492902000144)
- [Blanes, Casas e Murua (2008). Splitting and composition methods, com esta mesma comparação](https://arxiv.org/abs/0812.0377)

<!-- foot -->
## Rodar a verificação

Este programa recalcula os números citados aqui. [verify.py](verify.py), [resultados salvos](results.json).

```bash
python studies/NKR-PRP-007/verify.py
```
<!-- /foot -->
