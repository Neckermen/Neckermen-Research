<!-- head -->
[Acervo](../../README.pt-BR.md) / NKR-PRP-004 / [English](README.md)

# Saltar mil passos à frente

**É preciso simular cada passo de um sistema de dois estados?**

Não. Uma fórmula dá o estado depois de qualquer número de passos.

Demonstrado. Resultado conhecido, deduzido de novo ou explicado aqui. Registrado em 24 de dezembro de 2026.

<picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/figures/NKR-PRP-004-pt-dark.svg"><img src="../../assets/figures/NKR-PRP-004-pt-light.svg" alt="Três sistemas, todos partindo do estado 0"></picture>
<!-- /head -->

## Resumo
Uma máquina está funcionando ou quebrada, e a cada dia troca de estado com chances fixas. Para saber como ela estará em 1.000 dias não é preciso simular 1.000 dias. Uma fórmula curta salta direto até lá. A mesma fórmula mostra quando a máquina chega a um equilíbrio de longo prazo e quando isso nunca acontece.

## Problema
Um sistema alterna entre o estado 0 e o estado 1. A cada passo, vai de 0 para 1 com probabilidade p e de 1 para 0 com probabilidade q. Se agora ele está no estado 1 com probabilidade x, qual é essa probabilidade depois de n passos?

## Fundamentação
Um passo leva x a T(x) = p + (1 − p − q)·x, porque se entra no estado 1 vindo do 0 com probabilidade p e se permanece nele com probabilidade 1 − q.

Quando p + q > 0, exatamente um valor fica parado sob T: π = p / (p + q).

## Demonstração
Subtraia π dos dois lados do passo: T(x) − π = (1 − p − q)·(x − π). Cada passo multiplica a distância até π pelo mesmo número λ = 1 − p − q. Depois de n passos,

xₙ = π + λⁿ·(x₀ − π). ∎

<!-- formula: jump -->
<details>
<summary>Entender esta fórmula: <code>xₙ = π + λⁿ·(x₀ − π)</code></summary>

**Em palavras.** A chance depois de n passos é o ponto de equilíbrio mais o que sobrou da distância inicial.

| Parte | Básico | Técnico |
|:--|:--|:--|
| `xₙ` Chance depois de n passos | A chance de estar no estado 1 depois de n passos. O n pequeno é uma etiqueta, não uma potência. | Probabilidade do estado 1 no instante n, um número de 0 a 1. |
| `=` Igual | Os dois lados têm o mesmo valor. | Igualdade: as duas expressões denotam o mesmo valor, nas condições ditas no texto. |
| `π` Ponto de equilíbrio | A chance que não muda mais. Aqui π não é 3,14. É só uma letra. | Probabilidade estacionária do estado 1: π = p / (p + q), quando p + q > 0. |
| `+` Mais | Some o que vem depois. | Adição. |
| `λⁿ` O que sobra depois de n passos | Cada passo multiplica a distância por λ. O n elevado diz quantas vezes. λ é a letra grega lambda. | λ = 1 − p − q, o segundo autovalor da cadeia. Se \|λ\| < 1, λⁿ tende a 0. |
| `·` Vezes | Multiplique. O ponto evita confusão com a letra x. | Multiplicação de números. |
| `( )` Parênteses que agrupam | Faça primeiro a conta que está dentro deles. | Eles fixam a ordem das operações. |
| `x₀` Chance inicial | A chance de estar no estado 1 no começo, antes de qualquer passo. | Probabilidade inicial do estado 1. x₀ − π é a distância inicial até o equilíbrio. |
| `−` Menos | Tire o que vem depois. | Subtração, ou o oposto de um número quando não há nada antes. |

**Com números.** Com p = 0,3, q = 0,4 e x₀ = 0, o equilíbrio é 3/7 e λ = 0,3. Depois de 2 passos: 3/7 + 0,09 · (0 − 3/7) = 0,39.

</details>
<!-- /formula -->

Se p + q = 0, nada muda e xₙ = x₀.

**O que λ informa.** Se |λ| < 1, o ponto de partida é esquecido e x tende a π. Se p = q = 1, então λ = −1 e o sistema alterna para sempre: 0, 1, 0, 1. O ponto de equilíbrio π = 1/2 existe e nunca é aproximado.

## Resultados
A fórmula coincidiu com a evolução passo a passo em 882 casos, com frações exatas.

| Chances | λ | Passos até restar 1% da distância inicial |
|:--|--:|--:|
| p = 0,03 e q = 0,10 | 0,87 | 34 |
| p = 0,30 e q = 0,40 | 0,30 | 4 |

## Limitações
É um resultado de livro-texto, deduzido de novo e conferido aqui. Ele supõe que p e q nunca mudam. Se mudarem, a fórmula com os valores antigos dá a resposta errada. Vale só para dois estados. Com mais estados, a mesma ideia precisa dos autovalores de uma matriz.

## Questões abertas
- Com poucas observações, com que segurança dá para perceber que p e q mudaram?

## Referências
- [Levin and Peres (2017). Markov chains and mixing times](https://doi.org/10.1090/mbk/107)

<!-- foot -->
## Rodar a verificação

Este programa recalcula os números citados aqui. [verify.py](verify.py), [resultados salvos](results.json).

```bash
python studies/NKR-PRP-004/verify.py
```
<!-- /foot -->
