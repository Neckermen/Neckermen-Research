<!-- head -->
[Acervo](../../README.pt-BR.md) / NKR-PRP-005 / [English](README.md)

# Da subtração ao resto

**O que uma divisão pula no algoritmo de Euclides?**

Fases inteiras de subtração repetida: em média, 65 passos viram 8 para n = 30.000.

Demonstrado. Resultado conhecido, deduzido de novo ou explicado aqui. Registrado em 24 de dezembro de 2026.

<picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/figures/NKR-PRP-005-pt-dark.svg"><img src="../../assets/figures/NKR-PRP-005-pt-light.svg" alt="Média de passos até achar o divisor comum"></picture>
<!-- /head -->

## Resumo
Para achar o maior número que divide a e b, dá para subtrair o menor do maior repetidas vezes. Olhando de perto, quase todo o trabalho é repetição: subtrair o mesmo número de novo e de novo. Pular essa repetição é exatamente o que faz uma divisão com resto. Este registro deduz o atalho, prova que ele é seguro e conta quanto economiza.

## Problema
Quando um laço de subtrações repetidas se reduz a um único passo, e quanto isso economiza?

## Fundamentação
Para inteiros a ≥ 0 e b > 0, escreva a = q·b + r com 0 ≤ r < b. O número q é o quociente e r é o resto.

<!-- formula: division -->
<details>
<summary>Entender esta fórmula: <code>a = q·b + r</code></summary>

**Em palavras.** O número a contém b exatamente q vezes, e sobra r.

| Parte | Básico | Técnico |
|:--|:--|:--|
| `a` O número que será dividido | O número do qual vamos subtraindo. | Dividendo, um inteiro a ≥ 0. |
| `=` Igual | Os dois lados têm o mesmo valor. | Igualdade: as duas expressões denotam o mesmo valor, nas condições ditas no texto. |
| `q` Quociente | Quantas vezes b cabe em a. É também quantas subtrações são puladas de uma vez. | O único inteiro com 0 ≤ a − q·b < b. |
| `·` Vezes | Multiplique. O ponto evita confusão com a letra x. | Multiplicação de números. |
| `b` O número subtraído | O número que é retirado a cada vez. | Divisor, um inteiro b > 0. Com b = 0 a subtração não avança. |
| `+` Mais | Some o que vem depois. | Adição. |
| `r` Resto | O que sobra quando b não cabe mais. r é de resto. | Resto, com 0 ≤ r < b. Os pares (a, b) e (b, r) têm os mesmos divisores comuns. |

**Com números.** Com a = 17 e b = 5: 17 = 3 · 5 + 2. Três subtrações viram uma divisão.

</details>
<!-- /formula -->

## Demonstração
**O salto.** Subtrair b de a, k vezes, dá a − k·b. Enquanto k < q, o valor ainda é pelo menos b e o laço continua. Em k = q o valor é r < b, e o laço para. A fase inteira custa q subtrações e deixa r.

**A resposta se conserva.** Todo número que divide a e b divide r = a − q·b. Todo número que divide b e r divide a = q·b + r. Logo, os pares (a, b) e (b, r) têm os mesmos divisores comuns.

**O processo termina.** Cada passo troca o segundo número por um menor, que nunca é negativo. ∎

**A contagem.** A subtração gasta tantos passos quanto a soma de todos os quocientes. A divisão gasta tantos passos quantos são os quocientes.

## Resultados
Média de passos para todo m de 1 a n, com n fixo:

| n | Subtrações | Divisões |
|--:|--:|--:|
| 100 | 15,79 | 3,57 |
| 1.000 | 32,52 | 5,42 |
| 10.000 | 55,62 | 7,34 |
| 30.000 | 65,01 | 7,97 |

Yao e Knuth provaram que a média de subtrações cresce como (6/π²)·(ln n)². Para n = 30.000 esse termo principal vale 64,61.

Os extremos contam a história. Para 1.000.000 e 1, a subtração gasta 1.000.000 de passos e a divisão gasta 1. Para os números de Fibonacci vizinhos 1.346.269 e 832.040, são 30 contra 29: todos os quocientes menos o último valem 1, e quase não há o que pular.

## Limitações
Este é o algoritmo de Euclides, com mais de dois mil anos. Nada aqui é novo. As contagens são de passos, não de tempo, pois uma divisão custa mais que uma subtração. As médias foram calculadas para valores isolados de n e oscilam de um n para o outro. O salto também exige b > 0: com b = 0 a subtração não avança, e com b < 0 o valor cresce.

## Questões abertas
- Que outros laços escondem uma fase que uma única operação conhecida substitui, e como reconhecer isso só pelo comportamento?

## Referências
- [Yao and Knuth (1975). Analysis of the subtractive algorithm for greatest common divisors](https://doi.org/10.1073/pnas.72.12.4720)
- [Knopfmacher (1992). Elementary properties of the subtractive Euclidean algorithm](https://www.mathstat.dal.ca/FQ/Scanned/30-1/knopfmacher.pdf)

<!-- foot -->
## Rodar a verificação

Este programa recalcula os números citados aqui. [verify.py](verify.py), [resultados salvos](results.json).

```bash
python studies/NKR-PRP-005/verify.py
```
<!-- /foot -->
