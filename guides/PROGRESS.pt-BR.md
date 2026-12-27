[Acervo](../README.pt-BR.md) · [English](PROGRESS.md)

# Como o projeto está indo

Atualizado em 27 de dezembro de 2026. O que avançou, o que falhou e o que vem a seguir.

## O que mais avançou
**A linha de compressão BSL.** Quatro versões compactaram os mesmos 86 arquivos, que somavam 10.542.757 bytes:

| Versão | Bytes | Contra o XZ |
|:--|--:|--:|
| BSL2 | 3.553.629 | +23,2% |
| BSL3 | 3.420.128 | +18,6% |
| BSL4 | 2.854.477 | −1,0% |
| BSL5 | 2.236.278 | −22,5% |

O salto veio de uma mudança de ideia. As primeiras versões reorganizavam os bytes e chamavam um compressor pronto. O [BSL5](../studies/NKR-EXP-007/README.pt-BR.md) prevê cada bit a partir do que já leu.

Em uma [prova cega com 67 arquivos públicos](../studies/NKR-EXP-008/README.pt-BR.md), o BSL5 ficou 41,1% abaixo do XZ. Ele não é o melhor do mundo: o PAQ fez o arquivo menor em 55 deles. O BSL5 venceu em imagens PNG e JPEG progressivo, e é mais de cem vezes mais rápido que o PAQ.

## O que mudou no acervo
- O acervo agora tem estudos de [física computacional](../studies/NKR-PRP-007/README.pt-BR.md) e de [teoria da informação](../studies/NKR-PRP-008/README.pt-BR.md).
- As fórmulas agora se explicam, parte por parte. Comece por [esta](../studies/NKR-HYP-001/README.pt-BR.md).
- A [página de ensino](LEARN.pt-BR.md) tem cinco experimentos interativos.
- O [método](METHOD.pt-BR.md) está escrito, e todos os programas [rodaram de novo em outros ambientes](REPRODUCTIONS.pt-BR.md).
- Testes, links e privacidade são conferidos automaticamente a cada mudança.

## O que não deu certo
- Começar o BSL5 com pesos treinados economizou no máximo 0,05%. Não compensou.
- Trocar a contagem de um contexto pelo último byte visto deixou os arquivos 2,1% maiores.
- Dois estudos deram outros tamanhos com outras versões de bibliotecas. As conclusões se mantiveram, os números não. Os dois foram corrigidos.
- O BSL5 é lento: extrai dezenas de vezes mais devagar que o XZ.

## O que vem a seguir
- Uma revisão das demonstrações e do BSL5 por especialistas. Ninguém de fora do projeto fez isso ainda.
- Um corpus público maior, com arquivos de uso doméstico e não só pacotes de programas.
- Uma auditoria de segurança do leitor do BSL5 antes que alguém o use com arquivos desconhecidos.
- Uma resposta para a [hipótese aberta](../studies/NKR-HYP-001/README.pt-BR.md) sobre pares de operações que só funcionam juntas.
