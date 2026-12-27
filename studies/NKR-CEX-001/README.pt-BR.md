<!-- head -->
[Acervo](../../README.pt-BR.md) / NKR-CEX-001 / [English](README.md)

# Certa em todos os testes e mesmo assim errada

**Se uma regra passa em todos os testes, ela é a regra certa?**

Não só por isso. Após 100 acertos sorteados, ainda cabem até 2,95% de falhas.

Refutado. Resultado conhecido, deduzido de novo ou explicado aqui. Registrado em 24 de dezembro de 2026.

<picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/figures/NKR-CEX-001-pt-dark.svg"><img src="../../assets/figures/NKR-CEX-001-pt-light.svg" alt="O que zero falhas ainda permite"></picture>
<!-- /head -->

## Resumo
Uma regra pode passar em todos os testes que você faz e mesmo assim estar errada. A sequência 1, 2, 4, 8, 16 parece dobrar a cada passo, e num problema famoso de contagem o próximo número é 31. Este registro reúne dois casos assim, prova que nenhum conjunto finito de testes resolve a questão sozinho e mostra o que um histórico sem falhas permite dizer.

## Problema
Quando todos os casos observados se encaixam, quanto foi estabelecido?

## Fundamentação
**Ajustar** uma regra é concordar com os casos observados. **Identificar** a regra é mostrar que só ela poderia tê-los produzido. O segundo é muito mais forte.

## Demonstração
**O círculo.** Ligue n pontos de um círculo com retas, sem que três delas se cruzem no mesmo ponto interno. O número de regiões é C(n, 4) + C(n, 2) + 1, que dá 1, 2, 4, 8, 16, 31. Concorda com a duplicação cinco vezes e falha na sexta. ∎

**O teto escondido.** Uma regra soma os valores absolutos de uma lista. Outra faz o mesmo, mas nunca passa de 16 quando a lista mistura sinais. Elas concordam em 2.998 entradas de teste: todos os trechos de todas as listas de até quatro números entre −1 e 2, mais duas listas extremas com 64 números iguais. Para (−9, 9), a primeira dá 18 e a segunda dá 16. ∎

**Em geral.** Seja T um conjunto finito qualquer de testes em um domínio infinito, e r uma regra qualquer. Escolha uma entrada fora de T e mude a resposta de r só nela. A nova regra passa em todos os testes de T e é diferente de r. Logo, um conjunto finito de testes nunca identifica uma regra, a não ser que algo mais restrinja quais regras são possíveis. ∎

## Resultados
O que um histórico limpo dá é um limite. Se n casos são sorteados da mesma fonte que os casos futuros, e nenhum falha, então com 95% de confiança a taxa de falha é no máximo 1 − 0,05^(1/n).

<!-- formula: bound -->
<details>
<summary>Entender esta fórmula: <code>1 − 0,05^(1/n)</code></summary>

**Em palavras.** A maior taxa de falha que ainda combina com n testes sem nenhuma falha, com 95% de confiança.

| Parte | Básico | Técnico |
|:--|:--|:--|
| `1` O total | Representa 100%. Tirando a taxa de acerto, sobra a taxa de falha. | Se u é a taxa de falha, um caso passa com probabilidade 1 − u. A fórmula resolve (1 − u)ⁿ = 0,05 em u. |
| `−` Menos | Tire o que vem depois. | Subtração, ou o oposto de um número quando não há nada antes. |
| `0,05` Risco aceito | Os 5% que faltam para chegar a 95% de confiança. | Probabilidade de n acertos seguidos quando a taxa de falha está exatamente no limite. |
| `^(1/ )` Raiz de ordem n | Desfaz uma multiplicação repetida uma vez por teste. O sinal ^ quer dizer “elevado a”. | Elevar a 1/n é o inverso de elevar a n. Depende de casos independentes e sorteados da mesma fonte. |
| `n` Número de testes | Quantos testes foram feitos, todos sem falha. n é de número. | Quantidade de casos sorteados, com zero falhas observadas. |

**Com números.** Com n = 100 testes: 1 − 0,05^(1/100) = 0,0295, ou seja, 2,95%.

</details>
<!-- /formula -->

| Testes sorteados, sem falhas | A taxa de falha é no máximo |
|--:|--:|
| 12 | 22,1% |
| 30 | 9,5% |
| 100 | 2,95% |
| 299 | 1,0% |
| 1.000 | 0,30% |

Exceções raras escapam com facilidade. Se uma regra falha só para listas de tamanho 23, doze listas com tamanhos sorteados de 1 a 64 incluem esse tamanho apenas 17,2% das vezes.

## Limitações
As duas ideias são conhecidas. O problema do círculo é o alerta clássico, e o limite é padrão, muitas vezes abreviado para 3/n. Ele só vale para casos independentes vindos da mesma fonte. Nada diz sobre entradas que a fonte nunca produz, e é assim que o teto escondido escapa.

## Questões abertas
- Que restrições sobre as regras possíveis são fracas o bastante para serem plausíveis e fortes o bastante para tornar poucos testes decisivos?

## Referências
- [Noy (1996). A short solution of a problem in combinatorial geometry](https://doi.org/10.1080/0025570x.1996.11996383)
- [OEIS A000127](https://oeis.org/A000127), a sequência 1, 2, 4, 8, 16, 31
- [Hanley e Lippman-Hand (1983). If nothing goes wrong, is everything all right?](https://doi.org/10.1001/jama.1983.03330370053031)

<!-- foot -->
## Rodar a verificação

Este programa recalcula os números citados aqui. [verify.py](verify.py), [resultados salvos](results.json).

```bash
python studies/NKR-CEX-001/verify.py
```
<!-- /foot -->
