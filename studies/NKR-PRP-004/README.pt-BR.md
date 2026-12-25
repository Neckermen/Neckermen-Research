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
