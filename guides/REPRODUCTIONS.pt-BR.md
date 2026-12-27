[Acervo](../README.pt-BR.md) · [English](REPRODUCTIONS.md)

# Reproduções

Todo programa que recalcula os números de um estudo rodou de novo em ambientes separados. Aqui está o que bateu e o que não bateu.

## Resultados
<!-- table -->
| Ambiente | Python | NumPy | zlib | Programas | Números iguais | Divergentes |
|:--|:--|:--|:--|--:|--:|:--|
| Linux, ambiente limpo | 3.12.3 | 1.26.4 | 1.3.1.zlib-ng | 14 | 14 | 0 |
| Linux, ambiente limpo | 3.12.3 | 2.5.3 | 1.3.1.zlib-ng | 14 | 14 | 0 |
| Linux, ambiente limpo | 3.13.18 | 2.5.3 | 1.3.1.zlib-ng | 14 | 14 | 0 |
| Linux, ambiente limpo | 3.14.6 | 2.5.5 | 1.3.2 | 14 | 13 | EXP-005: igual à outra versão salva |
| GitHub, Ubuntu | 3.12.16 | 2.5.3 | 1.3 | 19 | 18 | EXP-005: igual à outra versão salva |
| GitHub, macOS | 3.13.17 | 2.5.3 | 1.2.12 | 19 | 17 | EXP-004: igual à outra versão salva, EXP-005: igual à outra versão salva |
| GitHub, Ubuntu | 3.14.10 | 2.5.3 | 1.3 | 19 | 18 | EXP-005: igual à outra versão salva |
<!-- /table -->

As quatro primeiras linhas cobrem os catorze programas publicados até 25 de dezembro de 2026. As linhas do GitHub cobrem os dezenove de hoje, 27 de dezembro. A linha com Python 3.13 usa as mesmas versões dos resultados originais, então só mostra que o programa se repete.

## As divergências
**O [NKR-EXP-005](../studies/NKR-EXP-005/README.pt-BR.md) dá outros tamanhos com outra zlib.** Algumas versões do Python trazem a zlib clássica e outras trazem a zlib-ng. As duas gravam arquivos válidos, mas procuram repetições de jeitos diferentes, e os tamanhos mudam:

| Caso com oito sensores, em bytes | zlib-ng 1.3.1 | zlib 1.3.2 |
|:--|--:|--:|
| Sem tratamento | 57.230,5 | 52.000 |
| Diferença, 8 atrás | 15.684 | 15.753,5 |
| Redução | 72,6% | 69,7% |

A conclusão é a mesma nas duas: só múltiplos de oito ajudam, e oito é o melhor. O estudo agora cita os dois números, e os dois resultados estão salvos. Essa biblioteca vem dentro do Python e não pode ser fixada por um arquivo de requisitos.

**O [NKR-EXP-004](../studies/NKR-EXP-004/README.pt-BR.md) muda um pouco com outra Zstandard.** A máquina macOS do GitHub deu um tamanho diferente, e a causa era a biblioteca. Com a versão 1.5.5, o caso que falha ocupa 57.260 bytes. Com a 1.5.7 ocupa 57.213, ou 0,08% menos. Nas duas, falha a mesma e única posição.

## O que estas rodadas mostram
Foram feitas pela mesma equipe que mantém o acervo, em ambientes limpos e, nas verificações automáticas, nas máquinas do GitHub. Elas confirmam que os números não dependem de um computador só. Não substituem a revisão de outra pessoa.

## Rode você também
```bash
python -m pip install --require-hashes -r compression/requirements.txt
python tools/reproduce.py
```

A comparação ignora apenas os nomes das versões. O NKR-EXP-004 também precisa da biblioteca libzstd, que vem do sistema. Conte o que obteve em um [relato de reprodução](https://github.com/Neckermen/Neckermen-Research/issues/new/choose).
