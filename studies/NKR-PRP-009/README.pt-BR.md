<!-- head -->
[Acervo](../../README.pt-BR.md) / NKR-PRP-009 / [English](README.md)

# O preço de um palpite errado

**Quanto custa acreditar na chance errada?**

Sempre alguma coisa, nunca um ganho. Aprender a chance certa no caminho custa poucos bits.

Demonstrado. Resultado conhecido, deduzido de novo ou explicado aqui. Registrado em 26 de dezembro de 2026.

<picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/figures/NKR-PRP-009-pt-dark.svg"><img src="../../assets/figures/NKR-PRP-009-pt-light.svg" alt="Quanto custa uma crença quando a chance real é 90%"></picture>
<!-- /head -->

## Resumo
Guardar um evento ao qual você deu chance q custa −log₂ q bits. O esperado sai barato e a surpresa sai cara. Se as chances em que você acredita diferem das reais, você paga a mais, e esse extra nunca é negativo. Um programa que começa sem saber nada e aprende contando paga muito pouco por isso. É a ideia por trás do BSL5.

## Problema
Quanto custa codificar com chances erradas, e quanto custa descobrir as certas durante a leitura?

## Fundamentação
Uma moeda dá 1 com chance p. Você acredita que a chance é q. Cada 1 custa −log₂ q bits e cada 0 custa −log₂(1 − q), então o custo médio é C(q) = −p log₂ q − (1 − p) log₂(1 − q). Quando q = p, essa é a entropia H(p), a menor média que um código sem perdas alcança em sequências longas.

<!-- formula: cost -->
<details>
<summary>Entender esta fórmula: <code>C(q) = −p log₂ q − (1 − p) log₂(1 − q)</code></summary>

**Em palavras.** O custo médio de um evento, quando a chance real é p e você acredita que é q.

| Parte | Básico | Técnico |
|:--|:--|:--|
| `C` Custo médio | Quantos bits cada evento gasta, em média. C é de custo. | Entropia cruzada entre a chance real p e a chance acreditada q, em bits. |
| `( )` Parênteses de função | Aqui eles não multiplicam. Dentro deles está o que a função recebe. | Aplicação de função: F(x) é o valor de F no argumento x. |
| `q` Chance em que você acredita | Seu palpite sobre a chance de sair 1. Pode estar errado. | Probabilidade do modelo, com 0 < q < 1. O custo é mínimo quando q = p. |
| `=` Igual | Os dois lados têm o mesmo valor. | Igualdade: as duas expressões denotam o mesmo valor, nas condições ditas no texto. |
| `−` Sinal de menos | O logaritmo de uma chance nunca é positivo. O menos transforma o custo em um número positivo. | Para 0 < q < 1, log₂ q < 0, então −log₂ q > 0. |
| `p` Chance real de sair 1 | Com que frequência sai 1 de verdade. Aqui p é uma chance, não uma velocidade. | Probabilidade da fonte. É o peso do custo de cada 1. |
| `log₂ q` Quanto custa cada 1 | Com o sinal de menos, é o custo em bits. Quanto menos você esperava o 1, mais caro ele sai. | −log₂ q é o comprimento ideal de um símbolo cuja chance acreditada é q. |
| `(1 − p)` Chance real de sair 0 | O resto das vezes, quando sai 0. | Complemento de p. Os dois pesos somam 1. |
| `log₂(1 − q)` Quanto custa cada 0 | A mesma ideia para o 0, que você esperava com chance 1 − q. | −log₂(1 − q) é o comprimento ideal do outro símbolo. |

**Com números.** Com p = 0,9 e q = 0,5, cada evento custa 0,9 · 1 + 0,1 · 1 = 1 bit. Com q = 0,9, custa 0,469.

</details>
<!-- /formula -->

## Demonstração
**Acreditar errado nunca compensa.** O extra C(q) − C(p) é igual a −p log₂(q/p) − (1 − p) log₂((1 − q)/(1 − p)). Como log₂ x ≤ (x − 1)/ln 2, o extra é no mínimo −(q − p + p − q)/ln 2 = 0. Ele só é zero quando q = p. ∎

## Resultados
Com p = 0,9, a entropia é 0,469 bit por evento. Acreditar em 50% custa 1 bit, mais que o dobro. Acreditar em 10%, o exato oposto, custa 3,005 bits: pior do que não comprimir.

**Aprender é barato.** Uma regra conhecida estima a chance de um 1 como (uns vistos + ½)/(eventos vistos + 1). Em mil eventos com 900 uns, ela gastou 474,3 bits, contra 469,0 de quem já soubesse a chance. Em toda sequência de até 1.000 eventos, o extra nunca passou de ½ log₂ n + 1 bits.

## Limitações
Aqui os eventos são independentes e a chance não muda. Em arquivos reais ela muda, e por isso os compressores práticos esquecem o passado distante e misturam muitos palpites. O limite do aprendizado foi conferido aqui até 1.000 eventos. O enunciado geral vem da referência.

## Questões abertas
- Com que velocidade um contador deve esquecer quando a chance muda sem aviso?

## Referências
- [Shannon (1948). A Mathematical Theory of Communication](https://doi.org/10.1002/j.1538-7305.1948.tb01338.x)
- [Krichevsky e Trofimov (1981). The performance of universal encoding](https://doi.org/10.1109/TIT.1981.1056331)
- [BSL5: aprender enquanto lê](../NKR-EXP-007/README.pt-BR.md)

<!-- foot -->
## Rodar a verificação

Este programa recalcula os números citados aqui. [verify.py](verify.py), [resultados salvos](results.json).

```bash
python studies/NKR-PRP-009/verify.py
```
<!-- /foot -->
