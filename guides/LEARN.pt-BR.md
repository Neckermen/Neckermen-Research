[Acervo](../README.pt-BR.md) · [English](LEARN.md)

# Aprenda mexendo

Cinco experimentos curtos, do mais fácil ao mais difícil. Mexa primeiro, responda à pergunta e depois leia o estudo.
<!-- github -->

As partes interativas estão no [site](https://neckermen.github.io/Neckermen-Research/docs/pt/learn.html).
<!-- /github -->

## 1. Dois movimentos errados, uma resposta certa
Um botão giratório tem quatro posições. O objetivo é terminar onde começou. Nenhum dos dois movimentos consegue isso sozinho.

<!-- widget: dial -->

<details class="quiz"><summary>Se cada movimento falha sozinho, por que o par sempre funciona?</summary><p>Um desfaz o outro. Quem testasse um movimento por vez jogaria os dois fora.</p></details>

O estudo: [dois movimentos errados, uma resposta certa](../studies/NKR-HYP-001/README.pt-BR.md).

## 2. O que um histórico limpo diz
Uma máquina passou em todos os testes até agora. Com que frequência ela ainda pode falhar?

<!-- widget: bound -->

<details class="quiz"><summary>Depois de 100 testes sem falha, a máquina é segura?</summary><p>Não necessariamente. Uma taxa de falha de até 2,95% ainda combinaria com esse histórico, com 95% de confiança.</p></details>

O estudo: [certa em todos os testes e mesmo assim errada](../studies/NKR-CEX-001/README.pt-BR.md).

## 3. Uma mola que explode
Uma mola sem atrito deveria repetir o mesmo círculo para sempre. Uma das receitas cria energia do nada.

<!-- widget: spring -->

<details class="quiz"><summary>Um passo menor cura a primeira receita?</summary><p>Não, só adia o problema. A energia é multiplicada por 1 + h² a cada passo, e isso é sempre maior que 1.</p></details>

O estudo: [a mola que ganha energia sozinha](../studies/NKR-PRP-007/README.pt-BR.md).

## 4. O preço de uma surpresa
Contar o esperado é rápido. Contar uma surpresa demora. Mova o segundo controle e veja quanto custa acreditar errado.

<!-- widget: coin -->

<details class="quiz"><summary>Onde fica o menor custo, e ele pode ser zero?</summary><p>Fica onde sua crença é igual à chance real. Só chega perto de zero quando o evento é quase certo.</p></details>

O estudo: [o preço de um palpite errado](../studies/NKR-PRP-009/README.pt-BR.md).

## 5. Um programa que aprende enquanto lê
Este pequeno programa prevê sua próxima tecla a partir das três últimas. Depois paga pelos erros e se ajusta. O BSL5 faz o mesmo com cada bit de um arquivo, usando muito mais pistas.

<!-- widget: guess -->

<details class="quiz"><summary>Por que o padrão AAB fica quase de graça?</summary><p>Depois de algumas repetições, as duas últimas teclas já dizem qual vem a seguir. A surpresa some, e o custo some com ela.</p></details>

Os estudos: [BSL5](../studies/NKR-EXP-007/README.pt-BR.md) e [por que nenhum compressor encurta tudo](../studies/NKR-PRP-008/README.pt-BR.md).

## Ler uma fórmula
Uma fórmula é uma frase escrita com sinais. Nos estudos, toque em “Entender esta fórmula” e depois em qualquer parte dela. Uma boa ordem: [U(f, c) = 0](../studies/NKR-HYP-001/README.pt-BR.md), [a = q·b + r](../studies/NKR-PRP-005/README.pt-BR.md) e [o custo de um palpite](../studies/NKR-PRP-009/README.pt-BR.md).

## Para usar em aula
Cada experimento leva cerca de dez minutos. Peça um palpite antes de alguém mexer no controle, anote no quadro e compare. Os programas que conferem os números só precisam de Python e estão ao lado de cada estudo.
