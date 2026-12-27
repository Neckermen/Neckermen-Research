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

<!-- formula: tail -->
<details>
<summary>Entender esta fórmula: <code>I = Σ C(n, i)·pⁱ·(1 − p)ⁿ⁻ⁱ</code></summary>

**Em palavras.** Some as chances de exatamente i máquinas falharem, para cada i de k até n.

| Parte | Básico | Técnico |
|:--|:--|:--|
| `I` Risco se forem independentes | A chance de perder pelo menos k máquinas quando uma não afeta a outra. I é de independentes. | Cauda superior da distribuição binomial de parâmetros n e p. |
| `=` Igual | Os dois lados têm o mesmo valor. | Igualdade: as duas expressões denotam o mesmo valor, nas condições ditas no texto. |
| `Σ` Soma de várias parcelas | Repita a conta para cada i, de k até n, e some tudo. Σ é a letra grega sigma, de soma. | Somatório finito no índice i, com limites k e n. |
| `C( , )` Maneiras de escolher | De quantas maneiras dá para escolher i máquinas entre n. Para 2 entre 4, são 6. | Coeficiente binomial n! / (i!·(n − i)!). |
| `n` Número de máquinas | Quantas máquinas existem. | Tamanho do grupo. O sistema para com pelo menos k das n fora. |
| `i` Quantas falharam | O número de máquinas fora nesta parcela da soma. | Índice da soma, um inteiro de k a n. |
| `·` Vezes | Multiplique. O ponto evita confusão com a letra x. | Multiplicação de números. |
| `pⁱ` Estas i falham | A chance de i máquinas falharem: p multiplicado por ele mesmo i vezes. | Produto de i probabilidades iguais. Usa a independência. |
| `(1 − p)ⁿ⁻ⁱ` As outras funcionam | A chance de todas as máquinas restantes funcionarem. | Produto de n − i probabilidades 1 − p. Usa a independência. |

**Com números.** Quatro máquinas, 1% cada, pelo menos duas fora: as parcelas de 2, 3 e 4 falhas somam 0,0592%.

</details>
<!-- /formula -->

Para a causa comum, use a mistura mais simples. Com probabilidade β, o grupo inteiro tem um destino só, e todas as máquinas falham juntas com probabilidade p. Com probabilidade 1 − β, as máquinas são independentes. É uma versão do modelo do fator beta, usado na engenharia de confiabilidade. Cada máquina continua falhando com probabilidade p, então testes em máquinas isoladas não revelam β.

## Demonstração
Separar os casos com e sem destino comum dá P = β·p + (1 − β)·I.

<!-- formula: mixture -->
<details>
<summary>Entender esta fórmula: <code>P = β·p + (1 − β)·I</code></summary>

**Em palavras.** O risco total mistura dois mundos: aquele em que todas falham juntas e aquele em que cada uma falha sozinha.

| Parte | Básico | Técnico |
|:--|:--|:--|
| `P` Risco total | A chance de o sistema parar, contando as duas possibilidades. | Lei da probabilidade total, separando os casos com e sem destino comum. |
| `=` Igual | Os dois lados têm o mesmo valor. | Igualdade: as duas expressões denotam o mesmo valor, nas condições ditas no texto. |
| `β` Causa comum | Com que frequência o grupo todo tem o mesmo destino. β é a letra grega beta. | Peso da mistura, de 0 a 1, do modelo de fator beta. Testes em uma só máquina não o revelam. |
| `·` Vezes | Multiplique. O ponto evita confusão com a letra x. | Multiplicação de números. |
| `p` Chance de uma falhar | A chance de uma máquina falhar. Com destino comum, é também a chance de todas falharem. | Probabilidade marginal de falha, a mesma nos dois casos. |
| `+` Mais | Some o que vem depois. | Adição. |
| `(1 − β)` Sem causa comum | O resto do tempo, quando cada máquina falha por conta própria. | Peso complementar. Os dois pesos somam 1. |
| `I` Risco se forem independentes | A chance de perder pelo menos k máquinas quando uma não afeta a outra. I é de independentes. | Cauda superior da distribuição binomial de parâmetros n e p. |

**Com números.** Com p = 1%, β = 10% e I = 0,0592%: 0,1 · 1% + 0,9 · 0,0592% = 0,1533%.

</details>
<!-- /formula -->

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
