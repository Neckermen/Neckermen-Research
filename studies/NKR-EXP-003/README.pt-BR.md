<!-- head -->
[Acervo](../../README.pt-BR.md) / NKR-EXP-003 / [English](README.md)

# BSL3: diferenças das diferenças

**Blocos maiores deixaram todos os arquivos menores?**

Não. O total caiu 4,91% em relação ao BSL2, mas um PNG cresceu 49 bytes.

Medido. Medições próprias de técnicas conhecidas. Registrado em 24 de dezembro de 2026.

<picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/figures/NKR-EXP-003-pt-dark.svg"><img src="../../assets/figures/NKR-EXP-003-pt-light.svg" alt="Onze arquivos reais"></picture>
<!-- /head -->

## Resumo
O BSL3 olha blocos maiores que o BSL2, 1 MiB por vez, e pode tirar diferenças das diferenças. Em onze arquivos reais, usou 4,91% menos bytes que o BSL2. O XZ ainda foi o menor no total e, em uma imagem PNG, o BSL3 ficou 49 bytes maior que o BSL2.

## Problema
Blocos maiores e diferenças de ordem superior melhoram o BSL2 sem carregar o arquivo inteiro na memória?

## Fundamentação
Tirar diferenças entre palavras vizinhas é reversível na aritmética modular, porque somas acumuladas desfazem a operação. Fazer isso duas ou três vezes também é reversível, e achata sequências que seguem um polinômio. O BSL3 tem 30 transformações. Para ganhar tempo, ele as classifica em uma amostra de 8 KiB do meio do bloco e só testa quatro por inteiro.

## Evidência
Tamanho total em onze arquivos reais:

| Método | Bytes |
|:--|--:|
| **XZ, nível 6** | **4.894.416** |
| BSL3 | 5.430.095 |
| BSL2 | 5.710.622 |
| Zstandard, nível 9 | 5.963.088 |
| Zstandard, nível 3 | 6.375.114 |

## Resultados
O BSL3 economizou 280.527 bytes em relação ao BSL2 e terminou 10,95% acima do XZ. Em uma sequência quadrática sintética de 1 MiB, precisou de 100 bytes, contra 4.724 do BSL2. Essa sequência combina de propósito com uma das transformações e nada prevê sobre arquivos reais.

## Limitações
Onze arquivos de conveniência. O BSL3 é mais lento que o Zstandard puro. A classificação por uma amostra central pode escolher mal, como mostra o [NKR-EXP-004](../NKR-EXP-004/README.pt-BR.md). O decodificador não passou por revisão de segurança.

## Questões abertas
- Como os resultados mudam em uma coleção padrão, com a mesma verificação de integridade para todos os métodos?

## Referências
- [Relatório completo, com cada arquivo e seu hash](../../compression/BSL3_RESEARCH.pt-BR.md)
- [Código](../../compression/bsl3.py) e [teste comparativo](../../compression/bench_bsl3.py)
