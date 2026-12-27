<!-- head -->
[Acervo](../../README.pt-BR.md) / NKR-EXP-005 / [English](README.md)

# Qual vizinho prevê melhor?

**Com oito sensores intercalados, quantas posições atrás olhar?**

Oito. Isso reduziu o tamanho em cerca de 70%, e uma posição atrás piorou.

Medido. Medições próprias de técnicas conhecidas. Registrado em 24 de dezembro de 2026.

<picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/figures/NKR-EXP-005-pt-dark.svg"><img src="../../assets/figures/NKR-EXP-005-pt-light.svg" alt="Tamanho comprimido por distância"></picture>
<!-- /head -->

## Resumo
Oito sensores se revezam escrevendo um byte cada. Para prever o próximo byte, vale olhar o que veio logo antes? Aquele é de outro sensor. A última leitura do mesmo sensor está oito posições atrás. Olhar para lá reduziu o tamanho comprimido em 72,6% com a zlib-ng e em 69,7% com a zlib clássica. Olhar uma posição atrás ficou pior do que não fazer nada.

## Problema
Quando dados de várias fontes estão intercalados, com qual byte anterior vale a pena comparar, e faz diferença separar as fontes antes?

## Fundamentação
Para uma distância d, troque cada byte pela diferença em relação ao byte d posições antes, módulo 256. Os primeiros d bytes ficam como estão. Somar as diferenças de volta, em ordem, recupera o original.

Cada sensor simulado varia −1, 0 ou +1 com chances iguais a cada leitura. Isso carrega log₂ 3 ≈ 1,585 bit por byte, então em média nenhum método sem perdas desce muito abaixo de 12.984 bytes nesses arquivos de 65.536 bytes, fora pequenos custos fixos.

<!-- formula: bits -->
<details>
<summary>Entender esta fórmula: <code>log₂ 3 ≈ 1,585</code></summary>

**Em palavras.** Escolher entre três opções igualmente prováveis custa cerca de 1,585 bit.

| Parte | Básico | Técnico |
|:--|:--|:--|
| `log₂` Logaritmo na base 2 | Pergunta: 2 elevado a quanto dá este número? Mede informação em bits. | Para uma escolha uniforme entre N opções, a entropia é log₂ N bits. |
| `3` Três | As três mudanças possíveis do sensor: −1, 0 e +1. | Número de resultados equiprováveis em cada leitura. |
| `≈` Aproximadamente | Quase igual. O valor foi arredondado. | Igualdade aproximada. Aqui ela só indica arredondamento. |
| `1,585` Bits por leitura | O mínimo que cada leitura pode custar, em média. Sem comprimir, custa 8. | Entropia por byte da fonte simulada. Nenhum método sem perdas faz melhor em média. |

**Com números.** 2 elevado a 1,585 dá 3,00. Para 65.536 leituras, 65.536 × 1,585 / 8 dá cerca de 12.984 bytes.

</details>
<!-- /formula -->

## Evidência
Mediana do tamanho comprimido em dez arquivos, com zlib-ng 1.3.1 no nível 6:

| Tratamento | Oito sensores | Um sensor | Ruído puro |
|:--|--:|--:|--:|
| Nenhum | 57.230,5 | 28.368 | 65.564 |
| Diferença, 1 atrás | 60.278 | **15.660** | 65.564 |
| Diferença, 8 atrás | **15.684** | 23.374,5 | 65.564 |
| Separar os sensores, depois 1 atrás | **15.684** | 31.019 | 65.564 |

## Resultados
Só múltiplos de oito ajudam com oito sensores: 15.684 bytes em 8, 21.823 em 16 e 24.961 em 24. Todas as outras distâncias até 23 ficaram entre 59.982 e 60.712.

**Separar antes ou depois é quase a mesma coisa.** Tire diferenças à distância d e depois separe as d fontes, ou separe primeiro e tire diferenças à distância 1. Os dois resultados podem diferir em no máximo d − 1 bytes, aqueles em que uma nova fonte começa. Em todo o resto, ambos guardam a diferença entre leituras seguidas da mesma fonte. ∎ Nos nossos arquivos a diferença foi de no máximo 7 bytes, e as medianas de tamanho foram iguais, ou distantes 5 bytes com a zlib clássica.

**Os tamanhos dependem da zlib que vem dentro do Python.** Com a zlib clássica 1.3.2, os dados sem tratamento ocupam 52.000 bytes e a diferença 8 atrás ocupa 15.753,5. A melhor distância continua sendo oito. Descobrimos isso ao [repetir o estudo](../../guides/REPRODUCTIONS.pt-BR.md), e [os dois resultados](results.zlib-classic.json) estão salvos.

## Limitações
Dados simulados, feitos para que a distância certa exista. Sensores reais podem perder leituras, e um byte perdido desloca o padrão. O formato de imagem PNG usa a mesma ideia desde os anos 1990, comparando cada byte com o de cima. O estudo mede um mecanismo conhecido em outro cenário.

## Questões abertas
- Qual é a forma mais barata e confiável de achar a distância quando ninguém informa o número de fontes?

## Referências
- [PNG specification. Filter algorithms](https://www.w3.org/TR/PNG-Filters.html)
- [Masui et al. (2015). A compression scheme for radio data in high performance computing](https://doi.org/10.1016/j.ascom.2015.07.002)

<!-- foot -->
## Rodar a verificação

Este programa recalcula os números citados aqui. [verify.py](verify.py), [resultados salvos](results.json).

```bash
python studies/NKR-EXP-005/verify.py
```
<!-- /foot -->
