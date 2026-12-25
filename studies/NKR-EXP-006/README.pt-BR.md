<!-- head -->
[Acervo](../../README.pt-BR.md) / NKR-EXP-006 / [English](README.md)

# O caminho mais curto até uma potência

**A que distância o método usual fica do mínimo de multiplicações?**

No máximo quatro passos até o expoente 256, e nenhum em 121 deles.

Medido. Resultado conhecido, deduzido de novo ou explicado aqui. Registrado em 24 de dezembro de 2026.

<picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/figures/NKR-EXP-006-pt-dark.svg"><img src="../../assets/figures/NKR-EXP-006-pt-light.svg" alt="Expoentes de 1 a 256, linha a linha: passos que o método usual desperdiça"></picture>
<!-- /head -->

## Resumo
Quantas multiplicações bastam para calcular a¹⁵? O método usual, que eleva ao quadrado e multiplica seguindo os dígitos binários, precisa de 6. O mínimo possível é 5. Encontramos o mínimo verdadeiro para todo expoente até 256. O método usual já é ótimo em 121 deles e desperdiça no máximo quatro passos.

## Problema
Calcular aⁿ multiplicando potências anteriores é o mesmo que construir n somando números anteriores, a partir do 1. Uma lista assim se chama cadeia de adição. A que distância o método binário fica da cadeia mais curta? E se forem necessárias duas potências ao mesmo tempo?

## Fundamentação
Uma cadeia de adição para n começa em 1 e termina em n, e cada termo é a soma de dois anteriores, que podem ser o mesmo. Para 15, o método binário usa 6 adições, e 1, 2, 4, 5, 10, 15 usa 5.

O método binário custa uma duplicação por dígito binário depois do primeiro, mais uma adição para cada outro dígito igual a 1.

## Evidência
Percorremos todas as cadeias de cada comprimento, do menor possível para cima. Ramos só foram cortados quando nem duplicar repetidamente alcançaria o alvo, então a primeira cadeia encontrada é uma das mais curtas. Os vinte primeiros valores coincidem com a sequência publicada.

| Passos a mais do método binário | Expoentes de 1 a 256 |
|--:|--:|
| 0 | 121 |
| 1 | 100 |
| 2 | 34 |
| 4 | 1 |

## Resultados
Em média, o método binário usa 9,04 passos e a cadeia mais curta usa 8,37. O primeiro expoente em que há desperdício é 15. O pior até 256 é 255, com 14 passos contra 10.

**Dividir trabalho importa mais.** Nos 741 pares de expoentes diferentes entre 2 e 40, uma cadeia que alcança os dois precisa em média de 6,37 passos. Duas cadeias mínimas separadas precisam de 10,21. Para 23 e 31, são 8 contra 13.

## Limitações
Os comprimentos para um só expoente são conhecidos e tabelados muito além de 256. As médias sobre pares são uma contagem nossa, só para essa faixa pequena. Menos multiplicações nem sempre significam menos tempo, porque elevar ao quadrado pode custar menos que multiplicar e achar a cadeia também tem custo.

## Questões abertas
- Como a economia de dividir trabalho cresce com a quantidade e o tamanho dos expoentes?

## Referências
- [OEIS A003313. Length of shortest addition chain](https://oeis.org/A003313)
- [Downey, Leong e Sethi (1981). Computing sequences with addition chains](https://doi.org/10.1137/0210047)
- [Flammenkamp. Shortest addition chains](https://wwwhomes.uni-bielefeld.de/achim/addition_chain.html)

<!-- foot -->
## Rodar a verificação

Este programa recalcula os números citados aqui. [verify.py](verify.py), [resultados salvos](results.json).

```bash
python studies/NKR-EXP-006/verify.py
```
<!-- /foot -->
