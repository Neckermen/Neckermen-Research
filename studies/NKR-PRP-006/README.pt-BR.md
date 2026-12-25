<!-- head -->
[Acervo](../../README.pt-BR.md) / NKR-PRP-006 / [English](README.md)

# Quando as falhas têm a mesma causa

**Quatro máquinas confiáveis são tão seguras quanto parecem?**

Não, se puderem falhar juntas. Quanto melhores as máquinas, mais a causa comum domina.

Demonstrado. Resultado conhecido, deduzido de novo ou explicado aqui. Registrado em 24 de dezembro de 2026.

<picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/figures/NKR-PRP-006-pt-dark.svg"><img src="../../assets/figures/NKR-PRP-006-pt-light.svg" alt="Chance de perder duas de quatro máquinas"></picture>
<!-- /head -->

## Resumo
Quatro servidores que falham 1% do tempo parecem muito seguros juntos: dois caírem ao mesmo tempo deveria acontecer cerca de 0,06% do tempo. Agora suponha que, em um caso a cada dez, o que atinge um atinge todos. A chance de perder dois sobe para 0,15%. Quanto mais confiáveis as máquinas, mais a causa comum domina.

## Problema
Um sistema para quando pelo menos k de suas n máquinas estão fora. Cada máquina falha com probabilidade p. Quanto a resposta depende de as falhas serem independentes?

## Fundamentação
Se as falhas são independentes, a chance de pelo menos k falhas é a cauda binomial

I = Σ C(n, i)·pⁱ·(1 − p)ⁿ⁻ⁱ, para i de k até n.

Para a causa comum, use a mistura mais simples. Com probabilidade β, o grupo inteiro tem um destino só, e todas as máquinas falham juntas com probabilidade p. Com probabilidade 1 − β, as máquinas são independentes. É uma versão do modelo do fator beta, usado na engenharia de confiabilidade. Cada máquina continua falhando com probabilidade p, então testes em máquinas isoladas não revelam β.

## Demonstração
Separar os casos com e sem destino comum dá P = β·p + (1 − β)·I.

Para p pequeno, I ≈ C(n, k)·pᵏ. Com k ≥ 2, o primeiro termo diminui como p e o segundo como pᵏ. Logo, para qualquer β > 0 fixo, a razão P / I cresce sem limite quando p tende a 0. ∎

## Resultados
Chance de perder pelo menos duas máquinas em quatro:

| Cada máquina falha | Independentes | Uma em dez é comum | Sempre comum |
|--:|--:|--:|--:|
| 8% | 3,44% | 3,90% | 8% |
| 1% | 0,0592% | 0,1533% | 1% |
| 0,1% | 0,0006% | 0,0105% | 0,1% |

Com 0,1%, uma causa comum em um a cada dez casos torna a falha dupla 17,6 vezes mais provável.

## Limitações
O efeito é bem conhecido na engenharia de confiabilidade, e este registro só o torna fácil de ver. As probabilidades são exemplos e não foram medidas em nenhum sistema real. Causas comuns reais costumam atingir só parte do grupo, o que pede modelos mais ricos.

## Questões abertas
- Quantas observações conjuntas são necessárias para estimar β quando falhas são raras?

## Referências
- [Mosleh (1991). Common cause failures: an analysis methodology and examples](https://doi.org/10.1016/0951-8320%2891%2990104-f)
- [Jones (2025). Common cause failures dominate and defeat redundancy](https://ntrs.nasa.gov/citations/20240013164)

<!-- foot -->
## Rodar a verificação

Este programa recalcula os números citados aqui. [verify.py](verify.py), [resultados salvos](results.json).

```bash
python studies/NKR-PRP-006/verify.py
```
<!-- /foot -->
