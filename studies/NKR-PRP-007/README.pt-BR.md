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

**A versão simplética conserva outra quantidade.** Tome I = q² + p² − hqp. Substituir p⁺ e q⁺ e juntar os termos devolve exatamente I. Como |qp| ≤ (q² + p²)/2, para h < 2 a energia fica sempre entre I/(1 + h/2) e I/(1 − h/2). Ela oscila, mas não dispara. ∎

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
