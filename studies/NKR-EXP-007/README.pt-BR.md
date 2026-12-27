<!-- head -->
[Acervo](../../README.pt-BR.md) / NKR-EXP-007 / [English](README.md)

# BSL5: aprender enquanto lê

**Prever cada bit rende mais que escolher a melhor transformação?**

No tamanho, sim: 22,5% abaixo do XZ em 86 arquivos nunca abertos antes. Em troca, extrai dezenas de vezes mais devagar.

Medido. Medições próprias de técnicas conhecidas. Registrado em 25 de dezembro de 2026.

<picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/figures/NKR-EXP-007-pt-dark.svg"><img src="../../assets/figures/NKR-EXP-007-pt-light.svg" alt="86 arquivos nunca abertos antes"></picture>
<!-- /head -->

## Resumo
O BSL2 e o BSL3 escolhem uma transformação por bloco e entregam o resultado a um compressor pronto. O BSL5 prevê cada bit a partir do que já leu e grava só a surpresa. Também abre por dentro ZIP, PNG e JPEG e os refaz idênticos. Em três provas com arquivos nunca abertos durante o desenvolvimento, ficou 22,5%, 54,4% e 42,8% menor que o XZ. O preço é o tempo: o leitor repete todas as contas de quem gravou.

## Problema
Um modelo que aprende enquanto lê supera a escolha da melhor transformação para cada bloco? Quanto isso custa em tempo e memória?

## Fundamentação
Cada contexto é uma pergunta sobre o passado, como "quais foram os dois últimos bytes?" ou "o que havia no ponto de cima desta imagem?". Cada um dá um palpite sobre o próximo bit. Uma soma com pesos junta os palpites, e os pesos se corrigem a cada bit pelo erro cometido. O leitor faz as mesmas contas e chega aos mesmos pesos, por isso eles não são gravados. A ideia é conhecida como mistura de contextos. Aqui, as listas de contextos foram fixadas com arquivos de desenvolvimento, antes das provas, em sete programas que fazem parte do leitor.

Um arquivo já comprimido parece ruído. Por isso o BSL5 desfaz a compressão deflate e o código de Huffman dos JPEG, guarda as decisões que não consegue prever e refaz os bytes originais.

## Evidência
As regras de escolha dos arquivos e o código foram fixados antes, e cada prova foi aberta uma única vez. Tamanhos em bytes, no perfil `padrao`:

| Prova | Arquivos | Original | XZ, nível 9e | BSL4 | BSL5 | Contra o XZ |
|:--|--:|--:|--:|--:|--:|--:|
| Arquivos avulsos | 86 | 10.542.757 | 2.884.556 | 2.854.477 | **2.236.278** | −22,5% |
| Pastas e pacotes | 28 | 29.909.431 | 10.488.204 | 10.082.411 | **4.784.748** | −54,4% |
| Programas e pastas de sons | 20 | 8.725.794 | 3.835.624 | 3.420.198 | **2.195.794** | −42,8% |

Todos os arquivos foram recuperados byte a byte.

## Resultados
O BSL5 foi o menor em 131 dos 134 arquivos, contra doze configurações de outros métodos e versões. Perdeu por 19 e 3 bytes em dois arquivos já comprimidos em formatos que não abre, e por 13,7% em uma pasta de sons. Essa última perda vinha de um defeito, corrigido depois da prova.

A primeira linha é a mais parecida com um arquivo qualquer. As outras têm muito ZIP e PNG, que os outros métodos não abrem. Sem abrir fluxos, os pacotes ficam 81,2% maiores, e os arquivos avulsos, 26,6%.

Em seis arquivos variados, com 8 linhas de execução, o perfil `padrao` extraiu a 1,6 MB/s e o `leve` a 3,3 MB/s. O XZ extraiu a 59 MB/s.

## Limitações
Os arquivos vêm de programas instalados em uma só máquina, não de uma coleção padrão. A correção feita depois da terceira prova só foi medida nos arquivos que mostraram o defeito. Arquivos grandes pedem de 1,2 a 2 GB de memória. A biblioteca incluída é para Windows de 64 bits. No Linux ela precisa ser compilada, e lá os 38 testes passam. O formato é experimental e o decodificador não passou por auditoria de segurança. Cada arquivo leva só 16 bytes do SHA-256 do original, o bastante para acusar estragos e não para autenticar. O programa de verificação refaz as contas a partir dos tamanhos medidos, sem repetir a compressão, porque os arquivos não são redistribuídos.

## Questões abertas
- A mesma inversão funciona para Brotli e Zstandard?

## Referências
- [NKR-EXP-008: comparação com PAQ, cmix e ferramentas especializadas](../NKR-EXP-008/README.pt-BR.md)
- [Relatório completo, com uso, tabelas e o que não deu certo](../../compression/BSL5_RESEARCH.pt-BR.md)
- [Medidas de cada arquivo](../../compression/bsl5_results.json), [código](../../compression/bsl5.py) e [testes](../../compression/test_bsl5.py)
- [NKR-PRP-009: por que aprender enquanto lê custa pouco](../NKR-PRP-009/README.pt-BR.md)
- [M. Mahoney. Data Compression Explained, sobre mistura de contextos](https://mattmahoney.net/dc/dce.html)
- [RFC 1951 (1996). DEFLATE Compressed Data Format](https://www.rfc-editor.org/rfc/rfc1951.html)
- [D. R. Horn e outros (2017). Lepton, sobre recompressão de JPEG](https://arxiv.org/abs/1704.06192)

<!-- foot -->
## Rodar a verificação

Este programa recalcula os números citados aqui. [verify.py](verify.py), [resultados salvos](results.json).

```bash
python studies/NKR-EXP-007/verify.py
```
<!-- /foot -->
