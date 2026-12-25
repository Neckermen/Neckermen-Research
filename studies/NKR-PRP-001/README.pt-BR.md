<!-- head -->
[Acervo](../../README.pt-BR.md) / NKR-PRP-001 / [English](README.md)

# O que o teste em pares não enxerga

**Se nenhuma parte e nenhum par funciona, as três juntas podem funcionar?**

Sim. Para qualquer n, um alvo pode exigir as n partes enquanto quaisquer n − 1 não dizem nada.

Demonstrado. Resultado conhecido, deduzido de novo ou explicado aqui. Registrado em 24 de dezembro de 2026.
<!-- /head -->

## Resumo
Testar partes uma a uma, ou duas a duas, pode deixar passar uma solução que precisa de três. Aqui está uma meta que nenhuma operação sozinha e nenhum par alcança, e que as três juntas alcançam com facilidade. A versão geral: para qualquer n, existe um alvo sobre o qual quaisquer n − 1 componentes não dizem absolutamente nada, e os n juntos dizem tudo.

## Problema
Você quer saber quais componentes de um método importam. Retira um de cada vez, ou testa em pares. O que esse tipo de teste nunca consegue ver?

## Fundamentação
Seja v(S) = 1 se alguma sequência feita só com os componentes de S alcança a meta, e 0 caso contrário.

- O **valor de Shapley** de um componente é sua contribuição média em todas as ordens de entrada possíveis.
- A **interação** entre dois componentes é v(AB) − v(A) − v(B) + v(∅). É positiva quando um precisa do outro e negativa quando qualquer um basta.

## Demonstração
**Mesmo crédito, situações opostas.** Caso 1: A e B são necessários, então v(A) = v(B) = 0 e v(AB) = 1. Caso 2: qualquer um basta, então v(A) = v(B) = v(AB) = 1. Por simetria, cada componente recebe valor de Shapley 1/2 nos dois casos. A interação é +1 no primeiro e −1 no segundo. O crédito sozinho não distingue parceiros de substitutos. ∎

**Três que só funcionam juntas.** Nos inteiros de −3 a 3, com sequências de até três passos, a meta é 2|x| + 1 e as operações são dobrar, tomar o valor absoluto e somar um. Testar todas as sequências mostra que nenhum subconjunto próprio das operações alcança a meta. Duas sequências alcançam, e ambas usam as três.

**Qualquer tamanho.** Seja o alvo a paridade de n bits justos e independentes. Fixe quaisquer n − 1 deles. Inverter o bit que falta emparelha os casos restantes com paridades opostas, então a paridade continua sendo um bit justo. Quaisquer n − 1 componentes têm informação zero e os n juntos têm um bit inteiro. ∎

## Resultados
| Operações disponíveis | Sequências que alcançam 2∣x∣ + 1 |
|:--|--:|
| Qualquer uma das três | 0 |
| Quaisquer duas das três | 0 |
| Dobrar, valor absoluto, somar um | 2 |

Neste exemplo, toda interação de ordem um e dois é zero. Só o termo de terceira ordem não é.

## Limitações
É um fato conhecido sobre jogos cooperativos e sobre paridade, mostrado aqui com um exemplo pequeno que se confere à mão. A enumeração cobre sete inteiros e três passos. Com sequências mais longas poderia haver outras soluções.

## Questões abertas
- Em problemas que surgem naturalmente, com que frequência interações de ordem três ou maior decidem o resultado?

## Referências
- [Shapley (1953). A value for n-person games](https://doi.org/10.1515/9781400881970-018)
- [Grabisch and Roubens (1999). An axiomatic approach to the concept of interaction among players in cooperative games](https://doi.org/10.1007/s001820050125)
- [Williams and Beer (2010). Nonnegative decomposition of multivariate information](https://arxiv.org/abs/1004.2515)

<!-- foot -->
## Rodar a verificação

Este programa recalcula os números citados aqui. [verify.py](verify.py), [resultados salvos](results.json).

```bash
python studies/NKR-PRP-001/verify.py
```
<!-- /foot -->
