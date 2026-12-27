<!-- head -->
[Acervo](../../README.pt-BR.md) / NKR-HYP-001 / [English](README.md)

# Dois movimentos errados, uma resposta certa

**Duas operações que falham sozinhas podem acertar juntas?**

Sim, pode acontecer. Como encontrar pares úteis em problemas novos ainda está em aberto.

Hipótese aberta. Hipótese geral de Neckermen, ilustrada com exemplos conhecidos. Registrado em 24 de dezembro de 2026.
<!-- /head -->

## Resumo
Um movimento que falha sozinho ainda pode fazer parte da solução. Num seletor de quatro posições, avançar um passo não cumpre a meta de terminar onde começou, e voltar um passo também não. Um depois do outro, funcionam a partir de qualquer posição. Este registro prova que casos assim existem. Se dá para encontrá-los de forma sistemática em problemas novos é uma hipótese aberta.

## Problema
Uma operação descartada em um problema pode ser útil em outro contexto, ou combinada com outras operações? Avaliar um algoritmo inteiro pode esconder o valor de uma de suas partes?

## Fundamentação
Seja U(f, c) a utilidade da operação f no contexto c, para uma medida, uma referência e um orçamento de recursos declarados. O contexto inclui a tarefa, a distribuição das entradas, o objetivo e as restrições.

Suponha que f foi testada só em um subconjunto S de todos os contextos C, com U(f, c) = 0 para todo c em S. Daí não se conclui que U(f, c) = 0 no resto de C. Tome C = {0, 1}, S = {0} e U(f, c) = c. Isso limita o que se pode inferir. Não diz que toda operação é útil em algum lugar.

<!-- formula: useful -->
<details>
<summary>Entender esta fórmula: <code>U(f, c) = 0</code></summary>

**Em palavras.** No contexto c, a operação f não ajudou mais do que a referência.

| Parte | Básico | Técnico |
|:--|:--|:--|
| `U` Utilidade | Quanto a operação ajudou, comparada com uma referência combinada antes. U é de utilidade. | Função de dois argumentos. Só tem valor depois de fixados a medida, a referência e o orçamento de recursos. |
| `( )` Parênteses de função | Aqui eles não multiplicam. Dentro deles está o que a função recebe. | Aplicação de função: F(x) é o valor de F no argumento x. |
| `f` Operação | O passo que está sendo testado. Pode ser parte de um método maior. f é a letra usual para algo que age. | Elemento do conjunto de operações consideradas. No seletor elas se chamam A e B. |
| `,` Vírgula | Separa as coisas que entram. | Separa os argumentos de uma função. |
| `c` Contexto | A situação em que a operação é usada. c é de contexto. | Elemento do conjunto C. Inclui a tarefa, a distribuição das entradas, o objetivo e as restrições. |
| `=` Igual | Os dois lados têm o mesmo valor. | Igualdade: as duas expressões denotam o mesmo valor, nas condições ditas no texto. |
| `0` Zero | Igual à referência. Não quer dizer que a operação não faz nada, nem que seja inútil em outro lugar. | Zero é o nível da referência, e pior que ela é negativo. Valer 0 para todo c em S não obriga a valer 0 fora de S. |

**Com números.** No seletor, o palpite cego acerta 1/4 das vezes. Um método que também acerta 1/4 tem utilidade 1/4 − 1/4 = 0.

</details>
<!-- /formula -->

## Hipótese
- Partes de algoritmos de baixo desempenho podem melhorar soluções em contextos específicos.
- Combinações de partes descartadas podem superar alternativas convencionais com o mesmo orçamento.
- Guardar resultados negativos ajuda a mapear onde um método vale.

Um teste justo fixa tarefas, medidas e orçamentos antes de começar. Ele separa desenvolvimento de avaliação, compara com busca convencional, partes isoladas e controles aleatórios, repete em famílias independentes de problemas e publica as falhas.

## Demonstração
**O seletor.** Seja X uniforme em {0, 1, 2, 3}. A meta é devolver X, o palpite cego acerta 1/4 e a utilidade é o acerto menos 1/4. Sejam A(x) = (x + 1) mod 4 e B(x) = (x − 1) mod 4. Nenhuma das duas devolve x, então U(A) = U(B) = −1/4. Mas B(A(x)) = x para todo x, logo U(B∘A) = 1 − 1/4 = 3/4. ∎

**Nenhuma informação em cada um, toda a informação nos dois.** Sejam X e Y bits justos e independentes e Z = X XOR Y. Conhecer só X deixa Z como um bit justo, e o mesmo vale para Y, então I(X; Z) = I(Y; Z) = 0. Conhecer os dois determina Z, logo I((X, Y); Z) = 1 bit. ∎

## Resultados
| Movimento | Utilidade |
|:--|--:|
| Um passo à frente | −1/4 |
| Um passo atrás | −1/4 |
| À frente e depois atrás | 3/4 |

## Limitações
Os dois exemplos foram construídos para mostrar o efeito. Eles provam que ele pode acontecer e nada dizem sobre a frequência. Nenhuma vantagem geral foi medida. O exemplo com XOR é clássico.

## Questões abertas
- Com que frequência esses pares aparecem em problemas que ninguém desenhou para isso?
- Existe um teste sobre partes isoladas que indique quais combinações vale a pena tentar? [NKR-PRP-001](../NKR-PRP-001/README.pt-BR.md) mostra que nenhum teste assim funciona em todos os casos.

## Referências
- [Shannon (1948). A mathematical theory of communication](https://doi.org/10.1002/j.1538-7305.1948.tb01338.x)
- [Wolpert e Macready (1997). No free lunch theorems for optimization](https://doi.org/10.1109/4235.585893)
- [Williams and Beer (2010). Nonnegative decomposition of multivariate information](https://arxiv.org/abs/1004.2515)

<!-- foot -->
## Rodar a verificação

Este programa recalcula os números citados aqui. [verify.py](verify.py), [resultados salvos](results.json).

```bash
python studies/NKR-HYP-001/verify.py
```
<!-- /foot -->
