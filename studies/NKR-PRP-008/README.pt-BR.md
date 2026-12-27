<!-- head -->
[Acervo](../../README.pt-BR.md) / NKR-PRP-008 / [English](README.md)

# Nenhum compressor encurta tudo

**Um compressor perfeito consegue encolher qualquer arquivo?**

Não. No máximo 0,4% dos arquivos de um mesmo tamanho podem perder um byte que seja.

Demonstrado. Resultado conhecido, deduzido de novo ou explicado aqui. Registrado em 26 de dezembro de 2026.
<!-- /head -->

## Resumo
Existem menos arquivos curtos do que longos. Um compressor sem perdas não pode dar a mesma saída a dois arquivos, então, para a maioria, não sobra saída mais curta. Isso vale para todo compressor presente e futuro, incluindo o BSL5.

## Problema
Quantos arquivos um compressor sem perdas consegue encolher, e quanto?

## Fundamentação
Sem perdas quer dizer que a saída determina a entrada. Por isso, duas entradas diferentes precisam de duas saídas diferentes. A pergunta vira uma contagem: quantas saídas curtas existem?

## Demonstração
**Em bytes inteiros.** Existem 256ⁿ arquivos de n bytes. As saídas com no máximo n − k bytes são 1 + 256 + … + 256ⁿ⁻ᵏ, menos do que (256/255) · 256ⁿ⁻ᵏ. Logo, menos de (256/255)/256ᵏ dos arquivos podem perder k bytes ou mais. ∎

**Na média.** Distribua primeiro as saídas mais curtas, o melhor que qualquer código pode fazer. Para todos os arquivos de n bits, a saída média tem então n − 2 + (n + 2)/2ⁿ bits. Até o compressor perfeito economiza menos de dois bits por arquivo, em média. ∎

## Resultados
| Bytes economizados | Maior parcela possível de arquivos |
|:--|--:|
| 1 ou mais | 0,392% |
| 2 ou mais | 0,00153% |
| 3 ou mais | 0,00000598% |

Testamos zlib, bzip2 e XZ em mil arquivos sorteados de 4.096 bytes. Nenhum diminuiu.

## Limitações
A contagem trata todos os arquivos de um tamanho como igualmente prováveis. Os arquivos que as pessoas guardam não são: têm repetição, ordem e sentido. Os compressores vivem dessa diferença. O resultado não diz quão pequeno um arquivo em particular pode ficar.

## Questões abertas
- Como estimar a parcela de arquivos compressíveis de um tipo específico de dado, antes de escolher o compressor?

## Referências
- [Shannon (1948). A Mathematical Theory of Communication](https://doi.org/10.1002/j.1538-7305.1948.tb01338.x)
- [Mahoney. Data Compression Explained, sobre o argumento da contagem](https://mattmahoney.net/dc/dce.html)

<!-- foot -->
## Rodar a verificação

Este programa recalcula os números citados aqui. [verify.py](verify.py), [resultados salvos](results.json).

```bash
python studies/NKR-PRP-008/verify.py
```
<!-- /foot -->
